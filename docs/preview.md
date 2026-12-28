# Panorama Prior 0.1.0 preview 4

Source revision `{{revision}}`.

This release contains an offline street-level geolocation bench, a 51-round map challenge, 18 trained checkpoints and the licensed imagery needed to replay the experiments. The browser uses a local server and requires no external map tiles.

## Changes since preview 1

Preview 1 reproduced on its Linux runner but failed replay on macOS because the decoded inputs differed. This build ships the exact 96 × 64 RGB observations and binds them to the original image hashes and model checkpoints. The checksum manifest now excludes hidden build files. The second candidate revealed a remaining difference when gradients fell exactly on an orientation boundary. Preview 3 uses integer comparisons for those bins, with retrained weights and a descriptor regression check. Preview 4 applies the same floating-point comparison rules to recomputed summaries and individual outcomes. The extra tamper check rejects a modified median.

## Run

Download the wheel and install it in a fresh Python 3.14 environment.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install panorama_prior-0.1.0rc4-py3-none-any.whl
.venv/bin/panorama audit
.venv/bin/panorama serve
```

Open http://127.0.0.1:8740/ in a browser. Round 4 supports a second view. The screenshots and street imagery carry CC BY-SA 4.0 credits. See `ATTRIBUTION.md` in the evidence archive.

## Results

The full model scored 21.6% to 23.5% country accuracy across three seeds, with a median error of 5,494 to 5,507 km. The training-frequency prior scored 19.6% and 449 km. On the ten paired captures, country accuracy dropped from 10% to 0% with the second view. The three-seed ensemble earned 93,025 points out of 255,000, with 11 correct countries and 49 abstention flags.

The separate domain and orientation experiment withheld west-facing scenes and the other upload domain from fitting and calibration. Its 19-scene subset yielded 3, 4 and 3 correct countries. These are small, correlated samples from a single provider.

## Evidence and limits

- G01. Frozen 231-capture corpus, 251 views, source credits, group checks and metadata audit. Minimum cross-split separation was 34.2 km.
- G02. Three seeds per mode, two baselines and 1,002 checked outcomes. The full model trails the prior on median distance.
- G03. Independent scoring and replay of all 51 rounds. The browser session includes one two-view replay.
- G04. Vision-only, cue and text comparisons, border and road-style tests, and impossible-image controls. Novelty detection missed several constructed inputs.
- G05. Blocked. No permitted GeoGuessr session or authorization for an integration. Only the independent Atlas rules are implemented.
- G06. Offline browser and CLI evidence in the archive. Desktop and mobile viewport checks use Chromium. Broader browser coverage remains open.

This is a prerelease. The full production-size target remains open. The dataset covers eight countries and 21 occupied training cells. The results do not establish worldwide coverage.

```sh
shasum -a 256 -c SHA256SUMS
unzip acceptance.zip
.venv/bin/panorama verify evidence --revision {{revision}} --controls
.venv/bin/panorama replay browser/replay.json
```

The verifier independently recomputes scoring, checks model probabilities, reruns inference and rejects nine modified evidence cases with refreshed hashes.
