from django.shortcuts import render
from StayWise.serializers import *
from StayWise.models import *
from django.db.models import Min, Q,Sum,Avg
from rest_framework import generics,status
from rest_framework.response import Response
from rest_framework.generics import CreateAPIView
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from datetime import date
from rest_framework.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from rest_framework.authtoken.models import Token
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated,AllowAny
from StayWise.permissions import *

# Create your views here.
User = get_user_model()

class RegisterView(CreateAPIView):
    serializer_class=RegisterSerializer
    permission_classes=[AllowAny]
    queryset=User.objects.all()



# class LoginView(generics.GenericAPIView):
#     serializer_class = LoginSerializer
#     permission_classes = [AllowAny]
#     def post(self, request):
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         username = serializer.validated_data['username']
#         password = serializer.validated_data['password']
#         user = authenticate(username=username, password=password)
#         if user is None:
#             return Response(
#                 {'error': 'Invalid username or password'},
#                 status=400
#             )
#         return Response({
#             'message': 'Login successful',
#             'user_id': user.id,
#             'username': user.username,
#             'role': user.role
#         })

class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = authenticate(username=username, password=password)

        if user is None:
            return Response(
                {'error': 'Invalid username or password'},
                status=400
            )

        token, created = Token.objects.get_or_create(user=user)

        return Response({
            'message': 'Login successful',
            'user_id': user.id,
            'username': user.username,
            'role': user.role,
            'token': token.key
        })



class OwnerVerificationCreateView(generics.ListCreateAPIView):

    serializer_class = OwnerVerificationSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        return OwnerVerification.objects.filter(
            owner=self.request.user
        )

    def perform_create(self, serializer):

        if self.request.user.role != 'owner':
            raise PermissionDenied(
                "Only resort owners can submit verification."
            )

        if self.request.user.owner_verified:
            raise PermissionDenied(
                "Owner already verified."
            )

        if OwnerVerification.objects.filter(
            owner=self.request.user
        ).exists():
            raise PermissionDenied(
                "Verification already submitted."
            )

        serializer.save(owner=self.request.user)

class OwnerVerificationListView(generics.ListAPIView):

    serializer_class = OwnerVerificationSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    authentication_classes = [TokenAuthentication]
    queryset = OwnerVerification.objects.all()

class OwnerVerificationApprovalView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]
    authentication_classes = [TokenAuthentication]
    def patch(self, request, pk):
        try:
            verification = OwnerVerification.objects.get(pk=pk)
        except OwnerVerification.DoesNotExist:
            return Response({'error': 'Verification not found'},status=404)

        new_status = request.data.get('status')

        if new_status not in ['approved', 'rejected']:
            return Response({'error': 'Invalid status'},status=400)
        with transaction.atomic():
            verification = OwnerVerification.objects.select_for_update().get(pk=pk)
            verification.status = new_status
            verification.save()
            owner = verification.owner
            owner.owner_verified = (new_status == 'approved')
            owner.save(update_fields=['owner_verified'])

        return Response({
            'message': 'Verification updated',
            'status': new_status,
            'owner_verified': owner.owner_verified
        })



class ResortListView(generics.ListAPIView):
    serializer_class = ResortSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):

        queryset = Resort.objects.filter(
            status='approved'
        ).annotate(
            lowest_price=Min('rooms_types__price_per_night'),
            average_rating=Avg('rooms_types__bookings__review__rating')
        )

        params = self.request.query_params

        # Location Filter
        if params.get('location'):
            queryset = queryset.filter(
                location__icontains=params['location']
            )

        # Room Type Filter
        if params.get('room_type'):
            queryset = queryset.filter(
                rooms_types__name=params['room_type']
            )

        # Facility Filter
        if params.get('facility'):
            queryset = queryset.filter(
                Q(facilities__name__icontains=params['facility']) |
                Q(rooms_types__facilities__name__icontains=params['facility'])
            )

        # Minimum Price
        if params.get('min_price'):
            queryset = queryset.filter(
                rooms_types__price_per_night__gte=params['min_price']
            )

        # Maximum Price
        if params.get('max_price'):
            queryset = queryset.filter(
                rooms_types__price_per_night__lte=params['max_price']
            )

        # Price Ordering
        ordering = params.get('ordering')

        if ordering == 'price':
            queryset = queryset.order_by('lowest_price')

        elif ordering == '-price':
            queryset = queryset.order_by('-lowest_price')

        return queryset.distinct()



class ResortCreateView(generics.CreateAPIView):
    serializer_class = ResortSerializer
    permission_classes = [IsAuthenticated, IsVerifiedOwner]
    authentication_classes = [TokenAuthentication]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ResortDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ResortSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated, IsResortOwnerOrAdmin]

    def get_queryset(self):
        queryset = Resort.objects.all().annotate(
            average_rating=Avg(
                'rooms_types__bookings__review__rating'))
        if self.request.user.is_staff:
            return queryset
        if self.request.user.role == 'owner' and self.request.user.owner_verified:
            return queryset.filter(owner=self.request.user)
        return Resort.objects.none()

class CustomerResortDetailView(generics.RetrieveAPIView):
    serializer_class = ResortSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Resort.objects.filter(
            status='approved'
        ).annotate(
            average_rating=Avg('rooms_types__bookings__review__rating')
        )


class RoomListView(generics.ListAPIView):
    serializer_class = RoomTypeSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return RoomType.objects.filter(resort__status='approved')
    # def get_queryset(self):
    #     return RoomType.objects.all()


