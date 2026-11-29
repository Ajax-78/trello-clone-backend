from django.urls import path

from .views import (
    BoardMembershipListCreateView,
    BoardMembershipDetailView
)


urlpatterns = [
    path(
        "boards/<int:board_id>/members/",
        BoardMembershipListCreateView.as_view(),
        name="board-members"
    ),

    path(
        "boards/<int:board_id>/members/<int:pk>/",
        BoardMembershipDetailView.as_view(),
        name="board-member-detail"
    ),
]