from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from billing.models import Provider, Barrel
from django.contrib.auth import get_user_model

User = get_user_model()

class Exercise4BarrelCreationTests(APITestCase):
    def setUp(self):
        # Proveedores A y B
        self.provider_a = Provider.objects.create(name="Provider A", tax_id="ABC123")
        self.provider_b = Provider.objects.create(name="Provider B", tax_id="DEF456")
        
        # User A vinculado al Proveedor A
        self.user = User.objects.create_user(
            username="user", 
            password="password123@", 
            provider=self.provider_a
        )

    def test_create_barrel_forces_provider_from_user(self):
        # Autenticamos el usuario y ver el listado
        self.client.force_authenticate(user=self.user)
        url = reverse("barrel-list")
        
        payload = {
            "number": "B001",
            "oil_type": "Virgin",
            "liters": 1,
            "provider": self.provider_b.id
        }
        
        response = self.client.post(url, payload, format="json")
    
        # Debe crear el barril exitosamente
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # El proveedor devuelto debe ser el A, no el B
        self.assertEqual(response.data["provider"], self.provider_a.id)
        
        # Verificamos en BBDD que sea Provider A
        barrel = Barrel.objects.get(number="B001")
        self.assertEqual(barrel.provider_id, self.provider_a.id)
