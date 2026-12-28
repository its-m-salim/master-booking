from django.urls import path
from .views import *
from rest_framework_simplejwt.views import TokenRefreshView


urlpatterns = [
    path('register/', RegisterAPIView.as_view()),
    path('login/', LoginAPIView.as_view()),
    path('refresh/', TokenRefreshView.as_view()),
    path('profile/', Profile.as_view()),
    path('logout/', LogoutAPIView.as_view()),
    path('favorites/', FavoriteListCreateAPIView.as_view()),
    path('favorites/<int:pk>/', FavoriteDeleteAPIView.as_view()),
    path('master/profile/', MasterProfileView.as_view())

]