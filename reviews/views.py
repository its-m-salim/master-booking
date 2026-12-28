from django.contrib.auth import get_user_model
from django.db.models import Avg
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView
from bookings.permissions import IsClientOrReadOnly
from .models import Review
from .serializers import ReviewSerializer
from rest_framework.permissions import IsAuthenticated


User = get_user_model()


class ReviewCreate(generics.CreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated,IsClientOrReadOnly]



class ReviewDetail(generics.UpdateAPIView, generics.DestroyAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated, IsClientOrReadOnly]

    def get_queryset(self):
        return Review.objects.filter(booking__client=self.request.user)





class MasterReviews(APIView):
    permission_classes = []

    def get(self, request, pk):
        master = get_object_or_404(User, pk=pk, role='master')
        reviews = Review.objects.filter(booking__slot__master=master).order_by('-created_at')
        serializer = ReviewSerializer(reviews, many = True)
        return Response({
            'rating': reviews.aggregate(avg=Avg('rating'))['avg'],
            'reviews': serializer.data,
    })