from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import BlacklistWord, BlacklistUser, GroupSettings
from .forms import BlacklistWordForm, BlacklistUserForm, PasswordForm

def home(request):
    return render(request, "home.html")

@login_required
def dashboard(request):
    words = BlacklistWord.objects.all()
    users = BlacklistUser.objects.all()
    pw = GroupSettings.objects.first()

    return render(request, "dashboard.html", {
        "blacklist_words": words,
        "blacklist_users": users,
        "group_password": pw,
    })

@login_required
def add_blacklist_word(request):
    if request.method == "POST":
        form = BlacklistWordForm(request.POST)
        if form.is_valid():
            form.save()
    return redirect("dashboard")

@login_required
def delete_blacklist_word(request, pk):
    word = get_object_or_404(BlacklistWord, pk=pk)
    word.delete()
    return redirect("dashboard")

@login_required
def edit_group_password(request):
    pw = GroupSettings.objects.first()
    if request.method == "POST":
        form = PasswordForm(request.POST, instance=pw)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = PasswordForm(instance=pw)
    return render(request, "edit_password.html", {"form": form})
