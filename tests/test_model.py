import unittest

import numpy as np

from panorama.features import Batch
from panorama.model import Network
from panorama.partition import Place


class Encoder(unittest.TestCase):
    def test_backward(self):
        rng = np.random.default_rng(3)
        data = Batch(*(rng.normal(size=shape) for shape in [(3, 96, 48), (3, 108), (3, 36)]))
        net = Network(
            [Place("FR", "a", 0, 0), Place("DE", "b", 0, 0), Place("US", "c", 0, 0)], "full", 12
        )
        labels = np.arange(3)
        _, grads = net.gradient(data, labels)
        for key, array in net.weights.items():
            index = np.unravel_index(np.abs(grads[key]).argmax(), array.shape)
            previous = array[index]

            def loss(offset, array=array, index=index, previous=previous):
                array[index] = previous + offset
                return net.gradient(data, labels)[0]

            numerical = (loss(1e-5) - loss(-1e-5)) / 2e-5
            array[index] = previous
            self.assertAlmostEqual(numerical, grads[key][index], places=6)
