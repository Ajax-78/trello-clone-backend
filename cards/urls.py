from django.urls import path

from .views import ReorderCardView, MoveCardView,CardListCreateView,CardDetailView


urlpatterns = [
    path(
        "boards/<int:board_id>/lists/<int:list_id>/cards/",
        CardListCreateView.as_view(),
        name="card-list-create"
    ),
    path(
        "boards/<int:board_id>/cards/<int:pk>/",
        CardDetailView.as_view(),
        name="card-detail"
    ),
    path(
        "boards/<int:board_id>/cards/<int:pk>/move/",
        MoveCardView.as_view(),
        name="card-move"
    ),
    path(
    "boards/<int:board_id>/cards/<int:pk>/reorder/",
    ReorderCardView.as_view(),
    name="card-reorder"
),
]