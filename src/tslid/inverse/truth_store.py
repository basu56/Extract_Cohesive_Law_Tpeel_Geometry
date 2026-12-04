"""ABAQUS truth records committed to the repository (F1.0): loader for data/abaqus_truth/<job>/.

Units: mm, N, N mm (energies), rad, s (step time).

Each record directory holds
    history.csv  one row per ABAQUS increment (field frame): time, u, P (the exact text of the extraction that
                 every inversion has read, <job>_response.csv, so the numbers are bitwise the same), u_odb, P_odb
                 (the same quantities re-extracted at float32 precision), RP1 U1 / UR3, energies, notch-tip
                 opening (see data/abaqus_truth/README.md)
    meta.json    law, deck parameters, provenance, d_end (D26 window end), P_peak, delta_peak, ODB sha256

``record(job)`` returns the same dict as ``tslid.inverse.data.abaqus_record(<rundir>/<job>)`` (job, delta, P,
d_end, delta_peak, P_peak, params), without needing the scratch run directory.  ``history(job)`` returns every
column.
"""
import csv
import json
import os

import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "data",
                                     "abaqus_truth"))


def jobs(root=ROOT):
    """Record names (directories with a meta.json), sorted."""
    return sorted(d for d in os.listdir(root) if os.path.isfile(os.path.join(root, d, "meta.json")))


def meta(job, root=ROOT):
    with open(os.path.join(root, job, "meta.json")) as f:
        return json.load(f)


def history(job, root=ROOT):
    """{column: float array}; text parsed with float(), '' and 'nan' -> nan (as energy_checks.read_csv)."""
    with open(os.path.join(root, job, "history.csv")) as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) if r[k] not in ("", "nan") else np.nan for r in rows]) for k in rows[0]}


def record(job, root=ROOT):
    """Same dict as data.abaqus_record: delta, P (starting at (0, 0)), d_end, delta_peak, P_peak, params."""
    h = history(job, root)
    m = meta(job, root)
    d, P = np.asarray(h["u"], float), np.asarray(h["P"], float)
    if d[0] > 0:
        d, P = np.r_[0.0, d], np.r_[0.0, P]
    i = int(np.argmax(P))
    return dict(job=job, delta=d, P=P, d_end=float(m["d_end"]), delta_peak=float(d[i]), P_peak=float(P[i]),
                params=m["params"])
