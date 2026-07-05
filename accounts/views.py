from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm

def home(request):
    """Página de inicio pública."""
    return render(request, 'home.html')

def register_view(request):
    """Vista de registro de usuario."""
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'¡Cuenta creada con éxito para {username}! Ahora puedes iniciar sesión.')
            return redirect('login')
        else:
            messages.error(request, 'Error al registrar el usuario. Por favor verifica los datos.')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    """Vista de inicio de sesión."""
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'¡Bienvenido/a de nuevo, {username}!')
                # Check for "next" redirection parameter
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                messages.error(request, 'Nombre de usuario o contraseña incorrectos.')
        else:
            messages.error(request, 'Nombre de usuario o contraseña incorrectos.')
    else:
        form = AuthenticationForm()
        
    # Apply styling classes to the login form fields
    for field_name, field in form.fields.items():
        field.widget.attrs['class'] = 'form-control'
        field.widget.attrs['placeholder'] = f'Ingrese su {field.label.lower()}'
        
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    """Vista de cierre de sesión."""
    if request.user.is_authenticated:
        logout(request)
        messages.info(request, 'Has cerrado sesión correctamente.')
    return redirect('home')

@login_required
def protected_dashboard(request):
    """Vista protegida - Panel de control del usuario."""
    user_info = {
        'username': request.user.username,
        'email': request.user.email,
        'date_joined': request.user.date_joined,
        'last_login': request.user.last_login,
    }
    
    from catalog.models import Order, Product
    
    # Obtener pedidos reales del usuario
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    # Obtener catálogo de productos para mostrar resumen
    products = Product.objects.all()
    
    context = {
        'user_info': user_info,
        'orders': orders,
        'products': products
    }
    return render(request, 'dashboard.html', context)
