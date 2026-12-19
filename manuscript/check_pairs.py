from itertools import combinations, combinations_with_replacement
from verify import adjacency, connected


def lower(order, marked_count, pair_count):
    unmarked = order - marked_count
    return [1] + [max(0, unmarked - (marked_count + pair_count) * (size - 1))
                  for size in range(1, unmarked + 1)]


def deletions(neighbors, marked, whole):
    available = whole ^ marked
    result = []
    deletion = available
    while True:
        if connected(neighbors, whole ^ deletion):
            result.append(deletion)
        if not deletion:
            return result
        deletion = (deletion - 1) & available


def counts(sets, pairs, unmarked):
    result = [0] * (unmarked + 1)
    for deletion in sets:
        if all(deletion & pair != pair for pair in pairs):
            result[deletion.bit_count()] += 1
    return result


def check_equality(sets, family, available, h, observed, expected):
    admissible = {d for d in sets if all(d & p != p for p in family)}
    edges = [d for d in admissible if d.bit_count() == 2]
    m = available.bit_count()
    if len(edges) != max(0, m - h):
        assert sum(observed) > sum(expected)
        return
    graph = {1 << i: [] for i in range(available.bit_length()) if available >> i & 1}
    for edge in edges:
        x = edge & -edge
        y = edge ^ x
        graph[x].append(y)
        graph[y].append(x)
    unseen = set(graph)
    intervals = {0}
    lengths = []
    while unseen:
        start = next(v for v in unseen if len(graph[v]) <= 1)
        path = []
        vertex = start
        while vertex:
            unseen.remove(vertex)
            path.append(vertex)
            rest = [v for v in graph[vertex] if v in unseen]
            assert len(rest) <= 1
            vertex = rest[0] if rest else 0
        lengths.append(len(path))
        for i in range(len(path)):
            for j in range(i + 1, len(path) + 1):
                intervals.add(sum(path[i:j]))
    assert intervals == admissible and len(lengths) == min(m, h)
    lengths.extend([0] * (h - len(lengths)))
    assert (max(lengths) - min(lengths) <= 1) == (sum(observed) == sum(expected))


def check_pair_constraints():
    for order in range(3, 6):
        whole = (1 << order) - 1
        edges = list(combinations(range(order), 2))
        pairs = [(1 << first) | (1 << second) for first, second in edges]
        families = [family for size in range(3)
                    for family in combinations_with_replacement(pairs, size)]
        tested = 0
        for mask in range(1 << len(edges)):
            neighbors = adjacency(order, (edge for index, edge in enumerate(edges)
                                            if mask & (1 << index)))
            if not connected(neighbors, whole) or any(
                not connected(neighbors, whole ^ (1 << vertex)) for vertex in range(order)
            ):
                continue
            for marked in range(1, whole + 1):
                sets = deletions(neighbors, marked, whole)
                marked_count = marked.bit_count()
                for family in families:
                    observed = counts(sets, family, order - marked_count)
                    expected = lower(order, marked_count, len(family))
                    assert all(actual >= minimum for actual, minimum in zip(observed, expected, strict=True))
                    check_equality(sets, family, whole ^ marked, marked_count + len(family), observed, expected)
                    tested += 1
        print(f"Order {order}: {tested} graph/mark/pair-family triples with 0–2 pairs. Size bounds and path criterion hold.")


def cycle_configuration(order, marked_count, pair_count):
    unmarked = order - marked_count
    blocks = marked_count + pair_count
    if unmarked >= blocks:
        quotient, remainder = divmod(unmarked, blocks)
        lengths = [quotient + (index < remainder) for index in range(blocks)]
        gaps = [[length] for length in lengths[:marked_count - 1]] + [lengths[marked_count - 1:]]
    elif unmarked >= marked_count:
        gaps = [[1] for _ in range(marked_count - 1)] + [[1] * (unmarked - marked_count + 1)]
    else:
        gaps = [[int(index < unmarked)] for index in range(marked_count)]
    marked = position = 0
    pairs = []
    for gap in gaps:
        marked |= 1 << position
        position += 1
        for index, length in enumerate(gap):
            if index:
                pairs.append((1 << (position - 1)) | (1 << position))
            position += length
    assert position == order and len(pairs) <= pair_count
    pairs.extend([3] * (pair_count - len(pairs)))
    return marked, pairs


def check_sharpness():
    tested = 0
    for order in range(3, 13):
        whole = (1 << order) - 1
        neighbors = adjacency(order, ((vertex, (vertex + 1) % order) for vertex in range(order)))
        for marked_count in range(1, order + 1):
            for pair_count in range(order + 1):
                marked, pairs = cycle_configuration(order, marked_count, pair_count)
                sets = deletions(neighbors, marked, whole)
                observed = counts(sets, pairs, order - marked_count)
                expected = lower(order, marked_count, pair_count)
                assert observed == expected
                check_equality(sets, pairs, whole ^ marked, marked_count + pair_count, observed, expected)
                tested += 1
    print(f"Orders 3–12: {tested} cycle configurations with 0–k pairs; all size bounds attained.")


if __name__ == '__main__':
    check_pair_constraints()
    check_sharpness()
