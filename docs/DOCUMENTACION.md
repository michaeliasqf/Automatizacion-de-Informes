# Documentación Completa — InformesPro

## Índice

1. [Arquitectura General](#1-arquitectura-general)
2. [Base de Datos (MongoDB)](#2-base-de-datos-mongodb)
3. [Backend (Flask + Python)](#3-backend-flask--python)
4. [Reportes con Pandas](#4-reportes-con-pandas)
5. [API REST](#5-api-rest)
6. [Frontend y Diseño](#6-frontend-y-diseño)
7. [Exportación (Excel/PDF)](#7-exportación-excelpdf)
8. [Flujo de Datos](#8-flujo-de-datos)
9. [Extensibilidad](#9-extensibilidad)

---

## 1. Arquitectura General

```
┌─────────────────────────────────────────────────────────────┐
│                     INFORMESPRO APP                          │
│                                                             │
│  ┌──────────┐    ┌──────────────┐    ┌────────────────┐    │
│  │ Frontend │───▶│ Flask Routes │───▶│ Database Layer │    │
│  │ (HTML/JS) │   │   (app.py)   │    │  (PyMongo)     │───▶│ MongoDB
│  │ Plotly.js │    │  API (JSON)  │    │                │    │
│  └──────────┘    └──────┬───────┘    └────────────────┘    │
│                         │                                   │
│                    ┌────▼───────┐                           │
│                    │ Pandas     │                           │
│                    │ Reports    │                           │
│                    └────┬───────┘                           │
│                         │                                   │
│                    ┌────▼───────┐                           │
│                    │ Exportador │                           │
│                    │ Excel/PDF  │                           │
│                    └────────────┘                           │
└─────────────────────────────────────────────────────────────┘
```

**Decisión técnica:** Elegí Flask en lugar de Django porque el proyecto es
una herramienta de reporting (no un CMS), y Flask nos da flexibilidad
total con mínimo overhead. La comunicación con MongoDB usa PyMongo
directo (no Flask-PyMongo) para tener control fino sobre las queries.

## 2. Base de Datos (MongoDB)

### 2.1 Conexión

Archivo: `database/connection.py`

Usamos `flask.g` para almacenar el cliente MongoDB durante una petición
HTTP, garantizando que se reutilice la misma conexión y se cierre al
finalizar:

```python
def get_db():
    client = get_client()  # Singleton por request
    return client[Config.MONGO_DB]  # "InformacionEmpresas"
```

**Por qué este patrón:** MongoDB es stateful; crear un cliente por
request es caro. `g` asegura una sola conexión por petición sin
necesidad de un pool externo.

### 2.2 Colecciones

| Colección  | Documentos | Campos principales                          |
|------------|-----------|---------------------------------------------|
| `clientes` | 5         | `_id`, `nombre`, `ciudad`, `fecha_registro` |
| `productos`| 5         | `_id`, `nombre`, `categoria`, `precio`      |
| `ventas`   | 8         | `_id`, `cliente_id`, `producto_id`, `cantidad`, `fecha`, `metodo_pago` |

### 2.3 Queries (JOIN virtual)

Archivo: `database/queries.py`

MongoDB no tiene JOINs nativos como SQL. Implementamos el JOIN
**en la aplicación** combinando datos de las 3 colecciones:

```python
def obtener_ventas_completas():
    ventas = list(db.ventas.find({}))
    clientes = {c["_id"]: c for c in db.clientes.find({})}
    productos = {p["_id"]: p for p in db.productos.find({})}
    # Merge manual para crear vista desnormalizada
```

**Por qué no $lookup:** Con datos pequeños (5-8 docs), el merge en
Python es más simple, rápido y fácil de debuggear que un aggregation
pipeline con `$lookup`. Para millones de registros, migraríamos a
aggregation en MongoDB.

Además implementamos funciones específicas:
- `obtener_ventas_por_periodo(fecha_inicio, fecha_fin)` — filtro temporal
- `obtener_top_productos(limite)` — ranking usando `collections.Counter`
- `obtener_ventas_por_ciudad()` — agrupación geográfica
- `obtener_ingresos_totales()` — suma total

## 3. Backend (Flask + Python)

### 3.1 Estructura de rutas

Archivo: `app.py`

| Ruta | Método | Descripción |
|------|--------|-------------|
| `/` | GET | Dashboard principal |
| `/reportes/ventas` | GET | Reporte detallado de ventas |
| `/reportes/clientes` | GET | Reporte de clientes |
| `/reportes/productos` | GET | Reporte de productos |
| `/informes/generar` | GET/POST | Generar informe personalizado |
| `/exportar/<tipo>` | GET | Exportación rápida (ventas/clientes/productos) |

### 3.2 Procesamiento de informes personalizados

La ruta `/informes/generar` (POST):
1. Lee filtros del formulario: tipo_reporte, formato, fechas
2. Obtiene datos de MongoDB (con filtro de fechas si aplica)
3. Para Excel: estructura DataFrames en hojas separadas y exporta
4. Para PDF: estructura tablas con ReportLab y exporta
5. Retorna el archivo con `send_file()` para descarga automática

## 4. Reportes con Pandas

Los reportes están organizados en módulos separados bajo `reports/`.

### 4.1 Ventas (`reports/__init__.py`)

- **reporte_ventas_general()** — KPIs: total ingresos, promedio, transacciones
- **reporte_ventas_por_dia()** — Serie temporal agrupada por fecha
- **reporte_ventas_por_categoria()** — Ingresos por categoría de producto

### 4.2 Clientes (`reports/clientes.py`)

- **reporte_clientes_ciudad()** — Merge clientes + ventas para análisis geográfico
- **reporte_top_clientes()** — Ranking de clientes por gasto total

### 4.3 Productos (`reports/productos.py`)

- **reporte_productos_categoria()** — Estadísticas de productos por categoría
- **reporte_rentabilidad_productos()** — Ingresos, unidades y % participación

### 4.4 Exportador (`reports/exportador.py`)

- **exportar_excel()** — Múltiples DataFrames → .xlsx con formato automático
- **exportar_pdf()** — Tablas con estilo corporativo → .pdf

## 5. API REST

Archivo: `api/routes.py`

Blueprints de Flask para endpoints JSON que alimentan el frontend:

| Endpoint | Respuesta |
|----------|-----------|
| `GET /api/resumen` | KPIs, top productos, ventas por ciudad, métodos de pago |
| `GET /api/ventas` | Todas las ventas con detalles completos |
| `GET /api/tendencias` | Serie temporal de ingresos y transacciones |

**Por qué API separada:** Separar la lógica de datos del frontend
permite que cualquier cliente (Power BI, dashboard mobile, etc.)
consuma los mismos endpoints. Es arquitectura REST pura.

## 6. Frontend y Diseño

### 6.1 Filosofía de diseño

Buscamos un **diseño no-genérico**, tipo dashboard analítico premium.
Inspirado en herramientas como Metabase, Power BI y Bloomberg Terminal.

Paleta:
- Fondo: `#0a0a14` (negro azulado profundo)
- Tarjetas: `#1a1a2e` con bordes `#2a2a45`
- Acento principal: `#7c5cfc` (púrpura)
- Acento secundario: `#00d4aa` (verde mint)
- Texto: `#e8e8f0` sobre `#8a8aa8`

### 6.2 Componentes UI

- **Sidebar colapsable** con animación suave
- **KPI Cards** con indicadores tipo métrica financiera
- **Charts** con Plotly.js: barras, splines, donuts, doble eje Y
- **Data Table** con búsqueda en vivo (sin recargar)
- **Formulario generador** con selectores de tipo y formato visual

### 6.3 Responsive

- Desktop (≥1024px): sidebar expandido, grid 2 columnas
- Tablet (768-1024px): sidebar colapsado, grid 1 columna
- Mobile (<768px): sidebar colapsado, KPI 2 columnas → 1 columna

## 7. Exportación (Excel/PDF)

### 7.1 Excel (OpenPyXL)

- Múltiples hojas por reporte
- Auto-ajuste de ancho de columnas
- Sin fórmulas (datos planos para Power BI)

### 7.2 PDF (ReportLab)

- Formato apaisado (landscape A4) para tablas anchas
- Encabezados con fondo `#0f3460`
- Filas alternadas blanco/gris para legibilidad
- Límite de 50 registros por tabla (rendimiento)

## 8. Flujo de Datos

```
Usuario abre /dashboard
        │
        ▼
fetch(/api/resumen) ──────────────┐
fetch(/api/tendencias) ───────────┤
fetch(/api/ventas) ───────────────┤
        │                         ▼
        │               database/queries.py
        │                 │
        │                 ▼
        │         MongoDB (JOIN virtual)
        │                 │
        ▼                 ▼
Plotly.js grafica     JSON response
  │
  ▼
Dashboard renderizado con KPIs + 4 gráficos + tabla
```

## 9. Extensibilidad

### Añadir un nuevo reporte

1. Crear función en `database/queries.py` (si necesita datos nuevos)
2. Crear función de análisis en `reports/` (Pandas)
3. Añadir endpoint en `api/routes.py` (JSON)
4. Crear template en `templates/reportes/`
5. Añadir ruta en `app.py`
6. Agregar link en `templates/base.html`

### Conectar Power BI

Los endpoints `/api/ventas` y `/api/resumen` devuelven JSON que Power
BI puede consumir directamente vía "Obtener datos → Web".

### Migrar a SQL

Si se necesita migrar de MongoDB a SQL (PostgreSQL/MySQL):
1. Reemplazar `database/queries.py` con consultas SQL
2. Usar `pandas.read_sql()` en lugar de listas de diccionarios
3. El resto de la aplicación (reportes, frontend, API) no cambia

---

*Documentación generada el 24 de mayo de 2026 · InformesPro v1.0*
