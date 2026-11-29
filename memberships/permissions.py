from rest_framework.permissions import BasePermission


class IsBoardOwner(BasePermission):

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj.board.owner_id == request.user.id