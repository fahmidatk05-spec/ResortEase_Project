from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.

class CustomUser(AbstractUser):
    phone=models.CharField(max_length=15,blank=True,null=True)
    ROLE_CHOICES =(
        ('customer','Customer'),
        ('owner','Resort Owner')
    )
    role=models.CharField(max_length=20,choices=ROLE_CHOICES,default='customer')
    owner_verified=models.BooleanField(default=False)


class OwnerVerification(models.Model):
    STATUS_CHOICES=(
        ('pending','Pending'),
        ('approved','Approved'),
        ('rejected','Rejected')
    )
    owner=models.OneToOneField(CustomUser,on_delete=models.CASCADE,related_name='verification')
    resort_name=models.CharField(max_length=200)
    contact_number=models.CharField(max_length=15)
    ownership_proof=models.FileField(upload_to='owner_proofs/')
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default='pending')
    submitted_at=models.DateTimeField(auto_now_add=True)



class Facility(models.Model):
    FACILITY_TYPES=[
        ('resort','Resort Facility'),
        ('room','Room Facility'),
    ]
    name = models.CharField(max_length=100, unique=True)
    facility_type=models.CharField(max_length=20,choices=FACILITY_TYPES,default='resort')
    def __str__(self):
        return self.name
    

class Resort(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    owner = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='resorts')
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    description = models.TextField()
    facilities = models.ManyToManyField(Facility,blank=True,limit_choices_to={'facility_type':'resort'})
    image = models.ImageField(upload_to='resorts/',null=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='pending')
    created_at = models.DateTimeField(auto_now_add=True)


class RoomType(models.Model):
    ROOM_TYPES =[
        ('standard','Standard Room'),
        ('deluxe','Deluxe Room'),
        ('premium','Premium Room'),
        ('suite','Suite Room'),
        ('villa','Villa'),
        ('other','Other')
    ]

    resort = models.ForeignKey(Resort,on_delete=models.CASCADE,related_name='rooms_types')
    name = models.CharField(max_length=100,choices=ROOM_TYPES,default='standard')
    capacity = models.PositiveIntegerField()
    total_rooms = models.PositiveIntegerField(blank=True,default=1)
    facilities = models.ManyToManyField(Facility,blank=True,limit_choices_to={'facility_type':'room'})
    price_per_night = models.DecimalField(max_digits=10,decimal_places=2)
    
    def __str__(self):
        return self.name

class RoomImage(models.Model):
    room = models.ForeignKey(RoomType,on_delete=models.CASCADE,related_name='images')
    image = models.ImageField(upload_to='room_images/')


class Booking(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('rejected', 'Rejected'),
    )
    customer = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='bookings')
    room = models.ForeignKey(RoomType,on_delete=models.CASCADE,related_name='bookings')
    check_in = models.DateField()
    check_out = models.DateField()
    guests = models.PositiveIntegerField()
    total_rooms = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10,decimal_places=2)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='pending')
    created_at = models.DateTimeField(auto_now_add=True)


class Review(models.Model):
    booking = models.OneToOneField(Booking,on_delete=models.CASCADE,related_name='review')
    rating = models.FloatField()
    comment = models.TextField()
    admin_reply = models.TextField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.booking.customer.username} - {self.rating}"