# Data policy (D32)

GitHub holds what is needed to understand, check and reproduce every result; bulky outputs live on
cluster storage and are referenced by checksum.

| Goes in git | Stays out of git |
|---|---|
| Code, tests, scripts, request files, logs, READMEs | ODBs and other ABAQUS raw files (already ignored) |
| Small results that a figure or table reads: CSV, JSON, small `.npz`; **under 5 MB per file, under ~50 MB per job** | Full-field outputs, per-increment state dumps, `results/**/raw/`, `results/**/runs/` |
| Figures (PDF, PNG) | Anything regenerable in minutes from committed inputs |
| `results/<…>/<job>/MANIFEST.tsv` (path, size, sha256, source, date, commit) | |

Storage tiers on Negishi:
1. **Scratch** (`/scratch/negishi/basu56/tslid_runs/<job>/`): working space; purged under RCAC
   policy, so nothing that a result depends on stays only here.
2. **Persistent** (`$TSLID_ARCHIVE`, a Depot path) — **optional**. Depot (`$TSLID_ARCHIVE`) is optional
   (user decision 2026-12-03). Inputs that results depend on and that are not cheaply regenerable
   (the ABAQUS truth records) are committed to `data/`; large outputs stay on scratch, are listed in
   MANIFEST.tsv and are regenerated from committed code and decks if lost; anything the paper needs
   that is too large for git goes to Zenodo at publication. If `$TSLID_ARCHIVE` is set,
   `tools/sync/archive_outputs.sh` copies run outputs there and appends to the job's MANIFEST.tsv.
3. **Release**: at publication, the outputs the paper needs go to Zenodo with a DOI; the
   manifest checksums identify them.

ABAQUS truth records: `data/abaqus_truth/<job>/` (`history.csv` per increment + `meta.json`; F1.0,
D39), read through `src/tslid/inverse/truth_store.py`. See `data/abaqus_truth/README.md`.

Rules: never `git add -f` an ignored file; never commit ABAQUS truth data larger than the limits
(≤ 5 MB per file, ≤ 50 MB for `data/abaqus_truth/` in total); ODBs and other raw ABAQUS files stay out of git.
