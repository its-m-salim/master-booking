from django.urls import path
from .views import *

urlpatterns = [
    path('slots/', SlotsList.as_view(), name='slots'),
    path('slots/generate/', GenerateSlots.as_view(), name='slot_g'),
    path('slots/<int:pk>/', SlotDelete.as_view(), name='slot'),
    path('bookings/', BookingsList.as_view(), name='bookings'),
    path('bookings/<int:pk>/', BookingDetail.as_view(), name='booking'),
    path('bookings/<int:pk>/cancel/', CancelBooking.as_view(), name='booking_cancel'),
    path('bookings/<int:pk>/reschedule/', RescheduleBooking.as_view(), name='reshedule'),
    path('bookings/<int:pk>/done/', DoneBooking.as_view(), name='bookings_done'),
    path('stats/me/', MasterStats.as_view(), name='stats'),
]