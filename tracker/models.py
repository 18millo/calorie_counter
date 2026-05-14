from django.db import models
from django.core.validators import MinValueValidator


class Food(models.Model):
    """Represents a food item with its nutritional values per 100g."""

    name = models.CharField(max_length=200, unique=True)
    calories_per_100g = models.FloatField(validators=[MinValueValidator(0)])
    protein_per_100g = models.FloatField(default=0, validators=[MinValueValidator(0)])
    carbs_per_100g = models.FloatField(default=0, validators=[MinValueValidator(0)])
    fat_per_100g = models.FloatField(default=0, validators=[MinValueValidator(0)])

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class MealEntry(models.Model):
    """Records a specific meal entry linking a food item to a meal and date."""

    class MealType(models.TextChoices):
        BREAKFAST = "breakfast", "Breakfast"
        LUNCH = "lunch", "Lunch"
        DINNER = "dinner", "Dinner"
        SNACK = "snack", "Snack"

    food = models.ForeignKey(Food, on_delete=models.CASCADE, related_name="entries")
    amount_g = models.FloatField(validators=[MinValueValidator(0)])
    meal_type = models.CharField(max_length=20, choices=MealType)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        verbose_name_plural = "meal entries"

    @property
    def calories(self):
        """Calculate calories based on amount and food's per-100g value."""
        return round(self.food.calories_per_100g * self.amount_g / 100)

    @property
    def protein(self):
        """Calculate protein based on amount and food's per-100g value."""
        return round(self.food.protein_per_100g * self.amount_g / 100, 1)

    @property
    def carbs(self):
        """Calculate carbs based on amount and food's per-100g value."""
        return round(self.food.carbs_per_100g * self.amount_g / 100, 1)

    @property
    def fat(self):
        """Calculate fat based on amount and food's per-100g value."""
        return round(self.food.fat_per_100g * self.amount_g / 100, 1)

    def __str__(self):
        return f"{self.food.name} ({self.amount_g}g) - {self.meal_type}"
