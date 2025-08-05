from django import forms
from django.core.validators import MinLengthValidator, MaxLengthValidator, RegexValidator
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User
from .models import UserProfile


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class ProfilePictureForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['profile_picture']
        widgets = {
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'})
        }

class TOTPVerifyForm(forms.Form):
    token = forms.CharField(
        label=_('2FA Token'),
        max_length=6,
        min_length=6,
        validators=[
            MinLengthValidator(6),
            MaxLengthValidator(6),
            RegexValidator(
                regex='^[0-9]{6}$',
                message=_('Token must be exactly 6 digits.')
            )
        ],
        widget=forms.TextInput(attrs={
            'autocomplete': 'off',
            'inputmode': 'numeric',
            'pattern': '[0-9]{6}',
            'class': 'form-control',
            'placeholder': '123456'
        }),
        error_messages={
            'required': _('Please enter your 2FA token.'),
            'min_length': _('Token must be exactly 6 digits.'),
            'max_length': _('Token must be exactly 6 digits.'),
        }
    )

    def clean_token(self):
        token = self.cleaned_data.get('token')
        if not token or len(token) != 6 or not token.isdigit():
            raise forms.ValidationError(_('Invalid token format.'))
        return token