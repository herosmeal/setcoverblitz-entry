import os


def solve_one(u, subsets):
    # subsets: list of lists of elements. Returns min cover size or -1.
    freq = [0] * u
    sumsz = [0] * u
    for s in subsets:
        for e in s:
            freq[e] += 1
            sumsz[e] += len(s)
    if 0 in freq:
        return -1
    # Remap elements so elements in few/small subsets get low bits: the
    # lowest set bit of an uncovered mask is then a hard-to-cover element,
    # used both for branching and for the packing bound below.
    order = sorted(range(u), key=lambda e: (sumsz[e], freq[e]))
    bit = [0] * u
    for i, e in enumerate(order):
        bit[e] = 1 << i
    masks = set()
    for s in subsets:
        m = 0
        for e in s:
            m |= bit[e]
        if m:
            masks.add(m)
    bc = int.bit_count
    masks = sorted(masks, key=bc, reverse=True)
    full = (1 << u) - 1
    if bc(masks[0]) == u:
        return 1
    # pref[k] = most elements k subsets can cover (k largest sizes).
    pref = [0]
    for m in masks:
        pref.append(pref[-1] + bc(m))
    # elem_sets[e]: masks containing e, largest first.
    # conf[e]: every element sharing some subset with e.
    elem_sets = [[] for _ in range(u)]
    conf = [0] * u
    for m in masks:
        x = m
        while x:
            b = x & -x
            e = b.bit_length() - 1
            elem_sets[e].append(m)
            conf[e] |= m
            x ^= b
    elem_sets = [tuple(x) for x in elem_sets]

    def packing(mask, limit):
        # Greedy maximal set of elements no two of which share a subset;
        # each needs its own subset, so the count is a lower bound.
        c = 0
        while mask:
            e = (mask & -mask).bit_length() - 1
            c += 1
            if c > limit:
                return c
            mask &= ~conf[e]
        return c

    lb = 1
    while pref[lb] < u:
        lb += 1
    p = packing(full, u)
    if p > lb:
        lb = p

    # Greedy upper bound, scoring a subset by the rarity of the elements
    # it newly covers; if it meets the lower bound we are done.
    weight = [1000 // freq[order[i]] for i in range(u)]

    def wsum(mask):
        total = 0
        while mask:
            b = mask & -mask
            total += weight[b.bit_length() - 1]
            mask ^= b
        return total

    uncovered = full
    greedy = 0
    while uncovered:
        best = max(masks, key=lambda m: wsum(m & uncovered))
        uncovered &= ~best
        greedy += 1
    if greedy == lb:
        return greedy

    # failed[mask] = largest k proven unable to cover mask; any smaller
    # k is then also impossible, so the memo check in can() prunes soundly.
    failed = {}

    def can(mask, k, pref=pref, conf=conf, elem_sets=elem_sets,
            failed=failed, masks=masks, bc=bc):
        # Can mask be covered by k subsets?
        if not mask:
            return True
        if failed.get(mask, -1) >= k:
            return False
        pop = bc(mask)
        if pop > pref[k]:
            return False
        # Packing bound.
        c = 0
        mm = mask
        while mm:
            e = (mm & -mm).bit_length() - 1
            c += 1
            if c > k:
                return False
            mm &= ~conf[e]
        if k == 1:
            ok = any(m & mask == mask for m in masks)
            if not ok:
                failed[mask] = 1
            return ok
        # Branch on the hardest uncovered element: some subset covering
        # it must be chosen. A chosen subset must newly cover at least
        # min_gain elements, or the remaining k-1 cannot finish.
        e = (mask & -mask).bit_length() - 1
        min_gain = pop - pref[k - 1]
        cands = elem_sets[e]
        if pop > 18:
            parts = [(bc(m & mask), -i, m) for i, m in enumerate(cands)
                     if bc(m & mask) >= min_gain]
            parts.sort(reverse=True)
            for _, _, m in parts:
                if can(mask & ~m, k - 1):
                    return True
        elif min_gain <= 1:
            for m in cands:
                if can(mask & ~m, k - 1):
                    return True
        else:
            for m in cands:
                if bc(m & mask) >= min_gain and can(mask & ~m, k - 1):
                    return True
        if failed.get(mask, -1) < k:
            failed[mask] = k
        return False

    k = lb
    while k < greedy:
        if can(full, k):
            return k
        k += 1
    return greedy


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [n for n in os.listdir(in_dir) if n.endswith(".in")][0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 1
    out = []
    for _ in range(nums[0]):
        u = nums[pos]
        m = nums[pos + 1]
        pos += 2
        subsets = []
        for _ in range(m):
            k = nums[pos]
            pos += 1
            subsets.append(nums[pos:pos + k])
            pos += k
        out.append(str(solve_one(u, subsets)))
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
