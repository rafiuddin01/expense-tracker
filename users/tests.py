

# Create your tests here.
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import response, status

User = get_user_model()


class RegisterAPITests(APITestCase):

    def test_user_can_register(self):
        data = {
            "email": "register@example.com",
            "password": "StrongPass123!X",
            "password2": "StrongPass123!X",
        }

        response = self.client.post(
            "/api/register/",
            data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            User.objects.filter(email="register@example.com").exists()
        )
    def test_registration_fails_when_passwords_do_not_match(self):
        data = {
            "email": "mismatch@example.com",
            "password": "StrongPass123!X",
            "password2": "DifferentPass123!X",
        }

        response = self.client.post(
        "/api/register/",
        data,
        format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
        User.objects.filter(email="mismatch@example.com").exists()
        )
    def test_registration_fails_with_duplicate_email(self):
        User.objects.create_user(
            email="duplicate@example.com",
            password="StrongPass123!X"
        )

        data = {
            "email": "duplicate@example.com",
            "password": "AnotherStrong123!X",
            "password2": "AnotherStrong123!X",
        }

        response = self.client.post(
        "/api/register/",
        data,
        format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    def test_registration_fails_with_weak_password(self):
        data = {
            "email": "weakpass@example.com",
            "password": "123",
            "password2": "123",
        }

        response = self.client.post(
        "/api/register/",
        data,
        format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
            User.objects.filter(email="weakpass@example.com").exists()
        )            