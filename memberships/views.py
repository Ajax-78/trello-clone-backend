from django.shortcuts import get_object_or_404

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from boards.models import Board
from .models import BoardMembership
from .serializers import BoardMembershipSerializer
from .permissions import IsBoardOwner


class BoardMembershipListCreateView(generics.ListCreateAPIView):

    serializer_class = BoardMembershipSerializer
    permission_classes = [IsAuthenticated]

    def get_board(self):

        return get_object_or_404(
            Board,
            id=self.kwargs["board_id"],
            owner=self.request.user
        )

    def get_queryset(self):

        board = self.get_board()

        return BoardMembership.objects.filter(
            board=board
        ).select_related("user", "board")

    def get_serializer_context(self):

        context = super().get_serializer_context()
        context["board"] = self.get_board()

        return context

    def perform_create(self, serializer):

        serializer.save(board=self.get_board())


class BoardMembershipDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = BoardMembershipSerializer
    permission_classes = [
        IsAuthenticated,
        IsBoardOwner
    ]

    def get_queryset(self):

        return BoardMembership.objects.filter(
            board__id=self.kwargs["board_id"],
            board__owner=self.request.user
        ).select_related("user", "board")
