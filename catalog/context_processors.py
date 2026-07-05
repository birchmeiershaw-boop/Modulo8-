from .cart import Cart

def cart_processor(request):
    """Procesador de contexto para exponer el carrito en todas las plantillas."""
    return {'cart': Cart(request)}
