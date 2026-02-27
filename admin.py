from django.contrib import admin
from .models import User, OtpCode

admin.site.register(User)
admin.site.register(OtpCode)

# Register your models here.
