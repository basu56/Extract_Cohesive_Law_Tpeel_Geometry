"""f1_member.py -- F1.1/F1.4: decks and diagnostic runs for the members of the profile (l_cz, energy checks E4-E6).

Units: mm, N, MPa, s.
    python scripts/inverse/f1_member.py deck <point json> <outdir>       -> <outdir>/<truth>_s<sigc>.inp/.json
    python scripts/inverse/f1_member.py truth-deck <truth job> <outdir>  -> <outdir>/<job>_f1law.inp (V1: must equal
                                                                            the truth deck under the D41 (8) rule)
    python scripts/inverse/f1_member.py check <outdir> [--truths a,b]    -> <outdir>/f1_members.csv

Why not the deck builder: build_tpeel_inp.py rejects phi_e > 1/2 (D10 convention), and F1 uses phi_e < 1 (D38, D41);
the builder may not be changed by F1.  The member deck is therefore the truth deck (same mesh, settings and output
requests) with only the cohesive damage cards of MAT_TIP replaced by laws.AlphaLaw(K0, sigc*, Gc*, alpha*).abaqus_cards()
(the same function the builder uses), after laws.AlphaLaw.check_energy_constraints(phi_max=1) (G2).  The cards
print df - d0 with 8 significant digits, so the deck law equals the profile law to ~1e-8 (relative), far below the
D16 floor.  The deck JSON is the truth JSON with params sigc, Gc, alpha, job and law.TIP updated.
The run is scripts/fe/s3_run_tpeel.py with the D24 defaults (run_f1_members.sh); check uses
analysis.energy_checks.check(window='front') (D26) for E4-E6, P_peak and l_cz/H (opening profile, D14;
simulation-only, G6), and the number of cohesive elements across l_cz (h_coh = 0.1 mm).
"""
import csv
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "src"))
from tslid.laws import AlphaLaw  # noqa: E402

PHI_MAX = 1.0


def member_deck(truth_deck, truth_json, sigc, Gc, alpha, out_inp, note):
    lw = AlphaLaw(truth_json["params"]["K0"], sigc, Gc, alpha)
    lw.check_energy_constraints(phi_max=PHI_MAX)
    cards, rep = lw.abaqus_cards(softening=truth_json["params"].get("softening", "auto"))
    lines = open(truth_deck).read().split("\n")
    i_mat = lines.index("*Material, name=MAT_TIP")
    i0 = next(i for i in range(i_mat, len(lines)) if lines[i].startswith("*Damage Initiation"))
    i1 = next(i for i in range(i0 + 2, len(lines)) if lines[i].startswith("*") and not lines[i].startswith("*Damage"))
    i_ev = next(i for i in range(i0, i1) if lines[i].startswith("*Damage Evolution"))
    if i1 != i_ev + 2:
        raise RuntimeError("unexpected damage-card layout in %s" % truth_deck)
    new = lines[:i0] + cards + lines[i1:]
    out = []
    for ln in new:
        m = re.match(r"\*\* param (sigc|Gc|alpha) = .*$", ln)           # provenance comments only
        if m:
            ln = "** param %s = %r" % (m.group(1), dict(sigc=float(sigc), Gc=float(Gc), alpha=float(alpha))[m.group(1)])
        out.append(ln)
    out.insert(3, "** F1 member law (f1_member.py; damage cards of MAT_TIP replaced): " + note)
    open(out_inp, "w").write("\n".join(out))
    j = json.loads(json.dumps(truth_json))
    job = os.path.splitext(os.path.basename(out_inp))[0]
    j["params"].update(sigc=float(sigc), Gc=float(Gc), alpha=float(alpha), job=job)
    j["law"]["TIP"] = dict(G=float(Gc), K=lw.K, alpha=float(alpha), d0=lw.d0, df=lw.df, phi_e=lw.phi_e,
                           sig=float(sigc), representation=rep)
    j["f1_member"] = dict(source_deck=truth_deck, note=note)
    json.dump(j, open(out_inp[:-4] + ".json", "w"), indent=2)
    return out_inp


def deck(point_json, outdir):
    p = json.load(open(point_json))
    os.makedirs(outdir, exist_ok=True)
    tj = json.load(open(p["deck"][:-4] + ".json"))
    name = "%s_s%g" % (p["truth_job"], p["sigc"])
    path = member_deck(p["deck"], tj, p["sigc"], p["Gc"], p["alpha"], os.path.join(outdir, name + ".inp"),
                       "sigc %r Gc %r alpha %r from %s" % (p["sigc"], p["Gc"], p["alpha"], os.path.basename(point_json)))
    print(path)


def truth_deck(job, outdir):
    from tslid.inverse import truth_store
    m = truth_store.meta(job)
    src = os.path.join(m["rundir"], job + ".inp")
    os.makedirs(outdir, exist_ok=True)
    tj = json.load(open(src[:-4] + ".json"))
    out = member_deck(src, tj, tj["params"]["sigc"], tj["params"]["Gc"], tj["params"]["alpha"],
                      os.path.join(outdir, job + "_f1law.inp"), "truth law (V1 equivalence check)")
    strip = lambda f: [ln for ln in open(f).read().split("\n") if not ln.startswith("**")]  # noqa: E731
    same = strip(src) == strip(out)
    print(json.dumps(dict(job=job, deck=out, equivalent_D41_8=same)))
    return same


def check(outdir, truths=None):
    from tslid.analysis.energy_checks import check as echeck
    rows = []
    for jf in sorted(glob.glob(os.path.join(outdir, "*_s*.json"))):
        base = os.path.basename(jf)[:-5]
        if not re.match(r".*_s[0-9.]+$", base) or (truths and not any(base.startswith(t + "_s") for t in truths)):
            continue
        j = json.load(open(jf))
        run = base + "_default"
        row = dict(member=base, sigc=j["params"]["sigc"], Gc=j["params"]["Gc"], alpha=j["params"]["alpha"],
                   phi_e=j["law"]["TIP"]["phi_e"], df=j["law"]["TIP"]["df"])
        if not os.path.exists(os.path.join(outdir, run + "_response.csv")):
            row["status"] = "no run"
            rows.append(row)
            continue
        jx = json.load(open(os.path.join(outdir, run + "_jax.json")))
        e = echeck(outdir, run, "front")
        row.update({k: e.get(k) for k in ("completed", "status", "E_bal", "vd_rel", "diss_rel", "pass_E4", "pass_E5",
                                          "pass_E6", "P_peak", "delta_peak", "l_cz_H", "n_steady")})
        H, h = j["params"]["H"], j["params"]["h_coh"]
        row["l_cz"] = row["l_cz_H"] * H if row.get("l_cz_H") is not None else None
        row["elements_lcz"] = row["l_cz"] / h if row["l_cz"] is not None else None
        row["increments"] = jx.get("increments")
        row["cutbacks"] = jx.get("cutbacks")
        row["complete"] = jx.get("complete")
        rows.append(row)
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(os.path.join(outdir, "f1_members.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    print("%d members -> %s" % (len(rows), os.path.join(outdir, "f1_members.csv")))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "deck":
        deck(sys.argv[2], sys.argv[3])
    elif cmd == "truth-deck":
        sys.exit(0 if truth_deck(sys.argv[2], sys.argv[3]) else 1)
    elif cmd == "check":
        tr = sys.argv[sys.argv.index("--truths") + 1].split(",") if "--truths" in sys.argv else None
        check(sys.argv[2], tr)
    else:
        raise SystemExit(__doc__)
