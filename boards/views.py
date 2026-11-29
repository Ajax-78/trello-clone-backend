from django.db.models import Q

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Board
from .serializers import BoardSerializer
from .permissions import IsBoardOwnerOrReadOnly


class BoardListCreateView(generics.ListCreateAPIView):

    serializer_class = BoardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        user = self.request.user

        return Board.objects.filter(
            Q(owner=user) |
            Q(memberships__user=user)
        ).distinct()

    def perform_create(self, serializer):

        serializer.save(owner=self.request.user)


class BoardDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = BoardSerializer

    permission_classes = [
        IsAuthenticated,
        IsBoardOwnerOrReadOnly
    ]

    def get_queryset(self):

        user = self.request.user

        return Board.objects.filter(
            Q(owner=user) |
            Q(memberships__user=user)
        ).distinct()