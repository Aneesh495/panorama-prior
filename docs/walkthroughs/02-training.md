# Reproduce the weights

Use a fresh output path. The bundled OCR vectors let this work offline without a Tesseract installation.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -m scripts.retrain runs/retrained
```

[Feature extraction](../../panorama/features.py) indexes the 251 views by their pixel digests. [The frozen RGB inputs](../../panorama/raster.py) fix the decoder output across machines. [Cohort selection](../../panorama/cohort.py) determines the training, calibration and test labels. Only the first view of each training capture enters the optimizer. The [scaler](../../panorama/scale.py) uses training data exclusively.

[The encoder](../../panorama/model.py) applies one learned patch transform across 96 positions and pools the result into 12 regions. A 64-unit hidden layer feeds the [conditional probability tree](../../panorama/partition.py). The tree supplies the gradient for each branch on the correct route. [Adam](../../panorama/fit.py) updates the weights for 48 epochs with batches of 16.

[Calibration](../../panorama/calibration.py) minimizes country log loss on separate cities. The novelty threshold uses the 90th percentile of distances from calibration vectors to their nearest training vectors. [Checkpoint restoration](../../panorama/checkpoint.py) checks the dataset binding, support, initialization, array shapes and final weight digest.

The [retraining script](../../scripts/retrain.py) compares 18 trajectories, including the initial and final weight digests. Different numerical libraries can change the last bits of a weight. That check is exact. The inference replay allows small floating-point differences while keeping decisions and integer scores exact.
