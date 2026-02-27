from django.urls import path
from .views import UserRegisterView, UserVerifyCodeView, UserLoginView, UserLogoutView ,UserDashboardView

app_name = 'accounts'

urlpatterns = [
    path('register/', UserRegisterView.as_view(), name='register_view'),
    path('login/', UserLoginView.as_view(), name='login_view'),
    path('logout/', UserLogoutView.as_view(), name='logout_view'),
    path('verify/', UserVerifyCodeView.as_view(), name='verify_view'),
    path('dashboard/', UserDashboardView.as_view(), name='dashboard_view'),

]
