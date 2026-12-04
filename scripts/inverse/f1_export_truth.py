"""f1_export_truth.py -- F1.0: write data/abaqus_truth/<job>/{history.csv, meta.json} for every production ABAQUS truth.

Units: mm, N, N mm (energies), rad, s.
    python scripts/inverse/f1_export_truth.py <f1x dir (f1_extract_truth_odb.py output)> [--data data/abaqus_truth]

Light (text processing; reads the scratch run directories read-only, no ODB access).
history.csv columns:
    time, u, P            exact text of <rundir>/<job>_response.csv (columns time, delta, P), i.e. the numbers every
                          inversion (I0, I1a) has read through data.abaqus_record; 8 significant digits as written by
                          src/tslid/extract_tpeel_odb.py.  No smoothing, no binning.
    u_odb, P_odb          the same quantities re-extracted from the ODB at float32 precision (%.9g)
    U1_rp1, UR3_rp1       RP1 U1 (mm), UR3 (rad)
    ALLSE, ALLDMD, ALLVD, ALLCD, ALLWK   whole-model energies (N mm)
    U1_top_tip, U2_top_tip, U1_bot_tip, U2_bot_tip, dn_tip, dt_tip   notch-tip bond-face node pair (x = a0)
meta.json: law, deck parameters, builder commit, ABAQUS version, SLURM job, run directory, d_end (compare_ld / D26
window end), P_peak, delta_peak, ODB sha256, extractor scripts and commits, and the consistency checks of the
re-extraction against the response csv.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "src"))
from tslid.inverse.data import abaqus_record  # noqa: E402

T = "/scratch/negishi/basu56/tslid_runs"
SWEEPS = ("phase1a_sigc_sweep", "phase1b_alpha_sweep")
NEW_COLS = ["u_odb", "P_odb", "U1_rp1", "UR3_rp1", "ALLSE", "ALLDMD", "ALLVD", "ALLCD", "ALLWK", "U1_top_tip",
            "U2_top_tip", "U1_bot_tip", "U2_bot_tip", "dn_tip", "dt_tip"]


def sha_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def text_columns(path, names):
    """(header, rows) with the raw text of the named columns."""
    lines = open(path).read().splitlines()
    head = lines[0].split(",")
    idx = [head.index(n) for n in names]
    return [[ln.split(",")[i] for i in idx] for ln in lines[1:] if ln.strip()]


def export(job, rundir, f1x, data_root, commit, run_commit=None, run_job=None):
    """Write data/abaqus_truth/<job>/{history.csv, meta.json}.

    commit: repo commit of this export (and of the extractor file, whose sha256 is recorded).
    run_commit, run_job: repo commit and SLURM job at which f1_extract_truth_odb.py actually ran (provenance;
    the extractor file must be unchanged between run_commit and commit, which the caller checks).
    """
    resp = os.path.join(rundir, job + "_response.csv")
    tpu = text_columns(resp, ["time", "delta", "P"])
    xl = open(os.path.join(f1x, job + "_f1x.csv")).read().splitlines()
    xh = xl[0].split(",")
    xr = [ln.split(",") for ln in xl[1:] if ln.strip()]
    xinfo = json.load(open(os.path.join(f1x, job + "_f1x.json")))
    if len(xr) != len(tpu):
        raise RuntimeError("%s: %d response rows vs %d re-extracted frames" % (job, len(tpu), len(xr)))
    t_old = np.array([float(r[0]) for r in tpu])
    u_old = np.array([float(r[1]) for r in tpu])
    P_old = np.array([float(r[2]) for r in tpu])
    X = {c: np.array([float(r[xh.index(c)]) for r in xr]) for c in xh}
    rec = abaqus_record(os.path.join(rundir, job))
    checks = dict(
        time_max_abs_diff=float(np.max(np.abs(X["time"] - t_old))),
        u_max_abs_diff_rel=float(np.max(np.abs(X["u_odb"] - u_old)) / np.max(np.abs(u_old))),
        P_max_abs_diff_rel=float(np.max(np.abs(X["P_odb"] - P_old)) / rec["P_peak"]))
    out = os.path.join(data_root, job)
    os.makedirs(out, exist_ok=True)
    cols = ["time", "u", "P"] + NEW_COLS
    with open(os.path.join(out, "history.csv"), "w") as f:
        f.write(",".join(cols) + "\n")
        for k, r in enumerate(tpu):
            f.write(",".join(r + [xr[k][xh.index(c)] for c in NEW_COLS]) + "\n")
    deck = json.load(open(os.path.join(rundir, job + ".json")))
    slurm = sorted(re.findall(r"slurm-(\d+)\.out", " ".join(os.listdir(rundir))))
    first_inp = open(os.path.join(rundir, job + ".inp")).read(4000)
    m = dict(
        job=job, sweep=os.path.basename(rundir), rundir=rundir,
        law=deck["law"], params=deck["params"], geometry=deck.get("geometry"), step_time_s=deck.get("step_time_s"),
        builder=dict(script="src/tslid/build_tpeel_inp.py", commit=deck.get("git"),
                     options="params (all builder options as recorded in the deck JSON)",
                     deck_sha256=sha_file(os.path.join(rundir, job + ".inp")),
                     deck_header=first_inp.splitlines()[1]),
        abaqus_version=xinfo["abaqus_version"], slurm_job=slurm,
        odb=xinfo["odb"], odb_sha256=xinfo["odb_sha256"],
        d_end=rec["d_end"], P_peak=rec["P_peak"], delta_peak=rec["delta_peak"],
        d_end_definition="compare_ld.load: first frame at which the sigma_c front (opening = d0, from the bond-face "
                         "opening profile <job>_profiles.npz) passes L - 15 mm (D26 window)",
        extraction=dict(
            time_u_P=dict(script="src/tslid/extract_tpeel_odb.py", run_in="sweep job %s (repo %s)"
                          % (",".join(slurm), deck.get("git")), file=os.path.basename(resp),
                          file_sha256=sha_file(resp), format="%.8g"),
            other_columns=dict(script="scripts/inverse/f1_extract_truth_odb.py",
                               script_sha256=sha_file(os.path.join(REPO, "scripts", "inverse",
                                                                   "f1_extract_truth_odb.py")),
                               commit=commit, run_commit=run_commit, slurm_job=run_job,
                               run_dir=os.path.abspath(f1x),
                               format="%.9g (float32 as stored in the ODB)",
                               ur3_source=xinfo.get("ur3_source"),
                               history_time_match={k: v for k, v in xinfo.items() if k.endswith("time_match")}),
            export=dict(script="scripts/inverse/f1_export_truth.py", commit=commit)),
        notch_tip=dict(x_tip=xinfo["x_tip"], node_top=xinfo["node_top"], node_bot=xinfo["node_bot"],
                       definition="dn_tip = U2_top - U2_bot, dt_tip = U1_top - U1_bot of the bond-face node pair at "
                                  "x = a0 (global components)"),
        checks=checks, rows=len(tpu))
    with open(os.path.join(out, "meta.json"), "w") as f:
        json.dump(m, f, indent=1)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("f1x")
    ap.add_argument("--data", default=os.path.join(REPO, "data", "abaqus_truth"))
    ap.add_argument("--extract-commit", required=True, help="repo commit at which the extraction job ran")
    ap.add_argument("--extract-job", required=True, help="SLURM job ID of the extraction")
    a = ap.parse_args()
    commit = subprocess.check_output(["git", "-C", REPO, "rev-parse", "--short", "HEAD"]).decode().strip()
    # the recorded extractor sha256 is that of the file at `commit`; it must be the file that ran
    xs = "scripts/inverse/f1_extract_truth_odb.py"
    if subprocess.call(["git", "-C", REPO, "diff", "--quiet", a.extract_commit, "HEAD", "--", xs]) != 0 or \
            subprocess.call(["git", "-C", REPO, "diff", "--quiet", "HEAD", "--", xs]) != 0:
        raise SystemExit("%s differs between %s and the working tree" % (xs, a.extract_commit))
    rows = []
    for sw in SWEEPS:
        for odb in sorted(glob.glob(os.path.join(T, sw, "*.odb"))):
            job = os.path.splitext(os.path.basename(odb))[0]
            m = export(job, os.path.join(T, sw), a.f1x, a.data, commit, a.extract_commit, a.extract_job)
            c = m["checks"]
            sz = sum(os.path.getsize(os.path.join(a.data, job, f)) for f in ("history.csv", "meta.json"))
            rows.append((job, m["rows"], c["time_max_abs_diff"], c["u_max_abs_diff_rel"], c["P_max_abs_diff_rel"], sz))
    print("%-14s %5s %10s %10s %10s %9s" % ("job", "rows", "dt", "du_rel", "dP_rel", "bytes"))
    for r in rows:
        print("%-14s %5d %10.2e %10.2e %10.2e %9d" % r)
    tot = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(a.data) for f in fs)
    big = max(r[5] for r in rows)
    print("records %d  total %.2f MB  largest record %.2f MB" % (len(rows), tot / 1e6, big / 1e6))


if __name__ == "__main__":
    main()
