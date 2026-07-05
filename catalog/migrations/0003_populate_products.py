from django.db import migrations

def create_default_products(apps, schema_editor):
    Category = apps.get_model('catalog', 'Category')
    Product = apps.get_model('catalog', 'Product')
    
    perifericos, _ = Category.objects.get_or_create(name="Periféricos")
    audio, _ = Category.objects.get_or_create(name="Audio")
    
    Product.objects.get_or_create(
        name="Teclado Mecánico RGB Pro",
        description="Teclado mecánico con interruptores táctiles, retroiluminación RGB personalizable y chasis de aluminio duradero.",
        price=89.99,
        stock=15,
        category=perifericos
    )
    
    Product.objects.get_or_create(
        name="Mouse Inalámbrico Gamer 16K DPI",
        description="Mouse ergonómico para videojuegos con sensor óptico de alta precisión, conexión sin latencia y batería de larga duración.",
        price=59.99,
        stock=8,
        category=perifericos
    )
    
    Product.objects.get_or_create(
        name="Auriculares Hi-Fi Cancelación Ruido",
        description="Auriculares inalámbricos circumaurales con cancelación activa de ruido, sonido de alta resolución y almohadillas de espuma viscoelástica.",
        price=129.99,
        stock=3,
        category=audio
    )

def remove_default_products(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    Product.objects.filter(name__in=[
        "Teclado Mecánico RGB Pro",
        "Mouse Inalámbrico Gamer 16K DPI",
        "Auriculares Hi-Fi Cancelación Ruido"
    ]).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0002_populate_categories'),
    ]

    operations = [
        migrations.RunPython(create_default_products, remove_default_products),
    ]