class RoomCreateView(generics.CreateAPIView):
    serializer_class = RoomTypeSerializer
    permission_classes = [IsAuthenticated, IsVerifiedOwner]
    authentication_classes = [TokenAuthentication]

    def perform_create(self, serializer):
        resort = serializer.validated_data['resort']
        if resort.owner != self.request.user:
            raise PermissionDenied("You cannot add rooms to this resort.")
        serializer.save()


class RoomDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = RoomTypeSerializer
    permission_classes = [IsAuthenticated,IsResortOwnerOrAdmin]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        if self.request.user.is_staff:
            return RoomType.objects.all()
        return RoomType.objects.filter(resort__owner=self.request.user,resort__owner__owner_verified=True)


class RoomImageCreateView(generics.CreateAPIView):
    serializer_class = RoomImageSerializer
    permission_classes = [IsAuthenticated, IsVerifiedOwner]
    authentication_classes = [TokenAuthentication]

    def perform_create(self, serializer):
        room = serializer.validated_data['room']
        if room.resort.owner != self.request.user:
            raise PermissionDenied("You cannot upload images for this room.")
        serializer.save()


class FacilityListCreateView(generics.ListCreateAPIView):
    queryset = Facility.objects.all()
    serializer_class = FacilitySerializer
    authentication_classes=[TokenAuthentication]
    permission_classes = [IsAdminUser]


class BookingCreateView(generics.CreateAPIView):

    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def perform_create(self, serializer):

        room = serializer.validated_data['room']
        check_in = serializer.validated_data['check_in']
        check_out = serializer.validated_data['check_out']
        total_rooms = serializer.validated_data['total_rooms']
        guests = serializer.validated_data['guests']

        # Date validation
        if check_in < date.today():
            raise ValidationError("Check-in date cannot be in the past.")

        if check_out <= check_in:
            raise ValidationError("Invalid check-out date.")

        # Room count validation
        if total_rooms < 1:
            raise ValidationError("At least one room is required.")

        if room.total_rooms is None:
            raise ValidationError("Room count is not available.")

        # Guest validation
        if guests > room.capacity * total_rooms:
            raise ValidationError("Guest count exceeds room capacity.")

        # Existing bookings
        bookings = Booking.objects.filter(
            room=room,
            status__in=['pending', 'confirmed'],
            check_in__lt=check_out,
            check_out__gt=check_in
        )

        booked_rooms = bookings.aggregate(
            total=Sum('total_rooms')
        )['total'] or 0

        available_rooms = room.total_rooms - booked_rooms

        if total_rooms > available_rooms:
            raise ValidationError(
                f"Only {available_rooms} rooms are available."
            )

        # Price calculation
        days = (check_out - check_in).days

        total_price = (
            room.price_per_night * days * total_rooms
        )

        serializer.save(
            customer=self.request.user,
            total_price=total_price
        )

class BookingListView(generics.ListAPIView):

    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        return Booking.objects.filter(
            customer=self.request.user
        ).select_related(
            'room', 'room__resort'
        ).order_by('-created_at')


class BookingCancelView(generics.UpdateAPIView):

    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        return Booking.objects.filter(
            customer=self.request.user
        )

    def perform_update(self, serializer):
        booking = self.get_object()

        if booking.status != 'pending':
            raise ValidationError(
                "Only pending bookings can be cancelled."
            )

        serializer.save(status='cancelled')


class OwnerBookingListView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        return Booking.objects.filter(
            room__resort__owner=self.request.user
        ).select_related(
            'customer', 'room', 'room__resort'
        ).order_by('-created_at')

class BookingConfirmView(APIView):

    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def post(self, request, pk):

        booking = Booking.objects.filter(
            pk=pk,
            room__resort__owner=request.user
        ).first()

        if booking is None:
            return Response(
                {"message": "Booking not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if booking.status != 'pending':
            return Response(
                {"message": "Only pending bookings can be confirmed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking.status = 'confirmed'
        booking.save()

        return Response({
            "message": "Booking confirmed successfully.",
            "booking_id": booking.id,
            "status": booking.status
        })


class BookingRejectView(APIView):

    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def post(self, request, pk):

        booking = Booking.objects.filter(
            pk=pk,
            room__resort__owner=request.user
        ).first()

        if booking is None:
            return Response(
                {"message": "Booking not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if booking.status != 'pending':
            return Response(
                {"message": "Only pending bookings can be rejected."},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking.status = 'rejected'
        booking.save()

        return Response({
            "message": "Booking rejected successfully.",
            "booking_id": booking.id,
            "status": booking.status
        })



class ReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        return Review.objects.filter(
            booking__customer=self.request.user
        ).order_by('-created_at')

    def perform_create(self, serializer):
        booking_id = self.request.data.get('booking')

        booking = Booking.objects.filter(
            id=booking_id,
            customer=self.request.user
        ).first()

        if booking is None:
            raise ValidationError("Booking not found.")

        if booking.status != 'confirmed':
            raise ValidationError("Only confirmed bookings can be reviewed.")

        if booking.check_out > timezone.localdate():
            raise ValidationError("You can review after your stay.")

        serializer.save(booking=booking)


class AdminReviewListView(generics.ListAPIView):    
    serializer_class = ReviewSerializer
    permission_classes = [IsAdminUser]
    authentication_classes = [TokenAuthentication]
    queryset = Review.objects.all().order_by('-created_at')

class AdminReviewReplyView(generics.UpdateAPIView):    
    serializer_class = AdminReviewReplySerializer
    permission_classes = [IsAdminUser]
    authentication_classes = [TokenAuthentication]
    queryset = Review.objects.all()