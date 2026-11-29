from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import BoardMembership

User = get_user_model()


class BoardMembershipSerializer(serializers.ModelSerializer):

    email = serializers.EmailField(write_only=True)

    username = serializers.CharField(
        source="user.username",
        read_only=True
    )

    user_email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = BoardMembership

        fields = [
            "id",
            "user",
            "username",
            "user_email",
            "email",
            "board",
            "role",
            "joined_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "board",
            "joined_at",
        ]

    def validate_email(self, value):

        try:
            user = User.objects.get(email__iexact=value)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                "No registered user exists with this email."
            )

        board = self.context.get("board")

        if board.owner_id == user.id:
            raise serializers.ValidationError(
                "The board owner already has access."
            )

        if BoardMembership.objects.filter(
            board=board,
            user=user
        ).exists():
            raise serializers.ValidationError(
                "This user is already a member of the board."
            )

        return user

    def create(self, validated_data):

        user = validated_data.pop("email")

        return BoardMembership.objects.create(
            user=user,
            **validated_data
        )