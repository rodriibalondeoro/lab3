from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model

User = get_user_model()

class Exercise1SignupTests(APITestCase):
    def test_signup_requires_first_name(self):
        # El registro debe requerir el nombre
        url = reverse("user-signup")
        payload = {
            "username": "testuser",
            "password": "password123@",
            "last_name": "Medina",
            "email": "testuser@example.com",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("first_name", response.data)

    def test_signup_requires_last_name(self):
        # El registro debe requerir el apellido
        url = reverse("user-signup")
        payload = {
            "username": "testuser",
            "password": "password123@",
            "first_name": "Rodrigo",
            "email": "testuser@example.com",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("last_name", response.data)

    def test_signup_valid_with_first_and_last_name(self):
        # Registro válido con todos los campos requeridos
        url = reverse("user-signup")
        payload = {
            "username": "testuser",
            "password": "password123@",
            "first_name": "Rodrigo",
            "last_name": "Medina",
            "email": "testuser@example.com",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["first_name"], payload["first_name"])
        self.assertEqual(response.data["last_name"], payload["last_name"])
