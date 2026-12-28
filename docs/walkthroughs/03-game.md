# Play a round and test the second view

```sh
make demo
```

Open [the local atlas](http://127.0.0.1:8740/). Click the map or enter decimal latitude and longitude. The orange pin is your guess. The dark pin is the model's best expected score. Select a country to zoom to its strongest candidate. Hover a candidate to see its total mass and mass conditional on the country.

[The server](../../panorama/server.py) sends only the requested scene, credits and probabilities. The [browser](../../panorama/web/app.js) keeps the pin local until submission. [Game logic](../../panorama/game.py) looks up the truth only for scoring. It saves the view hashes, candidate predictions, guess and result together. A local copy of the corpus is inspectable, so the challenge is blind at the model boundary.

Round 4 has two views. Choose **Add second view** and compare the country probabilities. [Inference](../../panorama/inference.py) averages the two posteriors for each seed and then averages the seeds. The model reports the largest novelty ratio. [The atlas](../../panorama/predict.py) selects the medoid maximizing expected points, which can be in a different country from the largest marginal probability.

The browser keeps the most recent result for each round in local storage. **Save replay** downloads a portable JSON record. Load it under **Replay** or run `panorama replay atlas-4.json`. The server recomputes the scene and score before displaying the result.
