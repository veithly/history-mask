"""Strict lexicographic comparisons on strided histories of integer samples."""

from bisect import bisect_left
from collections.abc import Iterable


def _validated(values: Iterable[int]) -> tuple[int, ...]:
    data = tuple(values)
    if not all(type(x) is int for x in data):
        raise TypeError("expected built-in integers")
    return data


def history_mask(samples: Iterable[int], threshold: Iterable[int], stride: int = 1) -> int:
    """Set bit i iff the history ending at i exceeds the newest-first threshold.

    A history stops when it hits the beginning of the sequence or reaches
    the length of the threshold. A matching proper prefix does not count.
    Empty samples and an empty threshold both give zero.
    """
    if type(stride) is not int:
        raise TypeError("stride must be a built-in integer")
    if stride <= 0:
        raise ValueError("stride must be positive")
    data = _validated(samples)
    word = _validated(threshold)
    n = len(data)
    if not n or not word:
        return 0
    stride = min(stride, n)
    word = word[: 1 + (n - 1) // stride]
    keys = sorted(set(word))
    # Threshold symbols have odd codes; each gap has its own even code.
    width = (2 * len(keys)).bit_length()
    planes = [bytearray((n + 7) // 8) for _ in range(width)]
    for i, value in enumerate(data):
        j = bisect_left(keys, value)
        rank = 2 * j + (j < len(keys) and value == keys[j])
        while rank:
            bit = rank & -rank
            planes[bit.bit_length() - 1][i // 8] |= 1 << (i % 8)
            rank ^= bit
    high_first = [int.from_bytes(p, "little") for p in reversed(planes)]
    all_bits = (1 << n) - 1
    wins = 0
    for digit in reversed(word):
        code = 2 * bisect_left(keys, digit) + 1
        equal, greater = all_bits, 0
        for j, plane in enumerate(high_first, 1):
            if code & (1 << (width - j)):
                equal &= plane
            else:
                greater |= equal & plane
                equal &= ~plane
        wins = greater | (equal & (wins << stride))
    return wins
