from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from billing.models import Provider, Barrel
from django.contrib.auth import get_user_model

User = get_user_model()

class Exercise5ProviderEndpointTests(APITestCase):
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
        
        # Superuser
        self.admin = User.objects.create_superuser(
            username="admin", 
            password="adminpassword123@", 
            email="admin@example.com"
        )
        
        # Añadir barriles para probar litros
        Barrel.objects.create(provider=self.provider_a, number="A1", oil_type="Virgin", liters=100, billed=True)
        Barrel.objects.create(provider=self.provider_a, number="A2", oil_type="Virgin", liters=50, billed=False)

    def test_superuser_sees_all_providers_list(self):
        # El superusuario debe ver todos los proveedores
        self.client.force_authenticate(user=self.admin)
        url = reverse("provider-list")
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Debe ver todos los proveedores (Unknown Provider + Provider A + Provider B)
        self.assertEqual(len(response.data), 3)

    def test_non_superuser_sees_only_own_provider_list(self):
        # El usuario normal debe ver solo su propio proveedor
        self.client.force_authenticate(user=self.user)
        url = reverse("provider-list")
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Solo debe ver el suyo
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.provider_a.id)

    def test_non_superuser_cannot_detail_other_provider(self):
        # Acceder a un proveedor diferente debe lanzar un 404
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse("provider-detail", args=[self.provider_b.id]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_liters_billed_and_to_bill_calculation(self):
        # Comprobamos que la API devuelva los litros calculados correctamente
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse("provider-detail", args=[self.provider_a.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data.get("billed_liters"), 100)
        self.assertEqual(response.data.get("liters_to_bill"), 50)
