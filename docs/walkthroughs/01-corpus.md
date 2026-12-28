# Rebuild a street scene

Begin with an entry in [the import manifest](../../panorama/data/manifest.json). Its ID identifies one source JPEG. The manifest fixes the SHA-256 digest, city and split before any training. [The rights file](../../panorama/data/rights.json) supplies the corresponding photo and sequence metadata, including the contributor and the public and blur flags.

```sh
.venv/bin/python -m panorama audit
.venv/bin/python -m scripts.restore_corpus runs/cache runs/restored
```

The second command can fetch missing source images from KartaView. It checks the digest before storing each response. A cache hit must pass the same check. A missing or changed remote image stops the restore. The released wheel already contains all 251 rendered views.

[Ingest](../../panorama/ingest.py) reads metadata separately from [RGB decoding](../../panorama/pixels.py). A flat shot is cropped to 800 × 450. A sphere produces two [perspective samples](../../panorama/project.py). The view name is the digest of the newly encoded JPEG. The renderer does not introduce the original filename, location or date into the model input.

[Audit](../../panorama/audit.py) checks application segments, dimensions, exact hashes, group overlap, nearest geographic neighbors and perceptual similarity. The restored ledger must match the published ledger byte for byte. The expected digest is `ce63843dc1cac46f8ef274b1cfa7bedb9588b27fd3726bf501ab1f75ba92fe5f`. See [source policy](../../panorama/data/ATTRIBUTION.md) for credits and permitted uses.
