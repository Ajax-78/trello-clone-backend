from django.urls import path

from .views import BoardListCreateView, BoardListDetailView , ReorderBoardListView

urlpatterns = [
    path(
        "boards/<int:board_id>/lists/",
        BoardListCreateView.as_view(),
        name="board-list-create"
    ),
    path(
        "boards/<int:board_id>/lists/<int:pk>/",
        BoardListDetailView.as_view(),
        name="board-list-detail"
    ),
    path(
    "boards/<int:board_id>/lists/<int:pk>/reorder/",
    ReorderBoardListView.as_view(),
    name="board-list-reorder"
),
]