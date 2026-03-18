from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from billing.models import Provider, Invoice
from django.contrib.auth import get_user_model
from datetime import date

User = get_user_model()

class Exercise3ScopingTests(APITestCase):
    def setUp(self):
        # Creamos los proveedores A y B
        self.provider_a = Provider.objects.create(name="Provider A", tax_id="ABC123")
        self.provider_b = Provider.objects.create(name="Provider B", tax_id="DEF456")
        
        # User A vinculado al Proveedor A
        self.user = User.objects.create_user(
            username="user", 
            password="password123@", 
            provider=self.provider_a
        )
        self.client.force_authenticate(user=self.user)
        
        # Factura para el Proveedor A
        self.invoice_a = Invoice.objects.create(
            provider=self.provider_a,
            invoice_no="INV-A-1",
            issued_on=date.today()
        )

        # Factura para el Proveedor B
        self.invoice_b = Invoice.objects.create(
            provider=self.provider_b,
            invoice_no="INV-B-1",
            issued_on=date.today()
        )
    
    def test_list_invoices_scoped_to_provider(self):
        # El listado solo debe mostrar facturas del propio proveedor
        url = reverse("invoice-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["invoice_no"], "INV-A-1")
        
    def test_retrieve_invoice_from_other_provider_returns_404(self):
        # Intentamos entrar directo al detalle de una factura del proveedor B
        url = reverse("invoice-detail", args=[self.invoice_b.id])
        response = self.client.get(url)
        
        # El sistema debe responder 404 Not Found porque el objeto está fuera de su queryset
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
