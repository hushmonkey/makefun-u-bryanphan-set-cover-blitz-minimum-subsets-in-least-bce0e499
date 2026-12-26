import os
import sys

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def solve_instance(U, masks):
    # Exact minimum set cover over elements 0..U-1; -1 if impossible.
    full = (1 << U) - 1
    masks = [m for m in dict.fromkeys(masks) if m]
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1

    n = len(masks)
    elem_sub = [[] for _ in range(U)]
    for i, m in enumerate(masks):
        x = m
        while x:
            b = x & -x
            elem_sub[b.bit_length() - 1].append(i)
            x ^= b
    for i in range(U):
        elem_sub[i].sort(key=lambda j: -masks[j].bit_count())

    chosen = 0
    remaining = full
    active = [True] * n

    # Kernelization: forced moves (element in exactly one subset) and
    # dominance (subset A is useless when another B covers everything A does).
    changed = True
    while changed:
        changed = False
        for i in range(n):
            if active[i] and (masks[i] & remaining) == 0:
                active[i] = False
                changed = True
        cand = [[] for _ in range(U)]
        for i in range(n):
            if not active[i]:
                continue
            m = masks[i] & remaining
            if not m:
                continue
            x = m
            while x:
                b = x & -x
                cand[b.bit_length() - 1].append(i)
                x ^= b
        for e in range(U):
            if not (remaining >> e) & 1:
                continue
            c = cand[e]
            if len(c) == 0:
                return -1
            if len(c) == 1:
                chosen += 1
                remaining &= ~masks[c[0]]
                active[c[0]] = False
                changed = True
        if changed:
            continue
        for i in range(n):
            if not active[i]:
                continue
            mi = masks[i] & remaining
            if mi == 0:
                continue
            for j in range(n):
                if i == j or not active[j]:
                    continue
                mj = masks[j] & remaining
                if mj and (mi | mj) == mj:
                    active[i] = False
                    changed = True
                    break

    if remaining == 0:
        return chosen

    subs = [masks[i] & remaining for i in range(n) if active[i]]
    subs = [s for s in dict.fromkeys(subs) if s]
    maxs = max(s.bit_count() for s in subs)
    lb = -(-remaining.bit_count() // maxs)

    unc = remaining
    ub = 0
    while unc:
        best = max(subs, key=lambda s: (s & unc).bit_count())
        unc &= ~best
        ub += 1

    if lb == ub:
        return chosen + lb

    esub = [[] for _ in range(U)]
    for i, s in enumerate(subs):
        x = s
        while x:
            b = x & -x
            esub[b.bit_length() - 1].append(i)
            x ^= b
    for e in range(U):
        esub[e].sort(key=lambda i: -subs[i].bit_count())

    fails = set()
    sys.setrecursionlimit(100000)

    def can(k):
        fails.clear()

        def dfs(cov, depth):
            rem = remaining & ~cov
            if rem == 0:
                return True
            if depth == k:
                return False
            key = (rem, depth)
            if key in fails:
                return False
            best_add = 0
            for s in subs:
                c = (s & rem).bit_count()
                if c > best_add:
                    best_add = c
            if best_add == 0:
                if len(fails) < 200000:
                    fails.add(key)
                return False
            need = -(-rem.bit_count() // best_add)
            if depth + need > k:
                if len(fails) < 200000:
                    fails.add(key)
                return False
            best_e = -1
            best_cnt = 1 << 30
            x = rem
            while x:
                b = x & -x
                e = b.bit_length() - 1
                x ^= b
                cnt = 0
                for i in esub[e]:
                    if subs[i] & rem:
                        cnt += 1
                        if cnt >= best_cnt:
                            break
                if cnt < best_cnt:
                    best_cnt = cnt
                    best_e = e
                    if best_cnt <= 1:
                        break
            e = best_e
            for i in esub[e]:
                s = subs[i]
                add = s & rem
                if not add:
                    continue
                if dfs(cov | s, depth + 1):
                    return True
            if len(fails) < 200000:
                fails.add(key)
            return False

        return dfs(0, 0)

    ans = chosen + ub
    for k in range(lb, ub):
        if can(k):
            ans = chosen + k
            break
    return ans


def main():
    names = sorted(os.listdir(INPUT_DIR))
    inn = None
    for nm in names:
        if nm.endswith(".in"):
            inn = nm
            break
    if inn is None:
        return
    with open(os.path.join(INPUT_DIR, inn), "r") as f:
        data = f.read()
    out_lines = []
    pos = 0

    def tok():
        nonlocal pos
        while pos < len(data) and data[pos] in " \t\r\n":
            pos += 1
        start = pos
        while pos < len(data) and data[pos] not in " \t\r\n":
            pos += 1
        return int(data[start:pos])

    T = tok()
    for _ in range(T):
        U = tok()
        M = tok()
        masks = []
        for _ in range(M):
            k = tok()
            m = 0
            for _ in range(k):
                m |= 1 << tok()
            masks.append(m)
        out_lines.append(str(solve_instance(U, masks)))

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stem = inn[:-3]
    with open(os.path.join(OUTPUT_DIR, stem + ".out"), "w") as f:
        f.write("\n".join(out_lines))
        if out_lines:
            f.write("\n")


main()
