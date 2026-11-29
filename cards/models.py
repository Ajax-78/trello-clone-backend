from django.db import models


class Card(models.Model):

    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"

    board_list = models.ForeignKey(
        "board_lists.BoardList",
        on_delete=models.CASCADE,
        related_name="cards"
    )

    title = models.CharField(max_length=200)

    description = models.TextField(
        blank=True,
        default=""
    )

    position = models.PositiveIntegerField(default=0)

    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )

    due_date = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["position", "id"]

        indexes = [
            models.Index(
                fields=["board_list", "position"],
                name="card_list_position_idx"
            )
        ]

    def __str__(self):
        return self.title
