from rest_framework.permissions import BasePermission, SAFE_METHODS




class IsMaster(BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'master'

    


class IsMasterOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        
        return request.user.role == 'master'


class IsClientOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        
        return request.user.role == 'client'



class IsClient(BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'client'
