from rest_framework import serializers
from .models import Board


class BoardSerializer(serializers.ModelSerializer):

    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Board

        fields = [
            "id",
            "title",
            "description",
            "owner",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "owner",
            "created_at",
            "updated_at",
        ]

    def validate_title(self, value):

        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Board title cannot be empty."
            )

        if len(value) < 3:
            raise serializers.ValidationError(
                "Board title must contain at least 3 characters."
            )

        return value