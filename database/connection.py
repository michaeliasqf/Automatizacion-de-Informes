"""
CONEXIÓN A MONGODB
───────────────────
Propósito: Establecer y reutilizar la conexión a MongoDB.
Tecnología: PyMongo 4.x

Arquitectura:
  - Usamos un patrón Singleton con flask.g para que la conexión
    se reutilice dentro de una misma petición HTTP.
  - En caso de que la BD no exista, PyMongo la crea automáticamente
    al primer insert, pero aquí ya tenemos la BD "InformacionEmpresas"
    con las colecciones: clientes, productos, ventas.
"""

from pymongo import MongoClient
from flask import g
from config import Config


def get_client():
    """Retorna el cliente MongoDB (singleton por app)."""
    if "mongo_client" not in g:
        g.mongo_client = MongoClient(Config.MONGO_URI)
    return g.mongo_client


def get_db():
    """Retorna la base de datos 'InformacionEmpresas'."""
    client = get_client()
    return client[Config.MONGO_DB]


def close_db(exception=None):
    """Cierra la conexión al finalizar la petición."""
    client = g.pop("mongo_client", None)
    if client:
        client.close()
