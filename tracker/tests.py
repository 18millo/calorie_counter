from datetime import date
from django.test import TestCase, Client
from django.urls import reverse
from .models import Food, MealEntry


class ModelTests(TestCase):
    """Test the Food and MealEntry model logic."""

    def setUp(self):
        self.food = Food.objects.create(
            name="Banana",
            calories_per_100g=89,
            protein_per_100g=1.1,
            carbs_per_100g=22.8,
            fat_per_100g=0.3,
        )

    def test_food_creation(self):
        """Verify Food string representation."""
        self.assertEqual(str(self.food), "Banana")

    def test_meal_entry_calories(self):
        """Verify meal entry property calculations for 100g serving."""
        entry = MealEntry.objects.create(
            food=self.food, amount_g=100, meal_type="breakfast", date=date.today()
        )
        self.assertEqual(entry.calories, 89)
        self.assertEqual(entry.protein, 1.1)
        self.assertEqual(entry.carbs, 22.8)
        self.assertEqual(entry.fat, 0.3)

    def test_meal_entry_scaled(self):
        """Verify meal entry property calculations for 50g serving."""
        entry = MealEntry.objects.create(
            food=self.food, amount_g=50, meal_type="snack", date=date.today()
        )
        self.assertEqual(entry.calories, 44)  # 89 * 50 / 100


class ViewTests(TestCase):
    """Test all view functions return correct responses."""

    def setUp(self):
        self.client = Client()
        self.food = Food.objects.create(
            name="Banana", calories_per_100g=89,
            protein_per_100g=1.1, carbs_per_100g=22.8, fat_per_100g=0.3,
        )

    def test_dashboard_200(self):
        """Dashboard page loads successfully."""
        resp = self.client.get(reverse("dashboard"))
        self.assertEqual(resp.status_code, 200)

    def test_food_list_200(self):
        """Food list page loads successfully."""
        resp = self.client.get(reverse("food_list"))
        self.assertEqual(resp.status_code, 200)

    def test_add_food_get_200(self):
        """Add food form page loads successfully."""
        resp = self.client.get(reverse("add_food"))
        self.assertEqual(resp.status_code, 200)

    def test_add_food_post(self):
        """Adding a new food via POST creates the record and redirects."""
        resp = self.client.post(reverse("add_food"), {
            "name": "Apple", "calories": 52, "protein": 0.3, "carbs": 14, "fat": 0.2,
        })
        self.assertRedirects(resp, reverse("food_list"))
        self.assertTrue(Food.objects.filter(name="Apple").exists())

    def test_log_meal_get_200(self):
        """Log meal form page loads successfully."""
        resp = self.client.get(reverse("log_meal"))
        self.assertEqual(resp.status_code, 200)

    def test_log_meal_post(self):
        """Logging a meal via POST creates a MealEntry and redirects."""
        resp = self.client.post(reverse("log_meal"), {
            "food": self.food.pk, "amount": 100, "meal_type": "lunch",
        })
        self.assertRedirects(resp, reverse("dashboard"))
        self.assertEqual(MealEntry.objects.count(), 1)

    def test_delete_entry(self):
        """Deleting a meal entry removes it and redirects to dashboard."""
        entry = MealEntry.objects.create(
            food=self.food, amount_g=100, meal_type="breakfast", date=date.today()
        )
        resp = self.client.post(reverse("delete_entry", args=[entry.pk]))
        self.assertRedirects(resp, reverse("dashboard"))
        self.assertEqual(MealEntry.objects.count(), 0)

    def test_delete_entry_get_returns_405(self):
        """GET on delete_entry should return 405 Method Not Allowed."""
        entry = MealEntry.objects.create(
            food=self.food, amount_g=100, meal_type="breakfast", date=date.today()
        )
        resp = self.client.get(reverse("delete_entry", args=[entry.pk]))
        self.assertEqual(resp.status_code, 405)

    def test_delete_food(self):
        """Deleting a food item removes it and redirects to food list."""
        resp = self.client.post(reverse("delete_food", args=[self.food.pk]))
        self.assertRedirects(resp, reverse("food_list"))
        self.assertFalse(Food.objects.filter(pk=self.food.pk).exists())

    def test_delete_food_get_returns_405(self):
        """GET on delete_food should return 405 Method Not Allowed."""
        resp = self.client.get(reverse("delete_food", args=[self.food.pk]))
        self.assertEqual(resp.status_code, 405)

    def test_reset_today(self):
        """Reset removes all of today's meal entries and redirects."""
        MealEntry.objects.create(
            food=self.food, amount_g=100, meal_type="breakfast", date=date.today()
        )
        MealEntry.objects.create(
            food=self.food, amount_g=50, meal_type="lunch", date=date.today()
        )
        resp = self.client.post(reverse("reset_today"))
        self.assertRedirects(resp, reverse("dashboard"))
        self.assertEqual(MealEntry.objects.count(), 0)

    def test_reset_today_get_returns_405(self):
        """GET on reset_today should return 405 Method Not Allowed."""
        resp = self.client.get(reverse("reset_today"))
        self.assertEqual(resp.status_code, 405)
