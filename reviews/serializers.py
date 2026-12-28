from rest_framework import serializers

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'booking', 'rating', 'text', 'created_at']
        read_only_fields = ['created_at']

        

    def validate_booking(self, booking):
        if self.instance and booking != self.instance.booking:
            raise serializers.ValidationError('you cant change booking')

        if booking.client != self.context['request'].user:
            raise serializers.ValidationError('this is not your booking')

        if booking.status != 'done':
            raise serializers.ValidationError('booking is not done yet')

        return booking