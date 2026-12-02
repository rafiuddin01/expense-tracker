from unicodedata import category

from django.http import response

from .models import Category
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class ExpenseAPITest(APITestCase):


    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="TestPass123!"
        )

    def test_expense_api_requires_authentication(self):
        response = self.client.get('/api/expenses/')
        self.assertEqual(response.status_code, 401)

    def test_authenticated_user_can_view_expenses(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get('/api/expenses/')

        self.assertEqual(response.status_code, 200)

    def test_authenticated_user_can_create_expense(self):
        self.client.force_authenticate(user=self.user)

        category = Category.objects.create(
        user=self.user,
        name="Food"
         )

        data = {
        "title": "Lunch",
        "amount": "150.00",
        "description": "College lunch",
        "category": category.id,
        "date": "2026-12-01"
        }

        response = self.client.post(
        '/api/expenses/',
        data,
        format='json'
        )

        self.assertEqual(response.status_code, 201)    
    
    def test_user_can_only_see_own_expenses(self):
        user2 = User.objects.create_user(
        email="user2@example.com",
        password="TestPass123!"
        )

        Category.objects.create(
            user=self.user,
            name="Food"
        )

        category2 = Category.objects.create(
            user=user2,
            name="Travel"
        )

        from .models import Expense

        Expense.objects.create(
            user=self.user,
            title="My Lunch",
            amount="150.00",
            date="2026-12-01"
        )

        Expense.objects.create(
            user=user2,
            category=category2,
            title="Other User Expense",
            amount="500.00",
            date="2026-12-01"
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get('/api/expenses/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'My Lunch')

    
    def test_expense_amount_must_be_positive(self):
        self.client.force_authenticate(user=self.user)

        category = Category.objects.create(
            user=self.user,
            name="Food"
        )

        data = {
            "title": "Invalid Expense",
            "amount": "-100.00",
            "description": "Testing negative amount",
            "category": category.id,
            "date": "2026-12-02"
        }

        response = self.client.post(
        '/api/expenses/',
        data,
        format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_user_cannot_use_another_users_category(self):
        user2 = User.objects.create_user(
            email="user3@example.com",
            password="TestPass123!"
        )

        category = Category.objects.create(
            user=user2,
            name="Private Food"
        )

        self.client.force_authenticate(user=self.user)

        data = {
            "title": "Test Expense",
            "amount": "100.00",
            "description": "Testing category ownership",
            "category": category.id,
            "date": "2026-12-02"
        }

        response = self.client.post(
        '/api/expenses/',
        data,
        format='json'
        )

        self.assertEqual(response.status_code, 400)

