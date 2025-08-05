from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("blacklist/add/", views.add_blacklist_word, name="add-blacklist"),
    path("blacklist/delete/<int:pk>/", views.delete_blacklist_word, name="delete-blacklist"),
    path("password/edit/", views.edit_group_password, name="edit-password"),
]
