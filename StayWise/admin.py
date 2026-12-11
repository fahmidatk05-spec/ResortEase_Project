from django.contrib import admin
from StayWise.models import Resort,RoomImage,Facility,RoomType
# Register your models here.

class RoomTypeInline(admin.TabularInline):
    model = RoomType
    extra =1
    fields=['name','capacity','total_rooms','facilities','price_per_night']

class ResortAdmin(admin.ModelAdmin):
    inlines = [RoomTypeInline]

admin.site.register(Resort,ResortAdmin)
admin.site.register(Facility)
admin.site.register(RoomImage)