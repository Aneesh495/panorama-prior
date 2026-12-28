import numpy as np

from .records import require


def marginal(mass, places):
    countries = sorted({p.country for p in places})
    grouped = np.stack(
        [mass[:, [p.country == c for p in places]].sum(axis=1) for c in countries], axis=1
    )
    return countries, grouped


def temperature(net, batch, rows):
    logits = net.forward(batch)[0]
    grid = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0]
    losses = []
    for candidate in grid:
        countries, p = marginal(net.tree.mass(logits, candidate), net.tree.places)
        target = np.array([countries.index(row.country) for row in rows])
        loss = -np.log(p[np.arange(len(rows)), target].clip(1e-12)).mean()
        losses.append(float(loss))
    return grid[int(np.argmin(losses))], dict(zip(map(str, grid), losses, strict=True))


def distances(query, reference):
    require(
        len(reference) > 0 and query.shape[1] == reference.shape[1], "missing novelty reference"
    )
    sq = (query**2).sum(1, keepdims=True) + (reference**2).sum(1) - 2 * query @ reference.T
    return np.sqrt(np.maximum(sq.min(1), 0))


def novelty(net, train, calibration):
    reference = net.forward(train)[1][0]
    query = net.forward(calibration)[1][0]
    threshold = float(np.quantile(distances(query, reference), 0.90))
    return reference, threshold
