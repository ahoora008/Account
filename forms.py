from django import forms
from accounts.models import User


class UserRegistrationForm(forms.Form):
    email = forms.EmailField(
        label='ایمیل (Email)',
        error_messages={
            'required': 'وارد کردن ایمیل الزامی است.',
            'invalid': 'لطفاً یک ایمیل معتبر وارد کنید.'
        }
    )

    full_name = forms.CharField(
        max_length=100,
        label='نام و نام خانوادگی (Full Name)',
        error_messages={
            'required': 'وارد کردن نام و نام خانوادگی الزامی است.',
            'max_length': 'نام نمی‌تواند بیشتر از ۱۰۰ کاراکتر باشد.'
        }
    )

    phone_number = forms.CharField(
        max_length=11,
        label='شماره تلفن (Phone Number)',
        error_messages={
            'required': 'وارد کردن شماره تلفن الزامی است.',
            'max_length': 'شماره تلفن باید ۱۱ رقم باشد.'
        }
    )

    password = forms.CharField(
        widget=forms.PasswordInput,
        label='رمز عبور (Password)',
        error_messages={
            'required': 'وارد کردن رمز عبور الزامی است.'
        }
    )

    # ✅ اعتبارسنجی ایمیل (Email Validation)
    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                'این ایمیل قبلاً ثبت‌نام شده است.'
            )
        return email

    # ✅ اعتبارسنجی شماره تلفن (Phone Number Validation)
    def clean_phone_number(self):
        phone_number = self.cleaned_data['phone_number']

        if not phone_number.isdigit():
            raise forms.ValidationError(
                'شماره تلفن فقط باید شامل اعداد باشد.'
            )

        if len(phone_number) != 11:
            raise forms.ValidationError(
                'شماره تلفن باید دقیقاً ۱۱ رقم باشد.'
            )

        if User.objects.filter(phone_number=phone_number).exists():
            raise forms.ValidationError(
                'این شماره تلفن قبلاً ثبت‌نام شده است.'
            )

        return phone_number


class VeryfiCodeForm(forms.Form):
    code = forms.IntegerField(
        label='کد تأیید (Verification Code)',
        error_messages={
            'required': 'وارد کردن کد تأیید الزامی است.',
            'invalid': 'کد تأیید نامعتبر است.'
        }
    )


class UserLoginForm(forms.Form):
    phone_number = forms.CharField(
        max_length=11,
        label='شماره تلفن (Phone Number)',
        error_messages={
            'required': 'شماره تلفن را وارد کنید.'
        }
    )

    password = forms.CharField(
        widget=forms.PasswordInput,
        label='رمز عبور (Password)',
        error_messages={
            'required': 'رمز عبور را وارد کنید.'
        }
    )


