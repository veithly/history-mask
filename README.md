# History Mask

Find every position where the latest reading, breaking ties by successively
older readings, strictly beats a reference pattern. Works with signed integers
of any size. Python 3.10+, standard library only.

>>> from history_mask import history_mask
>>> values = [4, 1, 4, 6, 4]
>>> mask = history_mask(values, [4, 3])
>>> [i for i in range(len(values)) if (mask >> i) & 1]
[3, 4]

At index 0 there is no second reading, so the matching one-symbol prefix
does not win. At index 2, the pair (4, 1) loses to (4, 3). Index 3 wins
outright and index 4 wins because its previous reading was 6.
For alternating sensor channels, compare only readings from the same channel:

>>> history_mask(values, [4, 3], stride=2).bit_count()
3

Inputs are finite iterables of built-in integers (not bools); stride must
be a positive built-in integer. The reference pattern is newest first.
After at most its length in samples, equality loses. An empty pattern
or empty data returns zero. The result is one integer, with bit i referring
to the zero-based input index i.

## How it works

Compress the pattern alphabet to odd ranks, keeping the intervening even
ranks for every other sample. Store rank bits in separate integer bit planes.
For each pattern digit, compare all positions at once, high bit first.
Scanning the pattern from oldest to newest, a position wins if its sample
is greater, or if it is equal and the preceding history won. A left shift
by the stride aligns that preceding result. No padding symbol is required.

For n samples, m relevant pattern digits and d distinct relevant digits,
packing takes O(n log(d+1)) small operations after sorting the alphabet.
The scan takes O(m log(d+1)) operations on integers up to 2n bits wide.
Besides the materialized inputs and alphabet, bit planes need O(n log(d+1))
bits. Each operation on a wide integer still scales with its length.

Run python -m unittest and python -m doctest README.md. Tests include
2,883 exhaustive binary and 1,000 randomized comparisons with tuple order.
