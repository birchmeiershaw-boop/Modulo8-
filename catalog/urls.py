from django.urls import path
from . import views

urlpatterns = [
    # Catálogo público / clientes
    path('', views.customer_catalog, name='customer_catalog'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    
    # Gestión administrativa (solo Staff)
    path('manage/', views.product_list, name='product_list'),
    path('create/', views.product_create, name='product_create'),
    path('edit/<int:pk>/', views.product_edit, name='product_edit'),
    path('delete/<int:pk>/', views.product_delete, name='product_delete'),
    
    # Carrito de compras
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/update/<int:product_id>/', views.cart_update, name='cart_update'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    
    # Pago (Checkout)
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/success/<int:pk>/', views.checkout_success, name='checkout_success'),
]
