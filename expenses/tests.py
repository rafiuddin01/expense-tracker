from django.http import response

from .models import Category, Expense, Income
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

class IncomeAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="income@example.com",
            password="TestPass123!"
        )

    def test_income_api_requires_authentication(self):
        response = self.client.get('/api/incomes/')
        self.assertEqual(response.status_code, 401)

    def test_authenticated_user_can_view_incomes(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get('/api/incomes/')

        self.assertEqual(response.status_code, 200)
    def test_authenticated_user_can_create_income(self):
        self.client.force_authenticate(user=self.user)

        data = {
            "title": "Monthly Salary",
            "amount": "25000.00",
            "source": "Salary",
            "description": "Monthly salary",
            "date": "2026-12-08"
        }

        response = self.client.post(
        '/api/incomes/',
        data,
        format='json'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Income.objects.count(), 1)    
    def test_income_amount_must_be_positive(self):
        self.client.force_authenticate(user=self.user)

        data = {
            "title": "Invalid Income",
            "amount": "-500.00",
            "source": "Salary",
            "description": "Testing negative amount",
            "date": "2026-12-08"
        }

        response = self.client.post(
        '/api/incomes/',
        data,
        format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_user_can_only_see_own_incomes(self):
        user2 = User.objects.create_user(
        email="another@example.com",
        password="TestPass123!"
            )

        Income.objects.create(
            user=self.user,
            title="My Salary",
            amount="25000.00",
            source="Salary",
            date="2026-12-11"
        )

        Income.objects.create(
            user=user2,
            title="Other User Salary",
            amount="30000.00",
            source="Salary",
            date="2026-12-11"
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get('/api/incomes/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'My Salary')
    def test_user_cannot_access_another_users_income(self):
        user2 = User.objects.create_user(
            email="private@example.com",
            password="TestPass123!"
        )

        income = Income.objects.create(
            user=user2,
            title="Private Salary",
            amount="30000.00",
            source="Salary",
            date="2026-12-11"
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(
        f'/api/incomes/{income.id}/'
        )

        self.assertEqual(response.status_code, 404) 
    def test_user_can_update_own_income(self):
        self.client.force_authenticate(user=self.user)

        income = Income.objects.create(
            user=self.user,
            title="Monthly Salary",
            amount="25000.00",
            source="Salary",
            date="2026-12-11"
        )

        data = {
            "title": "Updated Salary",
            "amount": "30000.00",
            "source": "Salary",
            "description": "Updated salary",
            "date": "2026-12-11"
            }

        response = self.client.put(
            f'/api/incomes/{income.id}/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, 200) 
    def test_user_can_delete_own_income(self):
        self.client.force_authenticate(user=self.user)

        income = Income.objects.create(
            user=self.user,
            title="Temporary Income",
            amount="5000.00",
            source="Freelance",
            date="2026-12-11"
        )

        response = self.client.delete(
            f'/api/incomes/{income.id}/'
        )

        self.assertEqual(response.status_code, 204)
        self.assertEqual(Income.objects.count(), 0)

    def test_income_update_rejects_negative_amount(self):
            income = Income.objects.create(
                user=self.user,
                title="Monthly Salary",
                amount="25000.00",
                source="Job",
                date="2026-12-10"
            )
    
            self.client.force_authenticate(user=self.user)
    
            response = self.client.patch(
                f"/api/incomes/{income.id}/",
                {"amount": "-500.00"},
                format="json"
            )
    
            self.assertEqual(response.status_code, 400)
    
            income.refresh_from_db()
            self.assertEqual(float(income.amount), 25000.00)
    
class SummaryAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="summary@example.com",
            password="TestPass123!"
        )

    def test_summary_requires_authentication(self):
        response = self.client.get('/api/summary/')

        self.assertEqual(response.status_code, 401) 
    def test_summary_calculates_correct_totals(self):
        Income.objects.create(
            user=self.user,
            title="Salary",
            amount="25000.00",
            source="Job",
            date="2026-12-13"
        )

        Expense.objects.create(
            user=self.user,
            title="Food",
            amount="5000.00",
            date="2026-12-13"
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get('/api/summary/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            float(response.data['total_income']), 25000.00
        )
        self.assertEqual(
            float(response.data['total_expenses']), 5000.00
        )
        self.assertEqual(
            float(response.data['balance']), 20000.00
        )       
    def test_summary_contains_only_logged_in_users_data(self):
        user2 = User.objects.create_user(
            email="summaryuser2@example.com",
            password="TestPass123!"
        )

        Income.objects.create(
            user=self.user,
            title="My Salary",
            amount="25000.00",
            source="Job",
            date="2026-12-13"
        )

        Expense.objects.create(
            user=user2,
            title="Other User Expense",
            amount="5000.00",
            date="2026-12-13"
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get('/api/summary/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(float(response.data['total_income']), 25000.00)
        self.assertEqual(float(response.data['total_expenses']), 0.00)
        self.assertEqual(float(response.data['balance']), 25000.00)  

class MonthlyReportAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="monthly@example.com",
            password="TestPass123!"
        )

    def test_monthly_report_calculates_totals(self):
        Income.objects.create(
            user=self.user,
            title="Salary",
            amount="25000.00",
            source="Job",
            date="2026-12-10"
        )

        Expense.objects.create(
            user=self.user,
            title="Food",
            amount="5000.00",
            date="2026-12-12"
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            "/api/monthly-report/?month=12&year=2026"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(float(response.data["total_income"]), 25000.00)
        self.assertEqual(float(response.data["total_expenses"]), 5000.00)
        self.assertEqual(float(response.data["balance"]), 20000.00)

    def test_monthly_report_requires_month_and_year(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/monthly-report/")

        self.assertEqual(response.status_code, 400)

    def test_monthly_report_rejects_invalid_month(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            "/api/monthly-report/?month=13&year=2026"
        )

        self.assertEqual(response.status_code, 400)

    def test_monthly_report_only_includes_logged_in_users_data(self):
        user2 = User.objects.create_user(
            email="monthlyuser2@example.com",
            password="TestPass123!"
        )

        Income.objects.create(
            user=self.user,
            title="My Salary",
            amount="25000.00",
            source="Job",
            date="2026-12-10"
        )

        Expense.objects.create(
            user=user2,
            title="Other User Expense",
            amount="10000.00",
            date="2026-12-12"
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            "/api/monthly-report/?month=12&year=2026"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(float(response.data["total_income"]), 25000.00)
        self.assertEqual(float(response.data["total_expenses"]), 0.00)
        self.assertEqual(float(response.data["balance"]), 25000.00)

class CategoryAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="category@example.com",
            password="TestPass123!"
        )
        self.client.force_authenticate(user=self.user)

    def test_user_can_create_category(self):
        response = self.client.post(
            "/api/categories/",
            {"name": "Food"},
            format="json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Category.objects.filter(
                user=self.user,
                name="Food"
            ).exists()
        )

    def test_user_can_view_own_categories(self):
        Category.objects.create(
            user=self.user,
            name="Travel"
        )

        response = self.client.get("/api/categories/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_user_can_update_own_category(self):
        category = Category.objects.create(
            user=self.user,
            name="Food"
        )

        response = self.client.patch(
            f"/api/categories/{category.id}/",
            {"name": "Groceries"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        category.refresh_from_db()
        self.assertEqual(category.name, "Groceries")

    def test_user_can_delete_own_category(self):
        category = Category.objects.create(
            user=self.user,
            name="Travel"
        )

        response = self.client.delete(
            f"/api/categories/{category.id}/"
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            Category.objects.filter(id=category.id).exists()
        )

    def test_user_cannot_access_another_users_category(self):
        user2 = User.objects.create_user(
            email="categoryuser2@example.com",
            password="TestPass123!"
        )

        category = Category.objects.create(
            user=user2,
            name="Private"
        )

        response = self.client.get(
            f"/api/categories/{category.id}/"
        )

        self.assertEqual(response.status_code, 404)

class ExpenseUpdateDeleteAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="expensecrud@example.com",
            password="TestPass123!"
        )
        self.client.force_authenticate(user=self.user)

    def test_user_can_update_own_expense(self):
        expense = Expense.objects.create(
            user=self.user,
            title="Lunch",
            amount="200.00",
            date="2026-12-10"
        )

        response = self.client.patch(
            f"/api/expenses/{expense.id}/",
            {"title": "Dinner", "amount": "300.00"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        expense.refresh_from_db()
        self.assertEqual(expense.title, "Dinner")
        self.assertEqual(float(expense.amount), 300.00)

    def test_user_can_delete_own_expense(self):
        expense = Expense.objects.create(
            user=self.user,
            title="Travel",
            amount="500.00",
            date="2026-12-10"
        )

        response = self.client.delete(
            f"/api/expenses/{expense.id}/"
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            Expense.objects.filter(id=expense.id).exists()
        )

    def test_user_cannot_access_another_users_expense(self):
        user2 = User.objects.create_user(
            email="otherexpense@example.com",
            password="TestPass123!"
        )

        expense = Expense.objects.create(
            user=user2,
            title="Private expense",
            amount="1000.00",
            date="2026-12-10"
        )

        response = self.client.get(
            f"/api/expenses/{expense.id}/"
        )

        self.assertEqual(response.status_code, 404)


   

   