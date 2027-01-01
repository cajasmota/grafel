"""User model + a custom manager for the golden fixture."""
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.db import models
from users.other_fields import CustomForeignKey, ForeignKey as OtherForeignKey


class ActiveUserManager(models.Manager):
    """Custom manager that filters to active users only."""

    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)

    def by_email(self, email):
        return self.get_queryset().filter(email=email)


class User(models.Model):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    mentor = models.ForeignKey("self", null=True, on_delete=models.SET_NULL)
    sponsor = models.ForeignKey("self", null=True, on_delete=models.SET_NULL)

    objects = models.Manager()
    active = ActiveUserManager()

    class Meta:
        ordering = ["email"]

    def full_label(self):
        return f"{self.name} <{self.email}>"


class Team(models.Model):
    name = models.CharField(max_length=100)


class Tag(models.Model):
    name = models.CharField(max_length=100)


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    team = models.ForeignKey("Team", on_delete=models.CASCADE)
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE)
    other_tag = models.ForeignKey("catalog.Tag", on_delete=models.CASCADE)
    same_tag = models.ForeignKey("Tag", on_delete=models.CASCADE)
    fake = OtherForeignKey("users.User", on_delete=models.CASCADE)
    generic = GenericForeignKey("content_type", "object_id")
    gone = models.ForeignKey("users.Missing", on_delete=models.CASCADE)


class Audit(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)


class CatalogRef(models.Model):
    labeled = models.ForeignKey("store.Product", on_delete=models.CASCADE)


class Note(models.Model):
    author = models.ForeignKey(to=Team, on_delete=models.CASCADE)


class CustomFk(models.Model):
    target = CustomForeignKey("users.Team", on_delete=models.CASCADE)


class AbstractBase(models.Model):
    parent = models.ForeignKey("self", on_delete=models.CASCADE)

    class Meta:
        abstract = True


class SubItem(AbstractBase):
    title = models.CharField(max_length=100)


class Item(models.Model):
    tags = models.ManyToManyField(Tag, through="ItemTag")


class ItemTag(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)


class Comment(models.Model):
    target_type = models.ForeignKey("contenttypes.ContentType", on_delete=models.CASCADE)
    target_class = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    product = GenericRelation("catalog.Product")
    team = GenericRelation(to="Team")
