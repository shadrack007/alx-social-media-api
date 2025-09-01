from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Only owner can edit/delete"""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        # only owner can edit/delete
        return obj.author == request.user
