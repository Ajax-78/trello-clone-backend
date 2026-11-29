from django.conf import settings
from django.db import models


class Board(models.Model):

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_boards"
    )

    title = models.CharField(max_length=150)

    description = models.TextField(
        blank=True,
        default=""
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

        indexes = [
            models.Index(
                fields=["owner", "-updated_at"],
                name="board_owner_updated_idx"
            )
        ]

    def __str__(self):
        return self.title
