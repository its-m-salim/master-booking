from rest_framework import serializers
from .models import *





class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = '__all__'




class RegisterSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['username', 'phone', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            phone=validated_data['phone'],
        )
        return user





    



class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'role']
        read_only_fields = ['role']





class MasterProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = MasterProfile
        fields = ['id', 'user', 'bio', 'experience_years', 'address']
        read_only_fields = ['user']









class FavoriteSerializer(serializers.ModelSerializer):
    master = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(role='master') )
    
    class Meta:
        model = Favorite
        fields = ['id', 'master', 'created_at']


    def validate_master(self, value):
        user = self.context['request'].user
        if user.favorites.filter(master=value).exists():
            raise serializers.ValidationError( 'This master is already in favourite')
        return value







class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'
        read_only_fields = ['master']
