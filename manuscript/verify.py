from itertools import combinations


def connected(neighbors, allowed):
    reached = frontier = allowed & -allowed
    while frontier:
        vertex = frontier & -frontier
        adjacent = neighbors[vertex.bit_length() - 1]
        new = adjacent & allowed & ~reached
        reached |= new
        frontier = (frontier ^ vertex) | new
    return reached == allowed and allowed != 0


def adjacency(order, edges):
    neighbors = [0] * order
    for first, second in edges:
        neighbors[first] |= 1 << second
        neighbors[second] |= 1 << first
    return neighbors


def bounds(order, marks):
    unmarked = order - marks
    quotient, remainder = divmod(unmarked, marks)
    return [1] + [
        (marks - remainder) * max(quotient - size + 1, 0)
        + remainder * max(quotient - size + 2, 0)
        for size in range(1, unmarked + 1)
    ]


def profile(neighbors, marked, whole):
    available = whole ^ marked
    counts = [0] * (available.bit_count() + 1)
    deletion = available
    while True:
        if connected(neighbors, whole ^ deletion):
            counts[deletion.bit_count()] += 1
        if not deletion:
            return counts
        deletion = (deletion - 1) & available


def check_graphs():
    for order in range(3, 6):
        whole = (1 << order) - 1
        edges = list(combinations(range(order), 2))
        observed = 0
        for mask in range(1 << len(edges)):
            neighbors = adjacency(order, (edge for index, edge in enumerate(edges)
                                          if mask & (1 << index)))
            if not connected(neighbors, whole) or any(
                not connected(neighbors, whole ^ (1 << vertex)) for vertex in range(order)
            ):
                continue
            observed += 1
            for marked in range(1, whole + 1):
                counts = profile(neighbors, marked, whole)
                expected = bounds(order, marked.bit_count())
                if any(count < lower for count, lower in zip(counts, expected, strict=True)):
                    raise ValueError((order, mask, marked, counts, expected))
                if 2 * marked.bit_count() >= order:
                    unmarked = whole ^ marked
                    outside = [1 << vertex for vertex in range(order) if unmarked & (1 << vertex)]
                    pair_cuts = all(not connected(neighbors, whole ^ first ^ second)
                                    for first, second in combinations(outside, 2))
                    if (sum(counts) == 1 + len(outside)) != pair_cuts:
                        raise ValueError((order, mask, marked, counts, pair_cuts))
        print(f"Order {order}: {observed} labeled 2-connected graphs, "
              f"{observed * whole} marked sets; size bounds and the pair-cut criterion hold.")


def check_cycles():
    observed = 0
    for order in range(3, 13):
        whole = (1 << order) - 1
        neighbors = adjacency(order, ((vertex, (vertex + 1) % order) for vertex in range(order)))
        for marks in range(1, order + 1):
            quotient, remainder = divmod(order - marks, marks)
            marked = position = 0
            for gap_index in range(marks):
                marked |= 1 << position
                position += 1 + quotient + (gap_index < remainder)
            counts = profile(neighbors, marked, whole)
            expected = bounds(order, marks)
            if counts != expected:
                raise ValueError((order, marks, counts, expected))
            observed += 1
    print(f"Orders 3–12: {observed} balanced cycle mark placements; all sizes attain equality.")


if __name__ == "__main__":
    check_graphs()
    check_cycles()
