"""Two largest distinct endpoints of strictly increasing addition chains."""

from itertools import combinations


def words(d, f, b):
    """A word begins with D. Place its b positive A runs after chosen D's."""
    if f == b == 0:
        yield "D" * d
        return
    if b < 1 or b > min(d, f):
        return
    for cuts in combinations(range(1, f), b - 1):
        boundaries = (0,) + cuts + (f,)
        lengths = [end - start for start, end in zip(boundaries, boundaries[1:])]
        for positions in combinations(range(d), b):
            blocks = ["D"] * d
            for pos, length in zip(positions, lengths):
                blocks[pos] += "A" * length
            yield "".join(blocks)


def suffix_bounds(word):
    """At step k, the largest possible finish is u*previous + v*last.

    The two largest entries p<q become (q,2q) on D. On A the largest
    permitted sum is p+q. Both updates are nondecreasing in each argument,
    so applying these choices through the suffix attains an upper bound
    for every possible parent selection. Compute the coefficients backwards.
    """
    u, v = 0, 1
    bounds = [(u, v)]
    for step in reversed(word):
        if step == "D":
            u, v = 0, u + 2 * v
        else:
            u, v = v, u + v
        bounds.append((u, v))
    return list(reversed(bounds))


def search(d, f, b):
    """Return (rank, endpoint, word, values, parents) for each winning history.

    The sequence starts at 1. Parents are unordered zero-based index pairs,
    represented in increasing order with repetition allowed. A denotes any
    increasing sum smaller than the double of the most recent value.
    """
    # All words begin with D, so a fictitious penultimate value of 0 can
    # be used at the root. Visit words in descending attainable maximum.
    candidates = sorted(((suffix_bounds(w)[0][1], w) for w in words(d, f, b)),
                        reverse=True)
    layers = {}
    # A positive floor is the second largest distinct endpoint already found.
    floor = 0
    values = [1]
    parents = []

    def visit(k):
        nonlocal floor
        if k == len(word):
            endpoint = values[-1]
            layers.setdefault(endpoint, []).append((word, tuple(values), tuple(parents)))
            if len(layers) > 2:
                del layers[min(layers)]
            if len(layers) == 2:
                floor = min(layers)
            return

        last = k
        if word[k] == "D":
            choices = ((last, last),)
        else:
            # Visit all unordered pairs except (last, last), the D step.
            choices = ((i, j) for j in range(last, -1, -1)
                       for i in range(min(j, last - 1), -1, -1))
        u, v = bounds[k + 1]
        for i, j in choices:
            next_value = values[i] + values[j]
            if next_value <= values[-1] or u * values[-1] + v * next_value < floor:
                continue
            values.append(next_value)
            parents.append((i, j))
            visit(k + 1)
            parents.pop()
            values.pop()

    for maximum, word in candidates:
        if maximum < floor:
            break
        bounds = suffix_bounds(word)
        visit(0)

    return [(rank, endpoint, word, sequence, history)
            for rank, endpoint in enumerate(sorted(layers, reverse=True), 1)
            for word, sequence, history in sorted(layers[endpoint])]
