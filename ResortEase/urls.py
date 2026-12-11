"""
URL configuration for ResortEase project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from StayWise.views import *
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path('admin/', admin.site.urls),
    path('token',obtain_auth_token),
    path('register',RegisterView.as_view(),name='register'),
    path('login',LoginView.as_view(),name='login'),

    path('owner-verification', OwnerVerificationCreateView.as_view(),name='ownerverify'),
    path('admin-verifications', OwnerVerificationListView.as_view(),name='adminverify'),
    path('admin-verifications/<int:pk>', OwnerVerificationApprovalView.as_view(),name='approval'),

    path('resorts',ResortListView.as_view(),name='resorts'),
    path('resort-create',ResortCreateView.as_view(),name='resort create'),
    path('resortCus/<int:pk>',CustomerResortDetailView.as_view(),name='customer-resort'),
    path('resorts/<int:pk>',ResortDetailView.as_view(),name='resort-detail'),

    path('rooms',RoomListView.as_view(),name='rooms'),
    path('rooms-create',RoomCreateView.as_view(),name='room create'),
    path('rooms/<int:pk>',RoomDetailView.as_view(),name='room-detail'),

    path('room-images',RoomImageCreateView.as_view(),name='room-image'),

    path('facility-create', FacilityListCreateView.as_view(),name='facility'),

    path('booking-create',BookingCreateView.as_view(),name='booking-create'),
    path('booking-history',BookingListView.as_view(),name='booking-history'),
    path('booking-cancel/<int:pk>',BookingCancelView.as_view(),name='booking-cancel'),
    path('booking-owner',OwnerBookingListView.as_view(),name='owner-booking'),
    path('booking/<int:pk>/confirm',BookingConfirmView.as_view(),name='booking-confirm'),
    path('booking/<int:pk>/reject',BookingRejectView.as_view(),name='booking-reject'),

    path('review',ReviewListCreateView.as_view(),name='review-create'),
    path('admin-reviews',AdminReviewListView.as_view(),name='admin-reviews'),
    path('admin-rply/<int:pk>',AdminReviewReplyView.as_view(),name='admin-rply'),
    


]
