import requests

BASE = "https://example.test"


def paginated_search(path, params):
    return requests.get(f"{BASE}/r4/{path}", params=params)


def check_a():
    return paginated_search("Location", {})


def check_b():
    return paginated_search("Guest", {})
