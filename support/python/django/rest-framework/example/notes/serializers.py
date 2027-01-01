from rest_framework import serializers

from notes.models import Note, Tag


class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note


class AuditSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note

    def create(self, validated_data):
        return Note.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.save()
        return instance


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = "__all__"


class ListFieldsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ["text"]


class DynamicFieldsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = [name for name in ("text",)]


class PlainSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=30, required=False, read_only=True)
    profile = ProfileSerializer(read_only=True)

    def create(self, validated_data):
        return validated_data

    def update(self, instance, validated_data):
        return instance


class BaseSerializer(serializers.ModelSerializer):
    common = serializers.CharField(max_length=10)

    class Meta:
        model = Note
        fields = ["closed"]


class ChildSerializer(BaseSerializer):
    text = serializers.CharField()

    class Meta(BaseSerializer.Meta):
        fields = ["closed"]


class NoMetaChildSerializer(BaseSerializer):
    extra = serializers.CharField()


class RemovedFieldSerializer(BaseSerializer):
    common = None
    text = serializers.CharField()


class LeftSerializer(serializers.Serializer):
    shared = serializers.IntegerField()


class RightSerializer(serializers.Serializer):
    shared = serializers.CharField()


class TwoBaseSerializer(LeftSerializer, RightSerializer):
    pass
