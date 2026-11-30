
from rest_framework.permissions import BasePermission, SAFE_METHODS

from memberships.models import BoardMembership


class CanAccessBoardCards(BasePermission):

    def has_permission(self, request, view):
        # Detail views don't define get_board().
        # Their access is checked through the object permission.
        if not hasattr(view, "get_board"):
            return True

        # Move and reorder views define get_board().
        board = view.get_board()
        user = request.user

        if board.owner_id == user.id:
            return True

        membership = BoardMembership.objects.filter(
            board=board,
            user=user
        ).first()

        if not membership:
            return False

        if request.method in SAFE_METHODS:
            return True

        return membership.role == BoardMembership.Role.MEMBER

    def has_object_permission(self, request, view, obj):
        # Card -> BoardList -> Board
        board = obj.board_list.board
        user = request.user

        if board.owner_id == user.id:
            return True

        membership = BoardMembership.objects.filter(
            board=board,
            user=user
        ).first()

        if not membership:
            return False

        if request.method in SAFE_METHODS:
            return True

        return membership.role == BoardMembership.Role.MEMBER
