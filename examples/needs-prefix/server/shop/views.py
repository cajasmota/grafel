from rest_framework.decorators import api_view


@api_view(["GET"])
def notes(request, pk):
    return None


@api_view(["GET"])
def users(request):
    return None


@api_view(["GET"])
def users_v2(request):
    return None


@api_view(["GET"])
def one(request, x):
    return None


@api_view(["GET"])
def billing_users(request):
    return None


@api_view(["GET"])
def widgets(request):
    return None


@api_view(["GET"])
def payers(request):
    return None


@api_view(["GET"])
def remittance_lines(request, remittance_id):
    return None


@api_view(["GET"])
def facilities(request):
    return None


@api_view(["GET"])
def claim(request, claim_id):
    return None


@api_view(["GET"])
def claim_pdf(request, claim_id):
    return None


@api_view(["GET"])
def recents(request, entity):
    return None


@api_view(["GET"])
def recents_shops(request):
    return None


@api_view(["GET"])
def recents_part(request, entity, part):
    return None
