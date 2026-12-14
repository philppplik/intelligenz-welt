# Local model memory estimator

`/werkzeuge/lokale-ki-rechner/` is an offline-in-browser planning aid, not a hardware compatibility database. The package catalog is `tools/local_fit/catalog.json`; the generator uses the same source for the JavaScript and the no-JavaScript HTML. Update tag, rounded decimal GB, quantization, registry context/input metadata, digest, exact link and the verification date together. The date describes when the entire catalog was checked, not the release date.

Calculations assume single-request textual inference and a single memory pool. The estimator converts rounded decimal package GB to GiB and uses heuristic bands for runtime and context, not architecture-specific KV or measured memory. The decimal GB download comparison is independent; a 15% headroom hint is advisory, and the tool does not account for temp space or already present blobs. No telemetry, hardware inspection, browser storage, automatic downloads or inference is added.

Run `node tests/test_local_fit.cjs`. The site builder runs from `site/` with `python build.py`.
