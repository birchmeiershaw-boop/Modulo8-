# Módulo 8: Entrega Final de Portafolio - E-Commerce Completo

Este repositorio contiene la solución definitiva e integrada para el **Módulo 8 - Entrega final de portafolio**. Se ha consolidado el sistema de e-commerce completo, conectando de forma estable y nativa el catálogo, un sistema de carrito de compras basado en sesiones, el flujo de confirmación de pedido con persistencia relacional en base de datos, y una vista administrativa protegida (CRUD) reservada exclusivamente para administradores.

El diseño del frontend mantiene una estética oscura premium, responsiva y con efectos de *glassmorphism* (efecto de vidrio esmerilado).

---

## 🔗 Repositorio GitHub y Autor
* **URL del Repositorio**: [https://github.com/birchmeiershaw-boop/Modulo8-](https://github.com/birchmeiershaw-boop/Modulo8-)
* **Autor/a**: birchmeiershaw-boop (birchmeier.shaw@gmail.com)

---

## 🛠️ Características Técnicas del Sistema

### 1. Autenticación y Control de Acceso por Roles
* **Cliente**: Puede registrarse, iniciar sesión, navegar por el catálogo comercial, ver detalles de productos, operar el carrito y confirmar compras.
* **Administrador**: Posee acceso completo a `/admin/` y al área de gestión de productos (`/products/manage/`) para realizar operaciones CRUD completas.
* **Seguridad de Rutas**: Las vistas de edición, creación y borrado (`/products/create/`, `/products/edit/...`, `/products/delete/...`) están protegidas con verificaciones que redirigen automáticamente a los usuarios normales (clientes) al catálogo general si intentan vulnerar los accesos directos por URL.

### 2. Catálogo y Persistencia de Productos
* Los productos y categorías se consumen de forma interactiva y segura mediante el ORM de Django con la base de datos local SQLite.
* Catálogo comercial interactivo para clientes con buscador y filtros de categorías.

### 3. Carrito y Confirmación de Pedidos (Flujo Completo)
* **Carrito de Compras (Sesión)**:
  * Permite añadir productos desde el catálogo o desde el detalle de cada ítem.
  * Modificación de cantidades e importes recalculados en tiempo real (subtotales y total del pedido).
  * Eliminación selectiva de productos del carrito.
  * Badge interactivo en la barra de navegación que muestra la cantidad de ítems cargados en todo momento.
* **Confirmación de Compra (Checkout)**:
  * Registro de la compra asociando el pedido (`Order`) y sus ítems detallados (`OrderItem`) al usuario cliente autenticado.
  * **Control de Inventario**: Validación de stock disponible antes de confirmar la compra. Al realizar el pedido con éxito, las unidades se descuentan del stock real del producto en la base de datos.
  * Registro histórico de compras en la base de datos (con nombres de productos y precios en el momento de la compra para evitar inconsistencias futuras si se edita un producto).

### 4. Panel de Control del Usuario (Dashboard Real)
* El Dashboard del cliente muestra ahora de forma interactiva su **Historial de Pedidos Realizados**, listando las compras previas, sus montos totales y la fecha del pedido.

### 5. Validaciones y Mensajes de Retroalimentación
* Validaciones completas en formularios y operaciones de carrito.
* Notificaciones interactivas flotantes (Django Messages) con temporizador automático de desaparición tras 5 segundos.

---

## 🧭 Estructura de Rutas Principales

| Ruta | Vista Django | Propósito | Nivel de Acceso |
| :--- | :--- | :--- | :--- |
| `/` | `accounts.views.home` | Página de aterrizaje del e-commerce. | Público |
| `/login/` | `accounts.views.login_view` | Inicio de sesión seguro. | Público |
| `/logout/` | `accounts.views.logout_view` | Cierre de sesión. | Público |
| `/register/` | `accounts.views.register_view` | Registro de nuevos usuarios clientes. | Público |
| `/dashboard/` | `accounts.views.protected_dashboard` | Panel de control (con historial de pedidos reales y stock). | Cliente / Admin |
| `/products/` | `catalog.views.customer_catalog` | **[Catálogo]** Galería comercial para clientes con buscador y filtros. | Cliente / Admin |
| `/products/product/<id>/` | `catalog.views.product_detail` | **[Detalle]** Visualización detallada de un producto y su stock. | Cliente / Admin |
| `/products/cart/` | `catalog.views.cart_detail` | **[Carrito]** Listado de ítems seleccionados y edición de cantidades. | Cliente / Admin |
| `/products/checkout/` | `catalog.views.checkout` | **[Checkout]** Formulario de resumen de compra y confirmación. | Cliente / Admin |
| `/products/checkout/success/<id>/` | `catalog.views.checkout_success` | **[Éxito]** Pantalla con detalles de la orden completada con éxito. | Cliente / Admin |
| `/products/manage/` | `catalog.views.product_list` | **[CRUD]** Tabla de administración y existencias del catálogo. | **Solo Administrador** |
| `/products/create/` | `catalog.views.product_create` | **[CRUD]** Formulario de creación de productos. | **Solo Administrador** |
| `/products/edit/<id>/` | `catalog.views.product_edit` | **[CRUD]** Formulario de edición de un producto. | **Solo Administrador** |
| `/products/delete/<id>/` | `catalog.views.product_delete` | **[CRUD]** Confirmación de eliminación de un producto. | **Solo Administrador** |
| `/admin/` | Panel nativo de Django | Gestión administrativa del framework. | **Solo Superusuario** |

---

## 🛠️ Instrucciones de Ejecución

Sigue estos pasos en tu consola de terminal o PowerShell:

### 1. Ubicar el directorio
Asegúrate de encontrarte en la carpeta del Módulo 8:
```bash
cd "modulo8"
```

### 2. Crear y activar el entorno virtual
En Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```
En Linux / macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Aplicar migraciones y datos semilla
Esto actualizará la base de datos con los nuevos modelos de pedidos y aplicará los datos iniciales de categorías y productos de prueba:
```bash
python manage.py migrate
```

### 5. Ejecutar el servidor local
```bash
python manage.py runserver
```
Ingresa desde el navegador web a: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

### 6. Ejecutar pruebas unitarias automatizadas
Se cuenta con una suite completa de **24 pruebas unitarias** que comprueban la autenticación, CRUD, validaciones de stock, adición/remoción/edición del carrito y el flujo de checkout:
```bash
python manage.py test
```

---

## 🔑 Credenciales de Prueba Pre-configuradas

* **Administrador (Gestión & Django Admin)**:
  * **Usuario**: `admin`
  * **Contraseña**: `admin123`
* **Cliente de Prueba (Catálogo, Carrito & Compras)**:
  * **Usuario**: `usuario_prueba`
  * **Contraseña**: `Prueba12345`
