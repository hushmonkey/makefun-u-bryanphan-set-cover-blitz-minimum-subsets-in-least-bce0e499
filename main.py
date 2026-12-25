"""Set Cover Blitz: exact minimum cover, as fast as possible.

Reads /input/<id>.in (one case id per run, or every *.in in /input when run
without arguments) and writes /output/<id>.out with one answer per instance:
the fewest subsets whose union is the whole universe, or -1 when impossible.

Pure Python 3 standard library only: bitmask sets, memoised branch and bound.
"""
import sys
import os


def read_instances(path):
    with open(path, 'r') as f:
        data = f.read().split()
    pos = 0
    T = int(data[pos]); pos += 1
    inst = []
    for _ in range(T):
        U = int(data[pos]); M = int(data[pos + 1]); pos += 2
        masks = []
        for _ in range(M):
            k = int(data[pos]); pos += 1
            m = 0
            for _ in range(k):
                m |= 1 << int(data[pos]); pos += 1
            masks.append(m)
        inst.append((U, masks))
    return inst


def solve_instance(U, masks):
    full = (1 << U) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1

    # Dedupe, drop empty subsets.
    masks = list(dict.fromkeys(m for m in masks if m != 0))
    if full in masks:
        return 1

    # Dominated subset A (A ⊆ B for some other B) never helps a minimum cover.
    masks.sort(key=lambda m: -m.bit_count())
    nd = []
    for i, a in enumerate(masks):
        dominated = False
        for j, b in enumerate(masks):
            if i != j and (a | b) == b:
                dominated = True
                break
        if not dominated:
            nd.append(a)
    masks = nd
    pop = tuple(m.bit_count() for m in masks)

    # Element -> indices of masks containing it (larger masks first).
    elem_to = [[] for _ in range(U)]
    for i, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm
            elem_to[b.bit_length() - 1].append(i)
            mm ^= b
    for e in range(U):
        elem_to[e].sort(key=lambda i: -pop[i])

    lb_cache = {}

    def lb_of(uncovered):
        v = lb_cache.get(uncovered)
        if v is None:
            c = uncovered.bit_count()
            maxg = 0
            for m in masks:
                g = (m & uncovered).bit_count()
                if g > maxg:
                    maxg = g
            lb = (c + maxg - 1) // maxg
            u = uncovered
            ic = 0
            while u:
                b = u & -u
                e = b.bit_length() - 1
                ic += 1
                ct = 0
                for i in elem_to[e]:
                    ct |= masks[i]
                u &= ~ct
            v = lb if lb > ic else ic
            lb_cache[uncovered] = v
        return v

    # Greedy upper bound (always achievable, so exact <= ub).
    uncovered = full
    ub = 0
    while uncovered:
        best_g = 0
        best_m = 0
        for m in masks:
            g = (m & uncovered).bit_count()
            if g > best_g:
                best_g = g
                best_m = m
        uncovered &= ~best_m
        ub += 1

    lb_full = lb_of(full)
    if ub == lb_full:
        return ub

    can_cache = {}

    def can(uncovered, rem):
        if uncovered == 0:
            return True
        if rem <= 0:
            return False
        if lb_of(uncovered) > rem:
            return False
        key = (uncovered, rem)
        v = can_cache.get(key)
        if v is None:
            # Branch on the uncovered element with the fewest candidates.
            best_cand = None
            u = uncovered
            while u:
                b = u & -u
                e = b.bit_length() - 1
                cand = [i for i in elem_to[e] if masks[i] & uncovered]
                if not cand:
                    best_cand = None
                    break
                if best_cand is None or len(cand) < len(best_cand):
                    best_cand = cand
                    if len(cand) == 1:
                        break
                u ^= b
            if best_cand is None:
                v = False
            elif len(best_cand) == 1:
                v = can(uncovered & ~masks[best_cand[0]], rem - 1)
            else:
                v = False
                for i in best_cand:
                    if can(uncovered & ~masks[i], rem - 1):
                        v = True
                        break
            can_cache[key] = v
        return v

    ans = lb_full
    while not can(full, ans):
        ans += 1
        if ans > ub:
            return ub
    return ans


def run_one(in_path, out_path):
    inst = read_instances(in_path)
    ans = [str(solve_instance(U, masks)) for U, masks in inst]
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    with open(out_path, 'w') as f:
        f.write('\n'.join(ans))
        if ans:
            f.write('\n')


def main():
    argv = sys.argv[1:]
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    case_id = os.environ.get('MAKEFUN_CASE_ID')

    if len(argv) >= 2:
        run_one(argv[0], argv[1])
        return
    if len(argv) == 1:
        a = argv[0]
        if os.path.exists(a):
            run_one(a, os.path.join(out_dir, os.path.splitext(os.path.basename(a))[0] + '.out'))
        else:
            run_one(os.path.join(in_dir, a + '.in'), os.path.join(out_dir, a + '.out'))
        return
    if case_id:
        run_one(os.path.join(in_dir, case_id + '.in'), os.path.join(out_dir, case_id + '.out'))
        return
    if os.path.isdir(in_dir):
        os.makedirs(out_dir, exist_ok=True)
        for name in sorted(os.listdir(in_dir)):
            if name.endswith('.in'):
                run_one(os.path.join(in_dir, name),
                        os.path.join(out_dir, name[:-3] + '.out'))


if __name__ == '__main__':
    main()
