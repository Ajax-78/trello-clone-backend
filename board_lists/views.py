
from django.db import transaction
from django.db.models import Max, Q
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from boards.models import Board
from .models import BoardList
from .serializers import BoardListSerializer
from .permissions import CanAccessBoardLists


class BoardAccessMixin:
    """
    Provides access to a board only if the logged-in user
    is its owner or a member.
    """

    def get_board(self):
        user = self.request.user

        return get_object_or_404(
            Board.objects.filter(
                Q(owner=user) |
                Q(memberships__user=user)
            ).distinct(),
            id=self.kwargs["board_id"]
        )


class BoardListCreateView(
    BoardAccessMixin,
    generics.ListCreateAPIView
):
    serializer_class = BoardListSerializer

    permission_classes = [
        IsAuthenticated,
        CanAccessBoardLists
    ]

    def get_queryset(self):
        board = self.get_board()

        return BoardList.objects.filter(
            board=board
        ).select_related("board")

    @transaction.atomic
    def perform_create(self, serializer):
        board = self.get_board()

        # Lock the board row to prevent simultaneous
        # list creation from assigning the same position.
        board = Board.objects.select_for_update().get(
            pk=board.pk
        )

        last_position = BoardList.objects.filter(
            board=board
        ).aggregate(
            max_position=Max("position")
        )["max_position"]

        next_position = (
            last_position + 1
            if last_position is not None
            else 0
        )

        serializer.save(
            board=board,
            position=next_position
        )


class BoardListDetailView(
    BoardAccessMixin,
    generics.RetrieveUpdateDestroyAPIView
):
    serializer_class = BoardListSerializer

    permission_classes = [
        IsAuthenticated,
        CanAccessBoardLists
    ]

    def get_queryset(self):
        board = self.get_board()

        return BoardList.objects.filter(
            board=board
        ).select_related("board")


class ReorderBoardListView(
    BoardAccessMixin,
    APIView
):
    permission_classes = [
        IsAuthenticated,
        CanAccessBoardLists
    ]

    @transaction.atomic
    def post(self, request, board_id, pk):
        board = self.get_board()

        target_list = get_object_or_404(
            BoardList.objects.select_for_update(),
            id=pk,
            board=board
        )

        new_position = request.data.get("position")

        try:
            new_position = int(new_position)
        except (TypeError, ValueError):
            return Response(
                {"error": "A valid position is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_position < 0:
            return Response(
                {"error": "Position cannot be negative."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Lock all lists belonging to this board.
        lists = list(
            BoardList.objects.select_for_update()
            .filter(board=board)
            .order_by("position", "id")
        )

        # Remove the target list from its current position.
        lists.remove(target_list)

        # Prevent positions beyond the available list count.
        new_position = min(new_position, len(lists))

        # Insert the target list at the requested position.
        lists.insert(new_position, target_list)

        # Reassign positions sequentially: 0, 1, 2...
        for index, board_list in enumerate(lists):
            board_list.position = index

        BoardList.objects.bulk_update(
            lists,
            ["position"]
        )

        target_list.refresh_from_db()

        return Response(
            BoardListSerializer(target_list).data,
            status=status.HTTP_200_OK
        )
