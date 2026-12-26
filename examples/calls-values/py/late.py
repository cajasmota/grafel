import requests


def late_with():
    with open("x") as f:
        requests.get(late_with_url)
        late_with_url = "https://example.test/r4/late"


def late_if(ok):
    if ok:
        requests.get(late_if_url)
        late_if_url = "https://example.test/r4/if"


def late_try():
    try:
        requests.get(late_try_url)
        late_try_url = "https://example.test/r4/try"
    except Exception:
        pass


def loop_for(xs):
    for x in xs:
        requests.get(for_url)
        for_url = "https://example.test/r4/for"


def loop_while(ok):
    while ok:
        requests.get(while_url)
        while_url = "https://example.test/r4/while"


def kind_get(kind):
    requests.get(f"https://example.test/r4/kinds/{kind}")


# The variable of a loop over a list: each item reaches the wrapper, also from the header of an inner loop.
def loop_kinds():
    for kind in ["alpha", "beta"]:
        kind_get(kind)


def loop_nested():
    for kind in ["gamma", "delta"]:
        for entry in kind_get(kind):
            print(entry)
