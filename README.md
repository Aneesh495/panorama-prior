# Panorama Prior

Where could this street be? Panorama Prior estimates a probability distribution over geographic cells from an image. The offline atlas lets you place a pin, inspect alternatives and see what changes when a second camera angle is available.

**The model struggles outside the training cities.** In the 51-round tournament it picked the correct country 11 times and flagged 49 rounds for abstention. Its median distance was 5,507 km. A simple training-frequency prior did better on distance.

## Run the atlas

Use Python 3.14.2 and uv 0.12.17. The repository includes the images, trained weights, OCR features and map geometry. After installing dependencies, the demo works offline.

```sh
make bootstrap PYTHON=3.14.2
make test
make demo
```

Open [the local atlas](http://127.0.0.1:8740/). Click a country bar to zoom, place your guess and select **Lock guess**. Round 4 has a second view. Replay a round from the browser or download its JSON. **Own image** accepts one or two local photos you have permission to analyze.

```sh
.venv/bin/panorama audit
.venv/bin/panorama score 48.85 2.35 51.50 -0.12
.venv/bin/panorama tournament runs/tournament.json
.venv/bin/panorama replay runs/tournament.json
make acceptance
make verify
```

For a manual estimate, run `.venv/bin/panorama guess street.jpg --mode cues`. To project two views from a 2:1 sphere, run `.venv/bin/panorama guess sphere.jpg --yaw 0 135`. Manual OCR is opt-in with `--ocr` and requires Tesseract. Browser uploads use zero text features.

## Experiment

The frozen corpus contains 231 captures from 37 cities, 50 contributors and 51 sequences in eight countries. The 211 flat photos and 20 spherical captures yield 251 views. The source is [KartaView](https://kartaview.org/terms) under CC BY-SA 4.0. [Image credits and transformations](panorama/data/ATTRIBUTION.md) accompany the dataset. The offline map uses public-domain Natural Earth geometry.

There are 143 training, 37 calibration and 51 test captures. City, equal-area cell, date, contributor and sequence groups are disjoint. The closest pair across splits is 34.17 km apart. The minimum cross-split 64-bit perceptual hash distance is 10. These checks cannot remove all shared visual styles or camera artifacts.

[The input raster](panorama/raster.py) stores each 96 × 64 RGB observation in a fixed order with its source hash. This avoids platform differences in JPEG decoding. The orientation histogram uses integer gradients to resolve edges that fall exactly on a bin boundary. The [encoder](panorama/model.py) learns spatial patch filters from random weights. The [probability tree](panorama/partition.py) factors mass into continent, country and equal-area cell, following the broad classification approach of [PlaNet](https://arxiv.org/abs/1602.05314). The full model combines image features, geometric and color proxies, and confidence-weighted character statistics. Camera metadata and labels stay in the evaluator. It supports 21 occupied training cells. Country probability is a marginal over those cells. The dark pin maximizes expected points over training medoids.

The [Atlas rules](panorama/geo.py) award the nearest integer to 5000 × exp(−distance in km / 1200). Distance uses a sphere of radius 6371.0088 km. A prediction is flagged if its top country has less than 40% mass or if its hidden vector exceeds the calibration novelty cutoff.

## Held-out results

Single-view runs use seeds 17, 41 and 89. Values are the observed range across seeds. Coverage counts unflagged observations. The two regional experiments have different test sets.

| Method | Test captures | Country accuracy | Median km | P90 km | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Training prior | 51 | 19.6% | 449 | 16,043 | 0% |
| Retrieval | 51 | 21.6% | 5,265 | 16,496 | 70.6% |
| Visual only | 51 | 29.4–31.4% | 485–5,494 | 16,043 | 0% |
| Visual + cues | 51 | 17.6–23.5% | 5,494–5,507 | 16,043 | 2.0–13.7% |
| Full with OCR | 51 | 21.6–23.5% | 5,494–5,507 | 16,043–16,240 | 0–11.8% |
| Flat classifier | 51 | 11.8–27.5% | 485–591 | 16,043 | 0–2.0% |
| Europe only | 26 | 3.8% | 166–187 | 476–490 | 3.8–38.5% |
| Domain and heading holdout | 19 | 15.8–21.1% | 439–506 | 10,611–14,486 | 15.8–21.1% |

The full model had 7.0–11.6 percentage points of expected calibration error. The visual-only models had higher country accuracy but flagged every prediction. Additional views reduced accuracy from one correct country in ten to zero for all three seeds. Median distance improved for two seeds and worsened for one. These ten scenes come from just Ghent and Rio de Janeiro.

The Europe-only models got one of 26 countries right per seed. The domain and heading test excludes west-facing and other-domain images from fitting and calibration, then scores the intersection of those groups on test. Its ten calibration captures represent just two countries. All three full models missed the eight near-border country labels. Novelty detection missed the mixed and inverted controls for every seed.

The [benchmark](panorama/benchmark.py) records every view and candidate distribution. The [analysis](panorama/analysis.py) includes paired city resampling, abstention curves and error percentiles. The [independent scorer](panorama/oracle.py) checks distance and expected utility. The published evidence covers 1,002 benchmark judgments and 51 tournament rounds. A judgment counts a model and view combination, so several use the same scene.

## Scope

The standalone atlas is available as a preview. No authorized GeoGuessr research interface or completed private session is available. The [community rules](https://www.geoguessr.com/community-rules) prohibit AI assistance in live rounds. This project has no live game integration. The production-size target and broader validation remain open.

[Design decisions and diagrams](docs/adr/README.md) · [Operator notes](docs/operations.md) · [Release notes](docs/preview.md)

[Rebuild the corpus](docs/walkthroughs/01-corpus.md) · [Retrain](docs/walkthroughs/02-training.md) · [Play and replay](docs/walkthroughs/03-game.md) · [Verify evidence](docs/walkthroughs/04-evidence.md)
