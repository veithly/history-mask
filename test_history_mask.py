"""Compare the bit-parallel result with direct Python tuple ordering."""

import itertools
import random
import unittest

from history_mask import history_mask


def reference(data, word, stride):
    result = 0
    for i in range(len(data)):
        history = tuple(data[i::-stride][:len(word)])
        if history > tuple(word):
            result |= 1 << i
    return result


class HistoryMaskTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(history_mask([], [2]), 0)
        self.assertEqual(history_mask([2], []), 0)

    def test_strict_and_short(self):
        self.assertEqual(history_mask([0, 0, 0], [0, 0]), 0)
        self.assertEqual(history_mask([1, 0], [0, 0]), 3)
        self.assertEqual(history_mask([-1, 9], [-1, -100]), 2)

    def test_large_stride(self):
        self.assertEqual(history_mask([9, 0, 9], [0, -3], 10**200), 5)

    def test_iterators_and_long_numbers(self):
        data = [10**100, 0, -(10**200), 47]
        word = [0, 10**99]
        self.assertEqual(history_mask(iter(data), iter(word)), reference(data, word, 1))

    def test_bad_input(self):
        for arg in [True, 3.0, "x", None]:
            with self.assertRaises(TypeError):
                history_mask([1, arg], [0])
            with self.assertRaises(TypeError):
                history_mask([], [arg])
            with self.assertRaises(TypeError):
                history_mask([1], [1], arg)
        for stride in [0, -1]:
            with self.assertRaises(ValueError):
                history_mask([], [], stride)

    def test_exhaustive(self):
        words = [d for m in range(5) for d in itertools.product([-1, 1], repeat=m)]
        for data, word, stride in itertools.product(words, words, [1, 2, 3]):
            self.assertEqual(history_mask(data, word, stride), reference(data, word, stride))

    def test_random(self):
        rng = random.Random(904)
        for _ in range(1000):
            data = [rng.randrange(-50, 51) for _ in range(rng.randrange(150))]
            word = [rng.randrange(-30, 31) for _ in range(rng.randrange(60))]
            stride = rng.randrange(1, 6)
            self.assertEqual(history_mask(data, word, stride), reference(data, word, stride))


if __name__ == "__main__":
    unittest.main()
