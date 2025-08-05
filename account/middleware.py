from django.shortcuts import redirect
from django.urls import reverse
from account.models import UserProfile
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import logout
from django.conf import settings
from django.contrib import messages

class TwoFactorMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.exempt_paths = [
            reverse('login'),
            reverse('logout'),
            reverse('setup_2fa'),
            reverse('verify_2fa'),
            # ... other exempt paths ...
        ]

    def __call__(self, request):
        if request.user.is_authenticated:
            try:
                profile = UserProfile.objects.get(user=request.user)
            except UserProfile.DoesNotExist:
                return redirect(reverse('logout'))

            path = request.path
            
            # Skip if path is exempt
            if any(path.startswith(exempt) for exempt in self.exempt_paths):
                return self.get_response(request)

            # Check if 2FA needs to be enforced
            if not profile.is_2fa_enabled and not path.startswith("/account/2fa/"):
                # Only add message if not already in messages
                if not any(m.message == "You must setup Two-Factor Authentication first" 
                          for m in messages.get_messages(request)):
                    messages.warning(request, "You must setup Two-Factor Authentication first")
                return redirect(reverse("setup_2fa"))

        return self.get_response(request)