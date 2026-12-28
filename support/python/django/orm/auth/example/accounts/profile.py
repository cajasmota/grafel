"""Reads of a user model without db_table."""
from accounts.models import Member


def members():
    return Member.objects.all()
