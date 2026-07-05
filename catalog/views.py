from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import Product, Category, Order, OrderItem
from .forms import ProductForm
from .cart import Cart

# ==========================================
# VISTAS DE ADMINISTRACIÓN DE PRODUCTOS (CRUD)
# ==========================================

@login_required
def product_list(request):
    """Listado de productos con filtros y búsquedas (Vista de Administración, solo Staff)."""
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos para acceder al área de administración de productos.')
        return redirect('customer_catalog')

    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    
    products = Product.objects.all()
    
    if query:
        products = products.filter(name__icontains=query)
    if category_id:
        products = products.filter(category_id=category_id)
        
    categories = Category.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
    }
    return render(request, 'catalog/product_list.html', context)

@login_required
def product_create(request):
    """Creación de un nuevo producto (solo Staff)."""
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos para realizar esta acción.')
        return redirect('customer_catalog')

    # Ensure there's at least one category
    if not Category.objects.exists():
        Category.objects.create(name="Electrónica", description="Productos electrónicos generales")
        Category.objects.create(name="Periféricos", description="Teclados, mouse, etc.")
        Category.objects.create(name="Audio", description="Auriculares, altavoces, etc.")

    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'¡El producto "{product.name}" ha sido creado con éxito!')
            return redirect('product_list')
        else:
            messages.error(request, 'Hubo un error al crear el producto. Por favor, revisa los datos.')
    else:
        form = ProductForm()
        
    return render(request, 'catalog/product_form.html', {
        'form': form,
        'title': 'Crear Producto',
        'is_edit': False
    })

@login_required
def product_edit(request, pk):
    """Edición de un producto existente (solo Staff)."""
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos para realizar esta acción.')
        return redirect('customer_catalog')

    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'¡El producto "{product.name}" ha sido actualizado con éxito!')
            return redirect('product_list')
        else:
            messages.error(request, 'Hubo un error al actualizar el producto. Por favor, revisa los datos.')
    else:
        form = ProductForm(instance=product)
        
    return render(request, 'catalog/product_form.html', {
        'form': form,
        'title': 'Editar Producto',
        'is_edit': True,
        'product': product
    })

@login_required
def product_delete(request, pk):
    """Eliminación de un producto (solo Staff)."""
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos para realizar esta acción.')
        return redirect('customer_catalog')

    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'¡El producto "{product_name}" ha sido eliminado del catálogo!')
        return redirect('product_list')
        
    return render(request, 'catalog/product_confirm_delete.html', {
        'product': product
    })


# ==========================================
# VISTAS DE CLIENTE: CATÁLOGO Y DETALLES
# ==========================================

@login_required
def customer_catalog(request):
    """Catálogo comercial de productos para clientes."""
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    
    products = Product.objects.all()
    
    if query:
        products = products.filter(name__icontains=query)
    if category_id:
        products = products.filter(category_id=category_id)
        
    categories = Category.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
    }
    return render(request, 'catalog/customer_catalog.html', context)

@login_required
def product_detail(request, pk):
    """Vista de detalle de producto para clientes."""
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'catalog/product_detail.html', {'product': product})


# ==========================================
# VISTAS DE CARRITO DE COMPRAS
# ==========================================

@login_required
def cart_detail(request):
    """Ver el detalle de los productos en el carrito."""
    cart = Cart(request)
    return render(request, 'catalog/cart_detail.html', {'cart': cart})

@login_required
@require_POST
def cart_add(request, product_id):
    """Agregar un producto al carrito."""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    
    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        quantity = 1
        
    if quantity <= 0:
        messages.error(request, 'La cantidad debe ser mayor a 0.')
        return redirect('customer_catalog')

    # Validar stock total solicitado
    current_in_cart = cart.cart.get(str(product_id), {}).get('quantity', 0)
    total_requested = current_in_cart + quantity
    
    if total_requested > product.stock:
        messages.error(request, f'No hay suficiente stock. Disponible: {product.stock} unidades (Ya tienes {current_in_cart} en el carrito).')
        return redirect('cart_detail')
        
    override_quantity = request.POST.get('override', 'False') == 'True'
    cart.add(product=product, quantity=quantity, override_quantity=override_quantity)
    messages.success(request, f'¡"{product.name}" agregado al carrito!')
    return redirect('cart_detail')

@login_required
@require_POST
def cart_update(request, product_id):
    """Actualizar cantidad de un producto en el carrito."""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    
    try:
        quantity = int(request.POST.get('quantity'))
    except (ValueError, TypeError):
        messages.error(request, 'Cantidad no válida.')
        return redirect('cart_detail')
        
    if quantity <= 0:
        cart.remove(product)
        messages.success(request, f'¡"{product.name}" removido del carrito!')
        return redirect('cart_detail')
        
    if quantity > product.stock:
        messages.error(request, f'No puedes solicitar {quantity} unidades. Stock disponible: {product.stock}.')
        return redirect('cart_detail')
        
    cart.add(product=product, quantity=quantity, override_quantity=True)
    messages.success(request, 'Cantidad actualizada correctamente.')
    return redirect('cart_detail')

@login_required
@require_POST
def cart_remove(request, product_id):
    """Remover un producto del carrito."""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.success(request, f'¡"{product.name}" removido del carrito!')
    return redirect('cart_detail')


# ==========================================
# VISTAS DE PAGO Y PEDIDO (CHECKOUT)
# ==========================================

@login_required
def checkout(request):
    """Resumen de compra y confirmación de pedido."""
    cart = Cart(request)
    if len(cart) == 0:
        messages.error(request, 'Tu carrito de compras está vacío.')
        return redirect('customer_catalog')
        
    if request.method == 'POST':
        # Validar stock final de todos los artículos en el carrito
        out_of_stock = []
        for item in cart:
            product = item['product']
            if item['quantity'] > product.stock:
                out_of_stock.append(f"{product.name} (Disponible: {product.stock})")
                
        if out_of_stock:
            messages.error(request, f'No es posible completar la compra. Los siguientes productos no cuentan con stock suficiente: {", ".join(out_of_stock)}')
            return redirect('cart_detail')
            
        # Registrar orden
        order = Order.objects.create(
            user=request.user,
            total=cart.get_total_price(),
            is_completed=True
        )
        
        # Registrar ítems y actualizar stock
        for item in cart:
            product = item['product']
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                price=item['price'],
                quantity=item['quantity']
            )
            # Descontar stock
            product.stock -= item['quantity']
            product.save()
            
        # Vaciar carrito de la sesión
        cart.clear()
        messages.success(request, '¡Muchas gracias por tu compra! Tu pedido ha sido confirmado.')
        return redirect('checkout_success', pk=order.id)
        
    return render(request, 'catalog/checkout.html', {'cart': cart})

@login_required
def checkout_success(request, pk):
    """Vista de compra completada con éxito."""
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'catalog/order_success.html', {'order': order})
