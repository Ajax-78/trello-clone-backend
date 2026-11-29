from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsBoardOwnerOrReadOnly(BasePermission):

    def has_object_permission(self, request, view, obj):

        # Anyone with access to the board can read it.
        if request.method in SAFE_METHODS:
            return True

        # Only the board owner can modify or delete it.
        return obj.owner == request.user