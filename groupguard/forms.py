from django import forms
from .models import BlacklistWord, BlacklistUser, GroupSettings

class BlacklistWordForm(forms.ModelForm):
    class Meta:
        model = BlacklistWord
        fields = ["word"]

class BlacklistUserForm(forms.ModelForm):
    class Meta:
        model = BlacklistUser
        fields = ["line_user_id", "reason"] 

class PasswordForm(forms.ModelForm):
    class Meta:
        model = GroupSettings
        fields = ["group_id", "join_password"]
