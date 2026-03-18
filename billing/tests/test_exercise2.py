from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from billing.models import Provider, Invoice, Barrel, InvoiceLine
from django.contrib.auth import get_user_model
from datetime import date

User = get_user_model()

class Exercise2InvoiceLineTests(APITestCase):
    def setUp(self):
        # Creamos los proveedores A y B
        self.provider_a = Provider.objects.create(name="Provider A", tax_id="ABC123")
        self.provider_b = Provider.objects.create(name="Provider B", tax_id="DEF456")
        
        # Creamos un usuario vinculado al proveedor A y lo autenticamos
        self.user = User.objects.create_user(username="user", password="password123@", provider=self.provider_a)
        self.client.force_authenticate(user=self.user)
        
    def test_add_barrel_to_invoice_must_enforce_same_provider(self):              
        # Factura para el Proveedor A
        invoice = Invoice.objects.create(
            provider=self.provider_a,
            invoice_no="INV-A-001",
            issued_on=date.today()
        )
        
        # Barril no facturado para el Proveedor B
        barrel_b = Barrel.objects.create(
            provider=self.provider_b,
            number="B-001",
            oil_type="Extra Virgin",
            liters=100,
            billed=False
        )

        url = reverse("invoice-add-line", args=[invoice.id])
        data = {
            "barrel": barrel_b.id, 
            "liters": 50, 
            "unit_price": "5.00", 
            "description": "Es un error"
        }
        response = self.client.post(url, data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["detail"], "barrel provider must match invoice provider")

        # Verificamos integridad, factura no cobrada ni barril marcado
        self.assertFalse(InvoiceLine.objects.filter(invoice=invoice).exists())
        barrel_b.refresh_from_db()
        self.assertFalse(barrel_b.billed)