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
2. **Persistent** (`$TSLID_ARCHIVE`, a Depot path — **user to set**): `tools/sync/archive_outputs.sh`
   copies run outputs there and appends to the job's MANIFEST.tsv. Run it before the job's merge.
3. **Release**: at publication, the archived outputs the paper needs go to Zenodo with a DOI; the
   manifest checksums identify them.

Rules: never `git add -f` an ignored file; never commit ABAQUS truth data larger than the limits —
export the binned P–u records (small CSV) instead and archive the rest.
