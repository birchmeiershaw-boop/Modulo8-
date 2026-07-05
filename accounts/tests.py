from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

class AuthenticationTests(TestCase):
    def setUp(self):
        # Create a test user for testing login and protected views
        self.username = 'test_user'
        self.password = 'TestPassword123'
        self.email = 'test_user@example.com'
        self.user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password
        )
        self.home_url = reverse('home')
        self.login_url = reverse('login')
        self.register_url = reverse('register')
        self.dashboard_url = reverse('dashboard')
        self.logout_url = reverse('logout')

    def test_home_page_accessible(self):
        """La página de inicio debe cargar correctamente."""
        response = self.client.get(self.home_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')

    def test_login_page_accessible(self):
        """La página de login debe cargar correctamente."""
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')

    def test_register_page_accessible(self):
        """La página de registro debe cargar correctamente."""
        response = self.client.get(self.register_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_registration_flow(self):
        """El registro de un nuevo usuario debe ser exitoso."""
        register_data = {
            'username': 'new_user',
            'email': 'new_user@example.com',
            'password': 'NewPassword123!',
            'password_confirm': 'NewPassword123!',
        }
        # In CustomUserCreationForm, the standard UserCreationForm validation is used.
        # Let's post the form data. CustomUserCreationForm fields are 'username', 'email', 'password1', 'password2'
        # based on standard UserCreationForm inheritance in Django.
        # Let's inspect the fields from UserCreationForm. It uses 'password1' and 'password2' for passwords.
        # Let's pass the correct keys.
        post_data = {
            'username': 'new_user',
            'email': 'new_user@example.com',
            'password1': 'NewPassword123!',
            'password2': 'NewPassword123!',
        }
        response = self.client.post(self.register_url, post_data)
        # Should redirect to login page
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, self.login_url)
        # Check that user exists in database
        self.assertTrue(User.objects.filter(username='new_user').exists())

    def test_successful_login(self):
        """El login debe funcionar con credenciales válidas."""
        login_data = {
            'username': self.username,
            'password': self.password
        }
        response = self.client.post(self.login_url, login_data)
        # Should redirect to dashboard
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, self.dashboard_url)
        # Check if session has user authenticated
        self.assertIn('_auth_user_id', self.client.session)

    def test_failed_login(self):
        """El login debe fallar y volver a mostrar el formulario con credenciales incorrectas."""
        login_data = {
            'username': self.username,
            'password': 'WrongPassword'
        }
        response = self.client.post(self.login_url, login_data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')
        # Check that user is NOT logged in
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_dashboard_is_protected(self):
        """El dashboard debe estar protegido para usuarios no autenticados."""
        response = self.client.get(self.dashboard_url)
        # Should redirect to login page
        self.assertEqual(response.status_code, 302)
        # The redirection URL contains '?next=/dashboard/'
        expected_redirect = f"{self.login_url}?next={self.dashboard_url}"
        self.assertRedirects(response, expected_redirect)

    def test_dashboard_accessible_when_authenticated(self):
        """El dashboard debe ser accesible cuando el usuario está autenticado."""
        self.client.login(username=self.username, password=self.password)
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')
        # Check user context data
        self.assertContains(response, self.username)

    def test_logout_flow(self):
        """El cierre de sesión debe desautenticar al usuario y redirigirlo a la página de inicio."""
        self.client.login(username=self.username, password=self.password)
        self.assertIn('_auth_user_id', self.client.session)
        
        response = self.client.get(self.logout_url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, self.home_url)
        self.assertNotIn('_auth_user_id', self.client.session)
