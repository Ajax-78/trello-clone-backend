
from django.db import transaction
from django.db.models import Max, Q
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

from boards.models import Board
from board_lists.models import BoardList
from .models import Card
from .serializers import CardSerializer
from .permissions import CanAccessBoardCards


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def get_user_board_role(board, user):
    if board.owner_id == user.id:
        return "OWNER"

    membership = board.memberships.filter(user=user).first()

    if membership:
        return membership.role

    return None


def check_write_access(board, user):
    role = get_user_board_role(board, user)

    if role not in ("OWNER", "MEMBER"):
        raise PermissionDenied(
            "You do not have permission to modify cards in this board."
        )


# --------------------------------------------------
# 1. List and Create Cards
# --------------------------------------------------

class CardListCreateView(generics.ListCreateAPIView):
    serializer_class = CardSerializer
    permission_classes = [IsAuthenticated]

    def get_board_list(self):
        return get_object_or_404(
            BoardList.objects.select_related("board"),
            id=self.kwargs["list_id"]
        )

    def get_queryset(self):
        board_list = self.get_board_list()

        role = get_user_board_role(
            board_list.board,
            self.request.user
        )

        if not role:
            return Card.objects.none()

        return Card.objects.filter(
            board_list=board_list
        ).select_related(
            "board_list",
            "board_list__board"
        )

    def perform_create(self, serializer):
        board_list = self.get_board_list()

        check_write_access(
            board_list.board,
            self.request.user
        )

        last_position = Card.objects.filter(
            board_list=board_list
        ).aggregate(
            max_position=Max("position")
        )["max_position"]

        next_position = (
            last_position + 1
            if last_position is not None
            else 0
        )

        serializer.save(
            board_list=board_list,
            position=next_position
        )


# --------------------------------------------------
# 2. Retrieve, Update and Delete Cards
# --------------------------------------------------

class CardDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CardSerializer
    permission_classes = [
        IsAuthenticated,
        CanAccessBoardCards
    ]

    def get_queryset(self):
        user = self.request.user

        return Card.objects.filter(
            Q(board_list__board__owner=user) |
            Q(board_list__board__memberships__user=user)
        ).select_related(
            "board_list",
            "board_list__board"
        ).distinct()

    def perform_update(self, serializer):
        card = self.get_object()

        check_write_access(
            card.board_list.board,
            self.request.user
        )

        serializer.save()

    def perform_destroy(self, instance):
        check_write_access(
            instance.board_list.board,
            self.request.user
        )

        instance.delete()


# --------------------------------------------------
# 3. Move Card to Another List
# --------------------------------------------------

class MoveCardView(APIView):
    permission_classes = [
        IsAuthenticated,
        CanAccessBoardCards
    ]

    def get_board(self):
        user = self.request.user

        return get_object_or_404(
            Board.objects.filter(
                Q(owner=user) |
                Q(memberships__user=user)
            ).distinct(),
            id=self.kwargs["board_id"]
        )

    @transaction.atomic
    def post(self, request, board_id, pk):

        board = self.get_board()

        card = get_object_or_404(
            Card.objects.select_for_update(),
            id=pk,
            board_list__board=board
        )

        self.check_object_permissions(request, card)

        check_write_access(board, request.user)

        target_list_id = request.data.get("target_list_id")

        if not target_list_id:
            return Response(
                {"error": "target_list_id is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        target_list = get_object_or_404(
            BoardList,
            id=target_list_id,
            board=board
        )

        last_position = Card.objects.filter(
            board_list=target_list
        ).exclude(
            id=card.id
        ).aggregate(
            max_position=Max("position")
        )["max_position"]

        next_position = (
            last_position + 1
            if last_position is not None
            else 0
        )

        card.board_list = target_list
        card.position = next_position

        card.save(update_fields=[
            "board_list",
            "position",
            "updated_at"
        ])

        return Response(
            CardSerializer(card).data,
            status=status.HTTP_200_OK
        )


# --------------------------------------------------
# 4. Reorder Cards (Drag and Drop)
# --------------------------------------------------

class ReorderCardView(APIView):
    permission_classes = [
        IsAuthenticated,
        CanAccessBoardCards
    ]

    def get_board(self):
        user = self.request.user

        return get_object_or_404(
            Board.objects.filter(
                Q(owner=user) |
                Q(memberships__user=user)
            ).distinct(),
            id=self.kwargs["board_id"]
        )

    @transaction.atomic
    def post(self, request, board_id, pk):

        board = self.get_board()

        card = get_object_or_404(
            Card.objects.select_for_update(),
            id=pk,
            board_list__board=board
        )

        self.check_object_permissions(request, card)

        check_write_access(board, request.user)

        target_list_id = request.data.get("target_list_id")
        new_position = request.data.get("position")

        if target_list_id is None or new_position is None:
            return Response(
                {
                    "error": "target_list_id and position are required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            new_position = int(new_position)
        except (TypeError, ValueError):
            return Response(
                {"error": "position must be an integer."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_position < 0:
            return Response(
                {"error": "position cannot be negative."},
                status=status.HTTP_400_BAD_REQUEST
            )

        target_list = get_object_or_404(
            BoardList.objects.select_for_update(),
            id=target_list_id,
            board=board
        )

        source_list = card.board_list

        # Load cards from both affected lists.
        affected_cards = list(
            Card.objects.select_for_update().filter(
                board_list_id__in=[
                    source_list.id,
                    target_list.id
                ]
            ).order_by("position", "id")
        )

        # Remove the moving card from the source list.
        source_cards = [
            item for item in affected_cards
            if item.board_list_id == source_list.id
            and item.id != card.id
        ]

        # Prepare destination list.
        if source_list.id == target_list.id:
            destination_cards = source_cards
        else:
            destination_cards = [
                item for item in affected_cards
                if item.board_list_id == target_list.id
            ]

        # Insert card at requested position.
        position = min(
            new_position,
            len(destination_cards)
        )

        destination_cards.insert(position, card)

        # Recalculate source positions.
        for index, item in enumerate(source_cards):
            item.position = index

        # Recalculate destination positions.
        for index, item in enumerate(destination_cards):
            item.board_list = target_list
            item.position = index

        # Save updated positions.
        if source_list.id == target_list.id:

            Card.objects.bulk_update(
                destination_cards,
                ["position"]
            )

        else:

            Card.objects.bulk_update(
                source_cards + destination_cards,
                ["board_list", "position"]
            )

        card.refresh_from_db()

        return Response(
            CardSerializer(card).data,
            status=status.HTTP_200_OK
        )
