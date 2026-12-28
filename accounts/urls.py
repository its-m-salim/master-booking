from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import *



router = DefaultRouter()
router.register('categories', CategoryViewSet, basename='category')
router.register('services', ServiceViewSet, basename='service')



urlpatterns = [
    path('register/', RegisterAPIView.as_view(), name='register'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('refresh/', TokenRefreshView.as_view(), name='refresh'),
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    path('profile/', Profile.as_view(), name='profile'),
    path('master/profile/', MasterProfileView.as_view(), name='master-profile'),
    path('favorites/', FavoriteListCreateAPIView.as_view(), name='favorites'),
    path('favorites/<int:pk>/', FavoriteDeleteAPIView.as_view(), name='favorite-delete'),
    path('', include(router.urls)),
]
