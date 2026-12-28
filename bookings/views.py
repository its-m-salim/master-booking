from django.shortcuts import render, get_object_or_404
from rest_framework import status, generics
from rest_framework.views import APIView
from .models import*
from .serializers import*
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Q, Sum, Avg
from .permissions import*
from rest_framework.response import Response
from datetime import timedelta, datetime
from django.utils import timezone



def user_bookings(user):
    return Booking.objects.filter(
        Q(slot__master=user) | Q(client=user)
    ).order_by('-created_at')


class SlotsList(generics.ListCreateAPIView):
    serializer_class = SlotSerializer
    permission_classes = [IsMasterOrReadOnly]

    def get_queryset(self):
        busy = Booking.objects.filter(status__in=['active', 'done']).values('slot_id')
        slots = Slot.objects.filter(start_at__gt=timezone.now()).exclude(id__in=busy)

        master = self.request.query_params.get('master')
        date = self.request.query_params.get('date')

        if master and master.isdigit():
            slots = slots.filter(master_id=master)

        if date:
            date = serializers.DateField().to_internal_value(date)
            slots = slots.filter(start_at__date=date)

        return slots.order_by('start_at')

    def perform_create(self, serializer):
        serializer.save(master=self.request.user)





class SlotDelete(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated,IsMaster]

    def get_queryset(self):
        return Slot.objects.filter(master=self.request.user)

    def destroy(self, request, *args, **kwargs):
        slot = self.get_object()

        if Booking.objects.filter(slot=slot).exists():
            return Response({'error': 'this slot has bookings'}, status=status.HTTP_400_BAD_REQUEST)

        slot.delete()
        return Response(status=status.HTTP_200_OK)






class GenerateSlots(APIView):
    permission_classes = [IsAuthenticated, IsMaster]

    def post(self, request):
        serializer = GenerateSlotsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        current = serializer.validated_data['time_from']
        end = serializer.validated_data['time_to']
        step = serializer.validated_data['step']

        while current < end:
            exists = Slot.objects.filter(master = request.user, start_at = current).exists()

            if not exists and current > timezone.now():
                Slot.objects.create(master = request.user, start_at = current)

            current += timedelta(minutes = step)

        return Response({'message': 'slots created'}, status=status.HTTP_201_CREATED)


class BookingsList(generics.ListCreateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated, IsClientOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status']

    def get_queryset(self):
        return user_bookings(self.request.user)

    def perform_create(self, serializer):
        service = serializer.validated_data['service']
        serializer.save(client=self.request.user, price=service.price)




class BookingDetail(generics.RetrieveAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return user_bookings(self.request.user)





class CancelBooking(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        booking = get_object_or_404(user_bookings(request.user), pk=pk)

        if booking.status != 'active':
            return Response({'error': 'you cant cancel unactive booking'}, status=status.HTTP_400_BAD_REQUEST)

        deadline = booking.slot.start_at - timedelta(hours = 1)

        if booking.client == request.user and timezone.now() > deadline:
            return Response({'error': 'you cant cancel booking less than 1 hour before start'}, status=status.HTTP_400_BAD_REQUEST)

        booking.status = 'cancelled'
        booking.save()

        return Response({'message': 'booking cancelled successfully'}, status=status.HTTP_200_OK)





class RescheduleBooking(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, client=request.user)

        if booking.status != 'active':
            return Response({'error': 'you cant reschedule unactive booking'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = RescheduleSerializer(data = request.data)
        serializer.is_valid(raise_exception = True)

        slot = serializer.validated_data['slot']

        if slot.master != booking.slot.master:
            return Response({'error': 'slot must belong to the same master'}, status=status.HTTP_400_BAD_REQUEST)

        booking.slot = slot
        booking.save()
        serializer = BookingSerializer(booking)
        return Response(serializer.data, status=status.HTTP_200_OK)




class DoneBooking(APIView):
    permission_classes = [IsMaster, IsAuthenticated]

    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, slot__master=request.user)

        if booking.status != 'active':
            return Response({'error': 'booking is not active'}, status=status.HTTP_400_BAD_REQUEST)

        if booking.slot.start_at > timezone.now():
            return Response({'error': 'booking has not started yet'}, status=status.HTTP_400_BAD_REQUEST)

        booking.status = 'done'
        booking.save()
        return Response({'message': 'booking done'}, status=status.HTTP_200_OK)




class MasterStats(APIView):
    permission_classes = [IsMaster, IsAuthenticated]

    def get(self, request):
        bookings = Booking.objects.filter(slot__master=request.user)

        active = bookings.filter(status='active')
        done = bookings.filter(status='done')
        cancelled = bookings.filter(status='cancelled')

        return Response({
            'active': active.count(),
            'done': done.count(),
            'cancelled': cancelled.count(),
            'income': done.aggregate(total=Sum('price'))['total'] or 0,
        })