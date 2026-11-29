from django.conf import settings
from django.db import models


class BoardMembership(models.Model):

    class Role(models.TextChoices):
        MEMBER = "MEMBER", "Member"
        VIEWER = "VIEWER", "Viewer"

    board = models.ForeignKey(
        "boards.Board",
        on_delete=models.CASCADE,
        related_name="memberships"
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="board_memberships"
    )

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.MEMBER
    )

    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["board", "user"],
                name="unique_board_member"
            )
        ]

        indexes = [
            models.Index(
                fields=["user", "role"],
                name="membership_user_role_idx"
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.board.title} ({self.role})"
