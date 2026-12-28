from .serializer import *
from .models import *
from django.db.models import Q
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser, IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from bookings.permissions import IsMasterOrReadOnly
# Create your views here.

class CategoryViewSet(ModelViewSet):

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAdminUser]



class ServiceViewSet(ModelViewSet):
    serializer_class = ServiceSerializer
    permission_classes = [IsAuthenticated, IsMasterOrReadOnly]


    queryset = Service.objects.select_related('master', 'category').filter(master__role='master')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter ]
    filterset_fields = ['category', 'master', 'price']
    search_fields = ['name', 'description']
    ordering_fields = ['price', 'duration_minutes']


    def perform_create(self, serializer):
        serializer.save(master = self.request.user)
