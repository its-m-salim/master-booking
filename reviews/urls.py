from django.urls import path
from .views import *

urlpatterns = [
    path('reviews/', ReviewCreate.as_view()),
    path('reviews/<int:pk>/', ReviewDetail.as_view()),
    path('masters/<int:pk>/reviews/', MasterReviews.as_view()),
]