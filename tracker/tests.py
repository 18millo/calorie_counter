from datetime import date
from django.test import TestCase, Client
from django.urls import reverse
from .models import Food, MealEntry


class ModelTests(TestCase):
    def setUp(self):
        self.food = Food.objects.create(
            name="Banana",
            calories_per_100g=89,
            protein_per_100g=1.1,
            carbs_per_100g=22.8,
            fat_per_100g=0.3,
        )

    def test_food_creation(self):
        self.assertEqual(str(self.food), "Banana")

    def test_meal_entry_calories(self):
        entry = MealEntry.objects.create(
            food=self.food, amount_g=100, meal_type="breakfast", date=date.today()
        )
        self.assertEqual(entry.calories, 89)
        self.assertEqual(entry.protein, 1.1)
        self.assertEqual(entry.carbs, 22.8)
        self.assertEqual(entry.fat, 0.3)

    def test_meal_entry_scaled(self):
        entry = MealEntry.objects.create(
            food=self.food, amount_g=50, meal_type="snack", date=date.today()
        )
        self.assertEqual(entry.calories, 44)  # 89 * 50 / 100


class ViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.food = Food.objects.create(
            name="Banana", calories_per_100g=89,
            protein_per_100g=1.1, carbs_per_100g=22.8, fat_per_100g=0.3,
        )

    def test_dashboard_200(self):
        resp = self.client.get(reverse("dashboard"))
        self.assertEqual(resp.status_code, 200)

    def test_food_list_200(self):
        resp = self.client.get(reverse("food_list"))
        self.assertEqual(resp.status_code, 200)

    def test_add_food_get_200(self):
        resp = self.client.get(reverse("add_food"))
        self.assertEqual(resp.status_code, 200)

    def test_add_food_post(self):
        resp = self.client.post(reverse("add_food"), {
            "name": "Apple", "calories": 52, "protein": 0.3, "carbs": 14, "fat": 0.2,
        })
        self.assertRedirects(resp, reverse("food_list"))
        self.assertTrue(Food.objects.filter(name="Apple").exists())

    def test_log_meal_get_200(self):
        resp = self.client.get(reverse("log_meal"))
        self.assertEqual(resp.status_code, 200)

    def test_log_meal_post(self):
        resp = self.client.post(reverse("log_meal"), {
            "food": self.food.pk, "amount": 100, "meal_type": "lunch",
        })
        self.assertRedirects(resp, reverse("dashboard"))
        self.assertEqual(MealEntry.objects.count(), 1)

    def test_delete_entry(self):
        entry = MealEntry.objects.create(
            food=self.food, amount_g=100, meal_type="breakfast", date=date.today()
        )
        resp = self.client.post(reverse("delete_entry", args=[entry.pk]))
        self.assertRedirects(resp, reverse("dashboard"))
        self.assertEqual(MealEntry.objects.count(), 0)
