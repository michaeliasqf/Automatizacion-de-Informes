import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    MONGO_DB = os.getenv("MONGO_DB", "InformacionEmpresas")
    SECRET_KEY = os.getenv("SECRET_KEY", "clave-segura-para-informes-2026")
    EXPORT_DIR = os.path.join(os.path.dirname(__file__), "exports")

    # Nombres de colecciones
    COL_CLIENTES = "clientes"
    COL_PRODUCTOS = "productos"
    COL_VENTAS = "ventas"
