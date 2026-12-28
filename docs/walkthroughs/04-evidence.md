# Verify an experiment

```sh
make acceptance
make verify
```

[Capture](../../panorama/evidence.py) builds the bundle in a temporary directory and renames it after validation. The manifest identifies every production file, input and output by SHA-256. The revision defaults to `local`. For a tagged build use the same `REVISION` on both commands.

[The benchmark](../../panorama/benchmark.py) includes 18 trained models and two baselines. Each row links a test observation to its view hashes, country prediction, candidate distribution and error. [The stress suite](../../panorama/stress.py) measures a near-border subset, cross-country road similarities and four deliberately impossible inputs.

[The oracle](../../panorama/oracle.py) uses unit-vector chord lengths to independently check the Haversine results. It recomputes country probabilities, conditional masses, expected utility, the 80% radius and abstention. [Validation](../../panorama/validation.py) also checks the exact reference rows, training counters and tournament order.

[Verification](../../panorama/verify.py) reruns inference, then tests nine changes to the recorded evidence. Each control modifies a copy and recomputes its hashes. A fake target receipt, wrong pixel, changed score, incorrect step count, changed mass, invalid resource report, altered counter, changed aggregate and false label must all fail. A plain checksum mismatch would be insufficient evidence for these tests.

Use a new `RUN` directory for another capture. A failed run cannot overwrite an existing bundle. The hosted manifest binds the release files, while the internal manifest binds the installed package and its experiment.
