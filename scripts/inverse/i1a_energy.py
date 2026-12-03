"""i1a_energy.py -- G3/G4 at the identified laws of I1a: rebuild the truth deck with theta_hat and run it.

Units: mm, N, MPa, s.
    python scripts/inverse/i1a_energy.py build <i1a rundir> <case dir>/<case> <window> <outdir>
        -> writes <outdir>/<case>_<window>_hat.inp/.json (best start of <case>_<window>_s*.json), prints its path
    python scripts/inverse/i1a_energy.py rebuild-truth <case dir>/<case> <outdir>
        -> <outdir>/<case>_rebuilt.inp with the truth law (check that the rebuild is faithful)
    python scripts/inverse/i1a_energy.py check <outdir> [<ABAQUS case dir> ...]
        -> energy_checks.check(window='front') (D26) of every <outdir>/*_hat_default run; P_peak and the
           post-peak load against the ABAQUS truth record; writes <outdir>/i1a_energy.csv

The deck is made by the existing builder (src/tslid/build_tpeel_inp.py, unmodified) with every parameter
taken from the truth deck's JSON except sigc, Gc, alpha (= theta_hat of the lowest-J start) and the job
name.  The builder applies its own E1-E3 law checks (it rejects inadmissible laws).  Softening 'auto'
(builder default) gives EXPONENTIAL for alpha != 0; tslid.fe evaluates the same closed-form alpha law.
The run itself is scripts/fe/s3_run_tpeel.py with the D24 defaults (run_i1a_energy.sh), which writes the
energy history (tpeel_output.py) for the deck law.
"""
import csv
import glob
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
BUILDER = os.path.join(REPO, "src", "tslid", "build_tpeel_inp.py")
SKIP = {"job", "outdir", "no_plastic"}


def builder_args(params, job, outdir, **over):
    p = dict(params)
    p.update(over)
    args = ["--job", job, "--outdir", outdir]
    for k, v in sorted(p.items()):
        if k in SKIP or v is None:
            continue
        args += ["--" + k.replace("_", "-"), repr(v) if isinstance(v, float) else str(v)]
    args.append("--no-plastic" if p.get("no_plastic", True) else "--plastic")
    return args


def best_start(rundir, case, window):
    R = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(rundir, f"{case}_{window}_s*.json")))]
    R = [r for r in R if r.get("done")]
    return min(R, key=lambda r: r["J"])


def build(rundir, ref, window, outdir):
    case = os.path.basename(ref)
    meta = json.load(open(ref + ".json"))
    b = best_start(rundir, case, window)
    law = b["law_hat"]
    job = f"{case}_{window}_hat"
    os.makedirs(outdir, exist_ok=True)
    subprocess.check_call([sys.executable, BUILDER] + builder_args(meta["params"], job, outdir, sigc=float(law["sigc"]),
                                                                  Gc=float(law["Gc"]), alpha=float(law["alpha"])))
    with open(os.path.join(outdir, job + "_source.json"), "w") as fh:
        json.dump(dict(start=b["tag"], J=b["J"], theta_hat=b["theta_hat"], law_hat=law, truth=b["truth"],
                       window=window), fh, indent=1)
    print(os.path.join(outdir, job + ".inp"))


def rebuild_truth(ref, outdir):
    case = os.path.basename(ref)
    meta = json.load(open(ref + ".json"))
    os.makedirs(outdir, exist_ok=True)
    subprocess.check_call([sys.executable, BUILDER] + builder_args(meta["params"], case + "_rebuilt", outdir))
    print(os.path.join(outdir, case + "_rebuilt.inp"))


def check(outdir, abq_dirs):
    sys.path.insert(0, os.path.join(REPO, "src"))
    from tslid.analysis.compare_ld import load
    from tslid.analysis.energy_checks import check as echeck
    rows = []
    for src in sorted(glob.glob(os.path.join(outdir, "*_hat_source.json"))):
        job = os.path.basename(src)[:-len("_source.json")]
        s = json.load(open(src))
        case, window = job.rsplit("_", 2)[0], s["window"]
        run = job + "_default"
        row = dict(case=case, window=window, start=s["start"], sigc=s["law_hat"]["sigc"], Gc=s["law_hat"]["Gc"],
                   alpha=s["law_hat"]["alpha"])
        if not os.path.exists(os.path.join(outdir, run + "_response.csv")):
            row["status"] = "no run"
            rows.append(row)
            continue
        jx = json.load(open(os.path.join(outdir, run + "_jax.json")))
        e = echeck(outdir, run, "front")
        row.update({k: e.get(k) for k in ("completed", "status", "phi_e", "E_bal", "vd_rel", "diss_rel", "pass_E4",
                                          "pass_E5", "pass_E6", "P_peak", "delta_peak", "l_cz_H", "n_steady")})
        row["increments"] = jx.get("increments")
        row["cutbacks"] = jx.get("cutbacks")
        # G4: post-peak load of the theta_hat run vs the ABAQUS truth record (compare_ld window of the truth)
        for d in abq_dirs:
            if os.path.exists(os.path.join(d, case + ".inp")):
                t = load(d, case)
                td, tP = np.asarray(t["d"], float), np.asarray(t["P"], float)
                r = load(outdir, run)
                rd, rP = np.asarray(r["d"], float), np.asarray(r["P"], float)
                Ppk = float(tP.max())
                row["P_peak_truth_abq"] = Ppk
                row["dP_peak_rel"] = (row["P_peak"] - Ppk) / Ppk
                dpk = td[int(np.argmax(tP))]
                post = (td > dpk) & (td <= min(float(t["d_end"]), rd[-1]))
                row["max_dP_post_rel"] = float(np.max(np.abs(np.interp(td[post], rd, rP) - tP[post])) / Ppk)
                pre = td <= dpk
                row["max_dP_pre_rel"] = float(np.max(np.abs(np.interp(td[pre], rd, rP) - tP[pre])) / Ppk)
                break
        rows.append(row)
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(os.path.join(outdir, "i1a_energy.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    for r in rows:
        print({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build(*sys.argv[2:6])
    elif cmd == "rebuild-truth":
        rebuild_truth(*sys.argv[2:4])
    elif cmd == "check":
        check(sys.argv[2], sys.argv[3:])
    else:
        raise SystemExit(__doc__)
