from django.db import migrations

def create_default_categories(apps, schema_editor):
    Category = apps.get_model('catalog', 'Category')
    Category.objects.get_or_create(name="Electrónica", description="Productos electrónicos generales")
    Category.objects.get_or_create(name="Periféricos", description="Teclados, mouse, periféricos de computadora, etc.")
    Category.objects.get_or_create(name="Audio", description="Auriculares, parlantes y dispositivos de sonido")
    Category.objects.get_or_create(name="Componentes", description="Tarjetas de video, procesadores, memorias RAM, etc.")

def remove_default_categories(apps, schema_editor):
    Category = apps.get_model('catalog', 'Category')
    Category.objects.filter(name__in=["Electrónica", "Periféricos", "Audio", "Componentes"]).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_default_categories, remove_default_categories),
    ]
