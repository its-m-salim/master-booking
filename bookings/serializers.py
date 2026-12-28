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
    step = serializers.IntegerField(min_value=10, max_value=300)
    time_from = serializers.TimeField(required=False)
    time_to = serializers.TimeField(required=False)

    def validate(self, attrs):
        time_from = attrs.get('time_from')
        time_to = attrs.get('time_to')

        if time_from and time_to and time_from >= time_to:
            raise serializers.ValidationError('time_from must be earlier than time_to')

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