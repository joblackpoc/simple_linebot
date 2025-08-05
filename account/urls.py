from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Authentication
    path("login/", auth_views.LoginView.as_view(template_name="account/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
    path("profile/", views.profile_view, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path('password-change/', 
         auth_views.PasswordChangeView.as_view(
             template_name='account/change_password.html',
             success_url='/account/password-change/done/'
         ), 
         name='change_password'),
    
    path('password-change/done/', 
         auth_views.PasswordChangeDoneView.as_view(
             template_name='account/change_password_done.html'
         ), 
         name='change_password_done'),
    # Password Reset
    path("password-reset/", 
         auth_views.PasswordResetView.as_view(
             template_name="account/password_reset.html",
             email_template_name="account/password_reset_email.html",
             subject_template_name="account/password_reset_subject.txt",
             success_url="/account/password-reset/done/"
         ), 
         name="password_reset"),
    
    path("password-reset/done/", 
         auth_views.PasswordResetDoneView.as_view(
             template_name="account/password_reset_done.html"
         ), 
         name="password_reset_done"),
    
    path("password-reset-confirm/<uidb64>/<token>/", 
         auth_views.PasswordResetConfirmView.as_view(
             template_name="account/password_reset_confirm.html",
             success_url="/account/password-reset/complete/"
         ), 
         name="password_reset_confirm"),
    
    path("password-reset/complete/", 
         auth_views.PasswordResetCompleteView.as_view(
             template_name="account/password_reset_complete.html"
         ), 
         name="password_reset_complete"),
    
    # Password Change (logged in users)
    path("password-change/", 
         auth_views.PasswordChangeView.as_view(
             template_name="account/password_change.html",
             success_url="/account/password-change/done/"
         ), 
         name="password_change"),
    
    path("password-change/done/", 
         auth_views.PasswordChangeDoneView.as_view(
             template_name="account/password_change_done.html"
         ), 
         name="password_change_done"),
    
    # 2FA Views
    path("2fa/setup/", views.setup_2fa, name="setup_2fa"),
    path("2fa/verify/", views.verify_2fa, name="verify_2fa"),

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

