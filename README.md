# Automatización de Informes — InformesPro

Aplicación web para generación automática de reportes empresariales a partir de datos en MongoDB.

## Stack Tecnológico

| Componente    | Tecnología                      |
|---------------|---------------------------------|
| Backend       | Python 3.14+ · Flask 3.1        |
| Base de Datos | MongoDB 8.2 · PyMongo 4.11      |
| Procesamiento | Pandas 2.2 · NumPy 2.2          |
| Visualización | Plotly 6.0 (interactivo)        |
| Exportación   | OpenPyXL (Excel) · ReportLab (PDF) |
| Frontend      | HTML5 · CSS3 (Grid/Flexbox) · JS |
| API REST      | Flask Blueprints                |

## Instalación

```bash
pip install -r requirements.txt
```

## Configuración

Editar `.env` (o usar defaults):

```
MONGO_URI=mongodb://localhost:27017/
MONGO_DB=InformacionEmpresas
SECRET_KEY=clave-segura-para-informes-2026
```

## Ejecución

```bash
python app.py
# Abrir http://localhost:5000
```

## Estructura del Proyecto

```
├── app.py                  # Entry point · rutas principales
├── config.py               # Configuración centralizada
├── requirements.txt        # Dependencias
├── .env                    # Variables de entorno
│
├── database/
│   ├── connection.py       # Conexión MongoDB (singleton)
│   └── queries.py          # Consultas a colecciones
│
├── reports/
│   ├── __init__.py         # Reportes de ventas (Pandas)
│   ├── clientes.py         # Reportes de clientes
│   ├── productos.py        # Reportes de productos
│   └── exportador.py       # Exportación Excel/PDF
│
├── api/
│   └── routes.py           # Endpoints REST JSON
│
├── templates/
│   ├── base.html           # Layout principal + sidebar
│   ├── index.html          # Dashboard con KPIs y gráficos
│   ├── reportes/
│   │   ├── ventas.html     # Reporte de ventas detallado
│   │   ├── clientes.html   # Reporte de clientes
│   │   └── productos.html  # Reporte de productos
│   └── informes/
│       └── generar.html    # Generación de informes personalizados
│
├── static/
│   ├── css/style.css       # Diseño oscuro premium
│   └── js/main.js          # Sidebar toggle · utilidades
│
├── exports/                # Archivos generados
└── docs/DOCUMENTACION.md   # Documentación completa
```
