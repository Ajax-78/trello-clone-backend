from rest_framework import serializers
from .models import BoardList


class BoardListSerializer(serializers.ModelSerializer):
    class Meta:
        model = BoardList
        fields = [
            "id",
            "board",
            "title",
            "position",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "board",
            "position",
            "created_at",
            "updated_at",
        ]

    def validate_title(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "List title cannot be empty."
            )

        return value