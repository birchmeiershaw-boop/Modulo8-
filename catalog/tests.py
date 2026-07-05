from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from decimal import Decimal
from .models import Category, Product, Order, OrderItem

class CatalogModelTestCase(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Electrónica", description="General")

    def test_category_creation(self):
        self.assertEqual(self.category.name, "Electrónica")
        self.assertEqual(str(self.category), "Electrónica")

    def test_product_creation(self):
        product = Product.objects.create(
            name="Laptop",
            description="Laptop potente",
            price=Decimal("999.99"),
            stock=10,
            category=self.category
        )
        self.assertEqual(product.name, "Laptop")
        self.assertEqual(str(product), "Laptop")
        self.assertEqual(product.price, Decimal("999.99"))

    def test_product_price_validation(self):
        # Test validation on model level (full_clean)
        product = Product(
            name="Laptop",
            description="Laptop potente",
            price=Decimal("0.00"),
            stock=10,
            category=self.category
        )
        with self.assertRaises(ValidationError):
            product.full_clean()

        product.price = Decimal("-10.50")
        with self.assertRaises(ValidationError):
            product.full_clean()


class CatalogViewsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        # Creamos un usuario staff para probar la gestión CRUD
        self.user = User.objects.create_user(username="admin_user", password="admin_password", is_staff=True)
        # Creamos un cliente normal para probar el flujo de carrito y compra
        self.client_user = User.objects.create_user(username="client_user", password="client_password", is_staff=False)
        
        self.category = Category.objects.create(name="Electrónica", description="General")
        self.product = Product.objects.create(
            name="Mouse",
            description="Mouse gamer",
            price=Decimal("25.00"),
            stock=5,
            category=self.category
        )

    def test_list_view_redirects_for_anonymous_user(self):
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_list_view_for_authenticated_staff_user(self):
        self.client.login(username="admin_user", password="admin_password")
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalog/product_list.html')
        self.assertContains(response, "Mouse")

    def test_list_view_denied_for_client_user(self):
        """Clientes normales deben ser redirigidos e impedidos de ver la gestión CRUD."""
        self.client.login(username="client_user", password="client_password")
        response = self.client.get(reverse('product_list'))
        # Debe redirigir al catálogo de clientes
        self.assertRedirects(response, reverse('customer_catalog'))

    def test_create_product_success(self):
        self.client.login(username="admin_user", password="admin_password")
        response = self.client.post(reverse('product_create'), {
            'name': 'Teclado',
            'description': 'Teclado mecánico',
            'price': '45.00',
            'stock': 12,
            'category': self.category.id
        })
        self.assertRedirects(response, reverse('product_list'))
        self.assertTrue(Product.objects.filter(name="Teclado").exists())

    def test_create_product_invalid_price(self):
        self.client.login(username="admin_user", password="admin_password")
        response = self.client.post(reverse('product_create'), {
            'name': 'Teclado Invalido',
            'description': 'Teclado mecánico',
            'price': '0.00',  # Invalid price
            'stock': 12,
            'category': self.category.id
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Product.objects.filter(name="Teclado Invalido").exists())

    def test_edit_product_success(self):
        self.client.login(username="admin_user", password="admin_password")
        response = self.client.post(reverse('product_edit', args=[self.product.id]), {
            'name': 'Mouse Editado',
            'description': 'Mouse gamer premium',
            'price': '30.00',
            'stock': 4,
            'category': self.category.id
        })
        self.assertRedirects(response, reverse('product_list'))
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, 'Mouse Editado')
        self.assertEqual(self.product.price, Decimal('30.00'))

    def test_delete_product_success(self):
        self.client.login(username="admin_user", password="admin_password")
        response = self.client.post(reverse('product_delete', args=[self.product.id]))
        self.assertRedirects(response, reverse('product_list'))
        self.assertFalse(Product.objects.filter(id=self.product.id).exists())


class CustomerCartAndCheckoutTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.client_user = User.objects.create_user(username="client", password="password")
        self.category = Category.objects.create(name="Componentes")
        self.product = Product.objects.create(
            name="Memoria RAM 16GB",
            description="DDR4 3200MHz",
            price=Decimal("75.00"),
            stock=10,
            category=self.category
        )
        self.client.login(username="client", password="password")

    def test_customer_catalog_view(self):
        response = self.client.get(reverse('customer_catalog'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalog/customer_catalog.html')
        self.assertContains(response, "Memoria RAM 16GB")

    def test_product_detail_view(self):
        response = self.client.get(reverse('product_detail', args=[self.product.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalog/product_detail.html')
        self.assertContains(response, "DDR4 3200MHz")

    def test_cart_operations(self):
        # 1. Agregar al carrito
        response = self.client.post(reverse('cart_add', args=[self.product.id]), {'quantity': 2})
        self.assertRedirects(response, reverse('cart_detail'))
        
        # Verificar estado del carrito en la sesión
        session = self.client.session
        self.assertIn('cart', session)
        self.assertIn(str(self.product.id), session['cart'])
        self.assertEqual(session['cart'][str(self.product.id)]['quantity'], 2)

        # 2. Actualizar cantidad
        response = self.client.post(reverse('cart_update', args=[self.product.id]), {'quantity': 5})
        self.assertRedirects(response, reverse('cart_detail'))
        session = self.client.session
        self.assertEqual(session['cart'][str(self.product.id)]['quantity'], 5)

        # 3. Remover del carrito
        response = self.client.post(reverse('cart_remove', args=[self.product.id]))
        self.assertRedirects(response, reverse('cart_detail'))
        session = self.client.session
        self.assertNotIn(str(self.product.id), session['cart'])

    def test_cart_operations_validation(self):
        # Intentar agregar más cantidad que el stock disponible (stock = 10)
        response = self.client.post(reverse('cart_add', args=[self.product.id]), {'quantity': 15})
        self.assertRedirects(response, reverse('cart_detail'))
        # No debió agregarse al carrito
        session = self.client.session
        self.assertNotIn(str(self.product.id), session['cart'])

    def test_checkout_success_reduces_stock_and_records_order(self):
        # Agregar al carrito
        self.client.post(reverse('cart_add', args=[self.product.id]), {'quantity': 3})
        
        # Realizar checkout
        response = self.client.post(reverse('checkout'))
        
        # Debe redirigir al checkout success de la orden creada
        orders = Order.objects.filter(user=self.client_user)
        self.assertEqual(orders.count(), 1)
        order = orders.first()
        self.assertRedirects(response, reverse('checkout_success', args=[order.id]))
        
        # Verificar totales de la orden
        self.assertEqual(order.total, Decimal("225.00"))
        
        # Verificar que se crearon los ítems de pedido
        self.assertEqual(order.items.count(), 1)
        order_item = order.items.first()
        self.assertEqual(order_item.product, self.product)
        self.assertEqual(order_item.quantity, 3)
        
        # Verificar reducción de stock (original: 10, comprado: 3, final: 7)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 7)
        
        # El carrito en la sesión debe estar vacío
        session = self.client.session
        self.assertEqual(session.get('cart'), {})
