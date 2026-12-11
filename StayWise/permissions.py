from rest_framework import permissions
from rest_framework.permissions import BasePermission
from StayWise.models import Resort,RoomType


class IsCustomer(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == 'customer'
        )

class IsVerifiedOwner(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == 'owner'
            and request.user.owner_verified
        )

class IsAdminUser(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.is_staff
        )



# class IsResortOwnerOrAdmin(permissions.BasePermission):

#     def has_object_permission(self, request, view, obj):

#         if request.user.is_staff:
#             return True

#         return obj.owner == request.user


class IsResortOwnerOrAdmin(BasePermission):

    def has_object_permission(self, request, view, obj):

        # Admin access
        if request.user.is_staff:
            return True

        # Verified owner access
        if request.user.role == 'owner' and request.user.owner_verified:

            # Resort ownership check
            if isinstance(obj, Resort):
                return obj.owner_id == request.user.id

            # RoomType ownership check
            elif isinstance(obj, RoomType):
                return obj.resort.owner_id == request.user.id

        return False