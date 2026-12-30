"""Pair.late for scenes that also travel, hang on the enemy or settle: everything written behind `after` happens `by`
frames later, beats are given as they are in the end. The scene hands its pair to done() before it returns it."""


def later(p, after, by):
    p.late(after, by)

    def shown(f):
        return f + by if f > after and not p._real else f

    def real(call):
        was, p._real = p._real, True
        try:
            return call()
        finally:
            p._real = was

    go, chest, near, guard, behind, grab, settle = p.go, p.chest, p.near, p.guard, p.behind, p.grab, p.settle
    p.go = lambda *keys: go(*[(shown(k[0]), *k[1:]) for k in keys])
    p.chest = lambda f, part=None: chest(shown(f), part)
    p.near = lambda f, *a: near(shown(f), *a)

    def guarded(frame, ease=None, **changes):
        f = shown(frame)
        return real(lambda: guard(f, ease, **changes))

    def behind_(frame, *a, **more):
        f = shown(frame)
        return real(lambda: behind(f, *a, **more))

    def grabbed(side, first, last, *a, **more):
        a0, a1 = shown(first), shown(last)
        return real(lambda: grab(side, a0, a1, *a, **more))

    def settled(right, left, *a, **more):
        r, l = shown(right), shown(left)
        return real(lambda: settle(r, l, *a, **more))
    p.guard, p.behind, p.grab, p.settle = guarded, behind_, grabbed, settled
    return p


def done(p):
    p._real = True
    return p
