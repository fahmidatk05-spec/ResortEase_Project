from rest_framework import serializers
from django.contrib.auth import get_user_model
from StayWise.models import *

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model=User
        fields=['id','username','email','password','phone','role']
        read_only_fields=['id']
    def create(self,validated_data):
        password=validated_data.pop('password')
        user=User(**validated_data)
        user.set_password(password)
        user.owner_verified=False
        user.save()
        return user



class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)



class OwnerVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model=OwnerVerification
        fields="__all__"
        read_only_fields=['id','owner','status','submitted_at']

        def perform_create(self,serializer):
            serializer.save(owner=self.request.user)


class FacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Facility
        fields = '__all__'
        read_only_fields=["id"]


class RoomImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = RoomImage
        fields = '__all__'


class RoomTypeSerializer(serializers.ModelSerializer):
    images = RoomImageSerializer(many=True, read_only=True)
    facilities = FacilitySerializer(many=True, read_only=True)

    class Meta:
        model = RoomType
        fields = '__all__'


class ResortSerializer(serializers.ModelSerializer):
    rooms_types = RoomTypeSerializer(many=True, read_only=True)
    facilities = FacilitySerializer(many=True, read_only=True)
    average_rating = serializers.FloatField(read_only=True)
    
    class Meta:
        model = Resort
        fields = ['id','name','location','description','image','facilities',
                  'rooms_types','status','created_at','owner','average_rating']
        read_only_fields = ['id','owner', 'status', 'created_at']


class BookingSerializer(serializers.ModelSerializer):
    resort_name = serializers.CharField(source='room.resort.name',read_only=True)
    resort_location = serializers.CharField(source='room.resort.location',read_only=True)
    room_type = serializers.CharField(source='room.get_name_display',read_only=True)

    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ['id','customer', 'total_price', 'status','created_at']


class ReviewSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='booking.customer.username',read_only=True)
    resort_name = serializers.CharField(source='booking.room.resort.name',read_only=True)
    class Meta:
        model = Review
        fields = '__all__'
        read_only_fields = ['id','admin_reply','created_at']


class AdminReviewReplySerializer(serializers.ModelSerializer):

    class Meta:
        model = Review
        fields = ['admin_reply']