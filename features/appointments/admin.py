from django.contrib import admin
from .models import Appointment, ChangeRequest

# Register your models here.
admin.site.register(Appointment)
admin.site.register(ChangeRequest)