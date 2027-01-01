def strict(x):
    return x


def pairs(xs, ys):
    return zip(xs, ys, strict=True)
