from django.urls import path

from . import views

urlpatterns = [
    path('slots/', views.SlotsList.as_view(), name='slots'),
    path('slots/generate/', views.GenerateSlots.as_view(), name='slot_g'),
    path('slots/<int:pk>/', views.SlotDelete.as_view(), name='slot'),
    path('bookings/', views.BookingsList.as_view(), name='bookings'),
    path('bookings/<int:pk>/', views.BookingDetail.as_view(), name='booking'),
    path('bookings/<int:pk>/cancel/', views.CancelBooking.as_view(), name='booking_cancel'),
    path('bookings/<int:pk>/reschedule/', views.RescheduleBooking.as_view(), name='reshedule'),
    path('bookings/<int:pk>/done/', views.DoneBooking.as_view(), name="bookings_done"),
    path('stats/me/', views.MasterStats.as_view(), name='stats')


]
