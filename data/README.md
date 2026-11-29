# Local data requirements

The repository publishes code, saved notebook outputs, result tables and reports. It does not distribute the full cached vendor price history or runtime checkpoints.

Before full execution, restore the corresponding CMC-only input bundle in this folder. Notebook 01 expects:

- `raw/cmc_weekly_input.parquet`: historical CMC weekly snapshots keyed by snapshot timestamp and native CMC ID, including ranks, symbols/names, cap values and the assumed availability timestamp.
- `raw/cmc_provenance.json`: input provenance and the cached snapshot SHA-256 checked by the notebook.
- Cached `raw/cmc_daily_<id>_<start>_<end>.json` responses, including request bounds and SUCCESS/EMPTY outcomes. The notebook can request missing windows from the CMC website endpoint declared in its code; that endpoint's availability is not guaranteed by this repository.
- Earlier-history inputs identified in notebook 01's feasibility section if that optional audit is rerun.

Notebook 01 writes `validated/manifest.json` plus validated panels; notebook 02 verifies their hashes and produces runtime `checkpoints/`. These directories are ignored by Git. Do not substitute current rankings or today's market caps for historical candidates. Missing histories remain missing; API access is not proof of complete data coverage.

The saved outputs describe the verified local run. A new clone without the input bundle is not a full data-reproduction package. Obtain the same dated inputs and confirm their provenance before comparing fresh results.
