from django.contrib import admin
from .models import Food, MealEntry


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = ["name", "calories_per_100g", "protein_per_100g", "carbs_per_100g", "fat_per_100g"]
    search_fields = ["name"]


@admin.register(MealEntry)
class MealEntryAdmin(admin.ModelAdmin):
    list_display = ["food", "amount_g", "meal_type", "date", "calories"]
    list_filter = ["meal_type", "date"]
