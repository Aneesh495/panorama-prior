import unittest

import numpy as np

from panorama.partition import Place, Tree


class Hierarchy(unittest.TestCase):
    def test_derivative(self):
        places = [
            Place("FR", "1", 0, 0),
            Place("FR", "2", 0, 1),
            Place("US", "3", 0, 2),
            Place("GB", "4", 0, 3),
        ]
        for flat in (False, True):
            tree = Tree(places, flat)
            rng = np.random.default_rng(5)
            x = rng.normal(size=(4, tree.size))
            y = np.arange(4)
            mass = tree.mass(x)
            np.testing.assert_allclose(mass.sum(1), 1)
            eps = 1e-5
            delta = rng.normal(size=x.shape)
            left = -np.log(tree.mass(x - eps * delta)[y, y]).mean()
            right = -np.log(tree.mass(x + eps * delta)[y, y]).mean()
            self.assertAlmostEqual(
                (right - left) / (2 * eps), (delta * tree.gradient(x, y)).sum(), places=6
            )
