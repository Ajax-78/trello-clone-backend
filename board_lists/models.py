from django.db import models


class BoardList(models.Model):

    board = models.ForeignKey(
        "boards.Board",
        on_delete=models.CASCADE,
        related_name="lists"
    )

    title = models.CharField(max_length=100)

    position = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["position", "id"]

        indexes = [
            models.Index(
                fields=["board", "position"],
                name="list_board_position_idx"
            )
        ]

    def __str__(self):
        return f"{self.board.title} - {self.title}"
