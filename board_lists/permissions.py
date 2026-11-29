from rest_framework.permissions import BasePermission, SAFE_METHODS

from memberships.models import BoardMembership


class CanAccessBoardLists(BasePermission):
    def has_permission(self, request, view):
        board = view.get_board()
        user = request.user

        # Board owner has full access.
        if board.owner_id == user.id:
            return True

        membership = BoardMembership.objects.filter(
            board=board,
            user=user
        ).first()

        # User must be a board member to access it.
        if not membership:
            return False

        # Everyone with board access can read.
        if request.method in SAFE_METHODS:
            return True

        # Only members can modify lists.
        return membership.role == BoardMembership.Role.MEMBER