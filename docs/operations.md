# Operator notes

## Runtime

Use CPython 3.14.2, uv 0.12.17, NumPy 2.5.4 and Pillow 12.3.0 for the reference run. `requirements.lock` includes package hashes. The source build pins setuptools 80.9.0 and wheel 0.45.1. Browser capture uses Playwright 1.58.0 and a local Chrome installation. The runtime needs no browser driver. Manual OCR requires Tesseract. Platform notes and the actual Python, NumPy and Pillow versions are in `execution.json`.

The model operates on an 800 × 450 framed RGB image. The CLI accepts one or two JPEG, PNG or WebP files. Individual inputs are limited to 20 MB and 30 million pixels. Animated files and dimensions below 32 pixels are rejected. Only the local browser origin can post requests. Use a single operator per server. The browser stores only replay records across reloads.

## Data contracts

- `prior.ingest.v1` lists source SHA-256, capture ID, city and split. Put each source in `raw/ID.jpg`, its metadata in `raw/ID.json` and sequence metadata in `meta/sSEQUENCE.json`. The import tool validates paths, hashes and flags before publishing the rendered dataset. The published corpus also requires a rights file and an OCR inventory.
- `prior.corpus.v1` contains the frozen geotags and view hashes. The map comes from the public-domain Natural Earth release recorded in `borders.json`. The imagery source policy is `kartaview.cc-by-sa-4.0.v1`. See [attribution](../panorama/data/ATTRIBUTION.md).
- `prior.rgb.v1` fixes the 96 × 64 RGB input for each original view. The row order follows the ledger. Each row has 18,432 bytes in `views.rgb`, with the corresponding source and row digests in `views.json`.
- `prior.model.v2` includes the model mode, seed, scale, geographic support, optimizer trace, calibration, model digest and input bindings. The NPZ is loaded with pickle disabled. Expect a JSON and NPZ pair for every mode and seed.
- `atlas.round.v1` binds the versioned rules, corpus, observed views, model's distribution, point guess and truth. The scorer accepts latitudes from −90 to 90 and longitudes from −180 to 180.
- `prior.evidence.v1` binds the inputs and output inventory. `prior.benchmark.v2` groups individual outcomes by model, country, city, geographic cell, domain and heading. `scope.json` records separate standalone and blocked integration rows.

## Resource and failure handling

Use `du -sk . runs` for checkout and output sizes and `df -k /System/Volumes/Data` on macOS for volume usage. Include any separate build directory, package caches, browser runtime, restored sources and environments in the project total. Keep project usage below 5,000,000,000 bytes and total Mac usage below 400,000,000,000 bytes. The reference run used a single BLAS thread. The acceptance command measures wall time and process peak RSS, excluding the separate training and browser processes. Import accepts at most 1,200 captures and 1 GB of source images. A normal acceptance bundle is about 5.4 MB uncompressed. Use a fresh, bounded scratch directory when restoring assets.

- Invalid input returns a JSON rejection and exit code 2. Invalid CLI syntax produces argparse usage. The browser renders a rejected request as an alert.
- Stop the server with Ctrl+C. Change ports with `panorama serve --port 8741` if the default is occupied.
- Resume a stopped training command with the same destination. Complete checkpoint pairs are checked and reused. A missing half of a pair triggers refitting. A mismatched complete pair aborts the run. Preserve it for inspection and use a new output directory.
- A failed evidence capture leaves the previous directory intact. Use `make acceptance RUN=runs/second` and `make verify RUN=runs/second`. Never combine two evidence directories by hand.
- Failed OCR without the optional executable is a request error. The browser and default CLI manual path use zero text features. To use a model fitted without text, choose `--mode cues` or `--mode visual`.
- An out-of-distribution flag means the hidden vector exceeded an empirical distance cutoff. It can miss impossible scenes. A low-confidence guess still has a displayed estimate and a score.

## Release

The [release workflow](../.github/workflows/release.yml) runs on an explicit preview tag. The operator must create a draft for the exact revision first. The workflow tests the source, installs the wheel in an isolated environment, captures the experiment and exercises the browser. It uploads the assets to the draft. Confirm the source SHA, manifest, successful workflow and draft status before publishing. After publication, fetch the assets again and check their digests against `SHA256SUMS`. The wheel includes the pixel corpus and metadata, so the evidence ZIP can be verified offline.

The integration scope requires documented publisher authorization for an exact private build, host, mode, actions, data and scoring before a real session. The current project has no target adapter or target session. [GeoGuessr terms](https://www.geoguessr.com/terms) and [community rules](https://www.geoguessr.com/community-rules) apply independently of the street imagery license.
