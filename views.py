from random import randint

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views import View

from utils import SendOtpCode
from .models import User, OtpCode
from django.contrib.auth import login, authenticate, logout
from .forms import UserRegistrationForm, UserLoginForm, VeryfiCodeForm


class UserRegisterView(View):
    form_class = UserRegistrationForm
    template_name = 'accounts/register.html'

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            cd = form.cleaned_data

            # بررسی تطابق رمز عبور و تکرار آن
            password = cd['password']
            confirm_password = request.POST.get('confirm_password')

            if password != confirm_password:
                messages.error(request, '❌ رمز عبور و تکرار آن مطابقت ندارند', 'error')
                return render(request, self.template_name, {'form': form})

            # بررسی وجود کاربر با این شماره تلفن
            if User.objects.filter(phone_number=cd['phone_number']).exists():
                messages.error(request, '❌ این شماره تلفن قبلاً ثبت نام کرده است', 'error')
                return render(request, self.template_name, {'form': form})

            # بررسی وجود کاربر با این ایمیل
            if cd['email'] and User.objects.filter(email=cd['email']).exists():
                messages.error(request, '❌ این ایمیل قبلاً ثبت نام کرده است', 'error')
                return render(request, self.template_name, {'form': form})

            # حذف کدهای قبلی برای این شماره
            phone = cd['phone_number']
            OtpCode.objects.filter(phone_number=phone).delete()

            # ایجاد کد جدید
            random_code = randint(1000, 9999)

            # ارسال کد با پیامک (اختیاری)
            try:
                SendOtpCode(phone, random_code)
            except:
                # اگر سرویس پیامک مشکل داشت، کد را در کنسول نمایش می‌دهیم
                print(f"⚠️ کد تأیید برای {phone}: {random_code}")
                messages.warning(request, f'⚠️ کد تأیید: {random_code} (در محیط توسعه)', 'warning')

            # ذخیره کد در دیتابیس
            OtpCode.objects.create(phone_number=phone, code=random_code)

            # ذخیره اطلاعات در session برای مرحله بعد
            request.session['user_registration'] = {
                'phone_number': phone,
                'email': cd['email'],
                'full_name': cd['full_name'],
                'password': password,  # رمز عبور بعداً هش می‌شود
            }

            messages.success(request, f'✅ کد تأیید به شماره {phone} ارسال شد', 'success')
            return redirect('accounts:verify_view')

        # اگر فرم معتبر نباشد
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f'❌ {error}', 'error')

        return render(request, self.template_name, {'form': form})


class UserVerifyCodeView(View):
    form_class = VeryfiCodeForm
    template_name = 'accounts/verify.html'

    def get(self, request):
        # بررسی وجود اطلاعات ثبت‌نام در session
        user_session = request.session.get('user_registration')
        if not user_session:
            messages.error(request, '❌ اطلاعات ثبت‌نام یافت نشد. لطفاً دوباره تلاش کنید.', 'error')
            return redirect('accounts:register_view')

        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        user_session = request.session.get('user_registration')
        if not user_session:
            messages.error(request, '❌ اطلاعات ثبت‌نام منقضی شده است. لطفاً دوباره تلاش کنید.', 'error')
            return redirect('accounts:register_view')

        # بررسی وجود کد در دیتابیس
        try:
            code_instance = OtpCode.objects.get(phone_number=user_session['phone_number'])
        except OtpCode.DoesNotExist:
            messages.error(request, '❌ کد تأیید منقضی شده است. لطفاً دوباره تلاش کنید.', 'error')
            return redirect('accounts:register_view')

        form = self.form_class(request.POST)
        if form.is_valid():
            cd = form.cleaned_data

            # بررسی صحت کد
            if str(code_instance.code) == cd['code']:
                # ایجاد کاربر جدید
                try:
                    user = User.objects.create_user(
                        phone_number=user_session['phone_number'],
                        email=user_session['email'],
                        full_name=user_session['full_name'],
                        password=user_session['password']
                    )

                    # حذف کد مصرف شده
                    code_instance.delete()

                    # پاک کردن اطلاعات از session
                    del request.session['user_registration']

                    # ورود خودکار کاربر
                    login(request, user)

                    messages.success(request,
                                     f'✅ {user.full_name} عزیز، ثبت‌نام شما با موفقیت انجام شد. به فروشگاه آنلاین امید ابزار خوش آمدید!',
                                     'success')
                    return redirect('home:home')

                except Exception as e:
                    messages.error(request, f'❌ خطا در ایجاد حساب کاربری: {str(e)}', 'error')
                    return redirect('accounts:register_view')

            else:
                messages.error(request, '❌ کد تأیید اشتباه است. لطفاً دوباره تلاش کنید.', 'error')
                return render(request, self.template_name, {'form': form})

        # اگر فرم معتبر نباشد
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f'❌ {error}', 'error')

        return render(request, self.template_name, {'form': form})


class UserLoginView(View):
    form_class = UserLoginForm
    template_name = 'accounts/login.html'

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(request, phone_number=cd['phone_number'], password=cd['password'])

            if user is not None:
                login(request, user)
                messages.success(request, f'✅ {user.full_name or "کاربر عزیز"}، به حساب کاربری خود خوش آمدید',
                                 'success')

                # هدایت به صفحه قبلی یا صفحه اصلی
                next_url = request.GET.get('next', 'home:home')
                return redirect(next_url)
            else:
                messages.error(request, '❌ شماره تلفن یا رمز عبور اشتباه است.', 'error')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'❌ {error}', 'error')

        return render(request, self.template_name, {'form': form})


class UserLogoutView(LoginRequiredMixin, View):
    def get(self, request):
        logout(request)
        messages.success(request, '✅ با موفقیت از حساب کاربری خود خارج شدید', 'success')
        return redirect('home:home')

    def post(self, request):
        logout(request)
        messages.success(request, '✅ با موفقیت از حساب کاربری خود خارج شدید', 'success')
        return redirect('home:home')

# accounts/views.py
class UserDashboardView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'accounts/dashboard.html', {'user': request.user})