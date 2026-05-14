from datetime import date, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db.models import Sum
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Food, MealEntry


def dashboard(request):
    """Display today's meal entries, totals, weekly chart, and recent entries."""
    today = timezone.localdate()
    entries = MealEntry.objects.filter(date=today).select_related("food")

    meals = {"breakfast": [], "lunch": [], "dinner": [], "snack": []}
    for entry in entries:
        meals[entry.meal_type].append(entry)

    totals = {
        "calories": sum(e.calories for e in entries),
        "protein": sum(e.protein for e in entries),
        "carbs": sum(e.carbs for e in entries),
        "fat": sum(e.fat for e in entries),
    }

    last_7 = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        cal = sum(
            e.calories
            for e in MealEntry.objects.filter(date=d).select_related("food")
        )
        last_7.append({"date": d.strftime("%a"), "calories": cal})

    recent_entries = MealEntry.objects.order_by("-date", "-created_at")[:5]

    context = {
        "meals": meals,
        "totals": totals,
        "today": today,
        "last_7": last_7,
        "recent_entries": recent_entries,
    }
    return render(request, "tracker/dashboard.html", context)


def food_list(request):
    """Display all food items with optional search filtering."""
    query = request.GET.get("q", "")
    foods = Food.objects.all()
    if query:
        foods = foods.filter(name__icontains=query)
    return render(request, "tracker/food_list.html", {"foods": foods, "query": query})


def add_food(request):
    """Handle creation of a new food item via form submission."""
    if request.method == "POST":
        name = request.POST.get("name")
        if Food.objects.filter(name__iexact=name).exists():
            messages.error(request, f'"{name}" already exists.')
            return redirect("add_food")
        Food.objects.create(
            name=name,
            calories_per_100g=request.POST.get("calories", 0),
            protein_per_100g=request.POST.get("protein", 0),
            carbs_per_100g=request.POST.get("carbs", 0),
            fat_per_100g=request.POST.get("fat", 0),
        )
        messages.success(request, f'"{name}" added!')
        return redirect("food_list")
    return render(request, "tracker/food_form.html", {"title": "Add Food"})


def edit_food(request, pk):
    """Handle editing an existing food item."""
    food = get_object_or_404(Food, pk=pk)
    if request.method == "POST":
        food.name = request.POST.get("name")
        food.calories_per_100g = request.POST.get("calories", 0)
        food.protein_per_100g = request.POST.get("protein", 0)
        food.carbs_per_100g = request.POST.get("carbs", 0)
        food.fat_per_100g = request.POST.get("fat", 0)
        food.save()
        messages.success(request, f'"{food.name}" updated!')
        return redirect("food_list")
    return render(request, "tracker/food_form.html", {"food": food, "title": "Edit Food"})


def log_meal(request):
    """Log a new meal entry linking a food, amount, meal type, and date."""
    foods = Food.objects.all()
    if request.method == "POST":
        food = get_object_or_404(Food, pk=request.POST.get("food"))
        MealEntry.objects.create(
            food=food,
            amount_g=request.POST.get("amount", 0),
            meal_type=request.POST.get("meal_type"),
            date=request.POST.get("date", timezone.localdate()),
        )
        messages.success(request, "Meal logged!")
        return redirect("dashboard")
    return render(request, "tracker/log_meal.html", {"foods": foods})


@require_POST
def delete_entry(request, pk):
    """Delete a single meal entry. POST only for security."""
    entry = get_object_or_404(MealEntry, pk=pk)
    entry.delete()
    messages.success(request, "Entry deleted.")
    return redirect("dashboard")


@require_POST
def delete_food(request, pk):
    """Delete a food item from the database. POST only for security."""
    food = get_object_or_404(Food, pk=pk)
    food.delete()
    messages.success(request, f'"{food.name}" deleted.')
    return redirect("food_list")


@require_POST
def reset_today(request):
    """Delete all meal entries for today. POST only for security."""
    today = timezone.localdate()
    MealEntry.objects.filter(date=today).delete()
    messages.success(request, "Today's entries have been reset.")
    return redirect("dashboard")
