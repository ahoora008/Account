from django.contrib.auth.base_user import AbstractBaseUser
from django.db import models

from accounts.managers import UserManager


class User(AbstractBaseUser):
    email = models.EmailField(verbose_name='ایمیل', max_length=100, unique=True)
    phone_number = models.CharField(verbose_name='موبایل', max_length=11, unique=True)
    full_name = models.CharField(verbose_name='نام', max_length=100)
    is_active = models.BooleanField(verbose_name='فعال', default=True)
    is_admin = models.BooleanField(verbose_name='مدیر', default=False)

    objects = UserManager()

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['email', 'full_name']

    def __str__(self):
        return self.email

    @property
    def is_staff(self):
        return self.is_admin

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True


class OtpCode(models.Model):
    phone_number = models.CharField(max_length=11, unique=True)
    code = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.code} - {self.phone_number}'

# Create your models here.
