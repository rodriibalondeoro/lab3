from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from billing.models import Provider, Barrel, Invoice, InvoiceLine
from django.contrib.auth import get_user_model
from datetime import date

User = get_user_model()

class Exercise6DeletionTests(APITestCase):
    def setUp(self):
        # Proveedores, usuarios, barril, factura y linea de factura
        self.provider_a = Provider.objects.create(name="Provider A", tax_id="A123")
        self.admin = User.objects.create_superuser(username="admin", password="password123@")

        self.barrel = Barrel.objects.create(
            provider=self.provider_a,
            number="B-001",
            oil_type="Regular",
            liters=100,
            billed=True
        )
        self.invoice = Invoice.objects.create(
            provider=self.provider_a,
            invoice_no="INV-1",
            issued_on=date.today()
        )

        self.line = InvoiceLine.objects.create(
            invoice=self.invoice,
            barrel=self.barrel,
            liters=100,
            unit_price="1.00",
            description="Línea de factura de prueba"
        )

    def test_delete_billed_barrel_should_fail(self):
        # Intentamos borrar un barril facturado
        self.client.force_authenticate(user=self.admin)
        url = reverse("barrel-detail", args=[self.barrel.id])
        response = self.client.delete(url)
        
        # Debe dar error
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["detail"], "Cannot delete billed barrel.")
        
        # Verificar que el barril sigue existiendo
        self.assertTrue(Barrel.objects.filter(id=self.barrel.id).exists())
