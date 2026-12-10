DATA_A = list(range(1200))
DATA_B = list(range(600, 1800))


def find_common_slow():
    """O(n^2) nested loop bottleneck."""
    common = []
    for x in DATA_A:
        for y in DATA_B:
            if x == y:
                common.append(x)
    return common


def find_common_fast():
    """O(n) set-based optimization."""
    lookup = set(DATA_B)
    return [x for x in DATA_A if x in lookup]


def membership_in_loop_antipattern():
    """Hidden O(n^2) caused by 'in' check on a list inside a loop."""
    matches = 0
    for item in DATA_A:
        if item in DATA_B:
            matches += 1
    return matches


def naive_fibonacci(n=14):
    """O(2^n) exponential branching recursion."""
    if n <= 1:
        return n
    return naive_fibonacci(n - 1) + naive_fibonacci(n - 2)
