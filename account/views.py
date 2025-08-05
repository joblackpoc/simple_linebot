import pyotp
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.conf import settings
from django.core.cache import cache
from .models import UserProfile
from .forms import TOTPVerifyForm
import qrcode
import qrcode.image.svg
from io import BytesIO
import base64
from .forms import ProfileEditForm, ProfilePictureForm
from django.contrib.auth.views import PasswordChangeView, PasswordChangeDoneView
from django.urls import reverse_lazy


@login_required
def profile_view(request):
    profile = UserProfile.objects.get(user=request.user)
    
    # Redirect to 2FA setup if not enabled
    if not profile.is_2fa_enabled:
        messages.warning(request, "You must setup Two-Factor Authentication first")
        return redirect('setup_2fa')
    
    # Handle profile picture upload
    if request.method == 'POST' and 'profile_picture' in request.FILES:
        form = ProfilePictureForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile picture updated successfully!')
            return redirect('profile')
    else:
        form = ProfilePictureForm(instance=profile)
    
    return render(request, "account/profile.html", {
        'profile': profile,
        'user': request.user,
        'picture_form': form
    })

@login_required
def profile_edit(request):
    profile = UserProfile.objects.get(user=request.user)
    
    # Block access if 2FA not enabled
    if not profile.is_2fa_enabled:
        messages.error(request, "You must enable Two-Factor Authentication first")
        return redirect('setup_2fa')
    
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileEditForm(instance=request.user)
    
    return render(request, "account/profile_edit.html", {'form': form})

class CustomPasswordChangeView(PasswordChangeView):
    template_name = 'account/change_password.html'
    success_url = reverse_lazy('change_password_done')

class CustomPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = 'account/change_password_done.html'

@login_required
def setup_2fa(request):
    """
    View for setting up Two-Factor Authentication.
    Handles QR code generation, secret key creation, and initial setup.
    """
    
    # Clear any existing messages to prevent duplicates
    storage = messages.get_messages(request)
    for message in storage:
        pass  # This iterates through and clears the messages

    # Rate limiting check
    cache_key = f"2fa_setup_{request.user.id}"
    if cache.get(cache_key):
        return render(request, "account/rate_limited.html", {
            'action': '2FA setup',
            'cooldown': 60
        })

    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found. Please contact support.")
        return redirect('logout')

    # If 2FA already enabled, redirect to profile
    if profile.is_2fa_enabled:
        messages.info(request, "Two-Factor Authentication is already enabled.")
        return redirect('profile')

    # Generate new TOTP secret if none exists
    if not profile.totp_secret:
        profile.totp_secret = pyotp.random_base32()
        profile.save()

    # Generate TOTP URI for QR code
    totp = pyotp.totp.TOTP(profile.totp_secret)
    issuer_name = getattr(settings, 'OTP_ISSUER_NAME', 'LINEGroupBot')
    totp_uri = totp.provisioning_uri(
        name=request.user.username,
        issuer_name=issuer_name
    )

    # Generate QR code locally
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(totp_uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64 for HTML embedding
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    qr_code_b64 = base64.b64encode(buffer.getvalue()).decode()

    # Set rate limit
    cache.set(cache_key, True, timeout=60)

    # Store in session for verification step
    request.session['pending_2fa_secret'] = profile.totp_secret
    request.session['2fa_setup_time'] = timezone.now().isoformat()

    context = {
        'qr_code_b64': qr_code_b64,
        'secret_key': profile.totp_secret,
        'issuer': issuer_name,
        'username': request.user.username,
        'debug': settings.DEBUG,
        'totp_uri': totp_uri,  # For debugging purposes
    }

    return render(request, "account/setup_2fa.html", context)

@login_required
def verify_2fa(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found.")
        return redirect('logout')

    # Check if setup was recent (within 10 minutes)
    setup_time = request.session.get('2fa_setup_time')
    if setup_time:
        setup_time = timezone.datetime.fromisoformat(setup_time)
        if timezone.now() - setup_time > timedelta(minutes=10):
            messages.error(request, "2FA setup session expired. Please start again.")
            return redirect('setup_2fa')

    # Rate limiting
    cache_key = f"2fa_attempts_{request.user.id}"
    attempts = cache.get(cache_key, 0)
    if attempts >= 5:
        messages.error(request, "Too many attempts. Please wait before trying again.")
        return redirect('login')
    
    if request.method == 'POST':
        form = TOTPVerifyForm(request.POST)
        if form.is_valid():
            token = form.cleaned_data['token']
            
            # Use the verify_totp method from UserProfile
            if profile.verify_totp(token):
                request.session['is_verified_2fa'] = True
                request.session['2fa_verified_at'] = timezone.now().isoformat()
                profile.is_2fa_enabled = True  # Mark 2FA as enabled
                profile.save()
                
                # Reset failed attempts
                cache.delete(cache_key)
                messages.success(request, "Two-Factor Authentication successfully enabled!")
                return redirect('profile')
            else:
                # Increment failed attempts
                attempts += 1
                cache.set(cache_key, attempts, timeout=900)  # 15 minutes
                messages.error(request, "Invalid token. Please try again.")
    else:
        form = TOTPVerifyForm()

    return render(request, "account/verify_2fa.html", {
        "form": form,
        "remaining_attempts": 5 - attempts
    })