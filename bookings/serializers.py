from rest_framework import serializers
from .models import*
from django.utils import timezone



def check_slot_is_free(slot):
    if slot.start_at <= timezone.now():
        raise serializers.ValidationError({'slot': 'this slot is in the past'})

    if Booking.objects.filter(slot=slot, status__in=['active', 'done']).exists():
        raise serializers.ValidationError({'slot': 'this slot is already booked'})


class SlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = Slot
        fields = ['id', 'master', 'start_at']
        read_only_fields = ['master']

    def validate_start_at(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError('you cant create a slot in the past')

        if Slot.objects.filter(master=self.context['request'].user, start_at=value).exists():
            raise serializers.ValidationError('you already have a slot at this time')

        return value


class GenerateSlotsSerializer(serializers.Serializer):
    time_from = serializers.DateTimeField()
    time_to = serializers.DateTimeField()
    step = serializers.IntegerField(min_value=10, max_value=300)

    def validate(self, attrs):
        if attrs['time_from'] >= attrs['time_to']:
            raise serializers.ValidationError('time_from must be earlier than time_to')

        
        if attrs['time_from'].date() != attrs['time_to'].date():
            raise serializers.ValidationError('time_from and time_to must be on the same day')
       
        return attrs


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['id', 'client', 'slot', 'service', 'price', 'status', 'comment', 'created_at']
        read_only_fields = ['client', 'price', 'status', 'created_at']

    def validate(self, attrs):
        slot = attrs['slot']
        service = attrs['service']

        check_slot_is_free(slot)

        if service.master != slot.master:
            raise serializers.ValidationError({'service': 'this service belongs to another master'})

        return attrs


class RescheduleSerializer(serializers.Serializer):
    slot = serializers.PrimaryKeyRelatedField(queryset=Slot.objects.all())

    def validate_slot(self, slot):
        check_slot_is_free(slot)
        return slot