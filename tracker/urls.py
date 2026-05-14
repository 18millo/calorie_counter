from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("foods/", views.food_list, name="food_list"),
    path("foods/add/", views.add_food, name="add_food"),
    path("foods/<int:pk>/edit/", views.edit_food, name="edit_food"),
    path("foods/<int:pk>/delete/", views.delete_food, name="delete_food"),
    path("log/", views.log_meal, name="log_meal"),
    path("delete/<int:pk>/", views.delete_entry, name="delete_entry"),
    path("reset/", views.reset_today, name="reset_today"),
]
