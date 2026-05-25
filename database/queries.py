"""
QUERIES MONGODB
────────────────
Propósito: Extraer datos de MongoDB y devolverlos como listas de
diccionarios listos para convertir a DataFrames de Pandas.
Cada función encapsula una consulta específica para los reportes.

Colecciones:
  - clientes: {_id, nombre, ciudad, fecha_registro}
  - productos: {_id, nombre, categoria, precio}
  - ventas: {_id, cliente_id, producto_id, cantidad, fecha, metodo_pago}
"""

from .connection import get_db


def obtener_ventas_completas():
    """
    JOIN virtual entre ventas + clientes + productos.
    Retorna todas las ventas con datos del cliente y producto.
    """
    db = get_db()
    ventas = list(db.ventas.find({}))
    clientes = {c["_id"]: c for c in db.clientes.find({})}
    productos = {p["_id"]: p for p in db.productos.find({})}

    resultado = []
    for v in ventas:
        cl = clientes.get(v["cliente_id"], {})
        pr = productos.get(v["producto_id"], {})
        resultado.append({
            "id_venta": v["_id"],
            "fecha": v["fecha"],
            "cliente_id": v["cliente_id"],
            "cliente": cl.get("nombre", "Desconocido"),
            "ciudad": cl.get("ciudad", "N/A"),
            "producto_id": v["producto_id"],
            "producto": pr.get("nombre", "Desconocido"),
            "categoria": pr.get("categoria", "N/A"),
            "precio_unitario": pr.get("precio", 0),
            "cantidad": v["cantidad"],
            "total": pr.get("precio", 0) * v["cantidad"],
            "metodo_pago": v["metodo_pago"],
        })
    return resultado


def obtener_clientes():
    """Retorna todos los clientes."""
    db = get_db()
    return list(db.clientes.find({}))


def obtener_productos():
    """Retorna todos los productos."""
    db = get_db()
    return list(db.productos.find({}))


def obtener_ventas_por_periodo(fecha_inicio=None, fecha_fin=None):
    """
    Filtra ventas por rango de fechas.
    fecha_inicio y fecha_fin deben ser datetime o strings ISO.
    """
    ventas = obtener_ventas_completas()
    if fecha_inicio:
        ventas = [v for v in ventas if v["fecha"] >= fecha_inicio]
    if fecha_fin:
        ventas = [v for v in ventas if v["fecha"] <= fecha_fin]
    return ventas


def obtener_top_productos(limite=5):
    """Retorna los N productos más vendidos por cantidad total."""
    ventas = obtener_ventas_completas()
    from collections import Counter
    contador = Counter()
    for v in ventas:
        contador[v["producto"]] += v["cantidad"]
    return contador.most_common(limite)


def obtener_ventas_por_ciudad():
    """Agrupa ventas totales por ciudad."""
    ventas = obtener_ventas_completas()
    agrupado = {}
    for v in ventas:
        ciudad = v["ciudad"]
        agrupado[ciudad] = agrupado.get(ciudad, 0) + v["total"]
    return dict(sorted(agrupado.items(), key=lambda x: x[1], reverse=True))


def obtener_metodo_pago_analisis():
    """Cuenta ventas por método de pago."""
    db = get_db()
    pipeline = [
        {"$group": {"_id": "$metodo_pago", "total": {"$sum": "$cantidad"}}}
    ]
    return {r["_id"]: r["total"] for r in db.ventas.aggregate(pipeline)}


def obtener_ingresos_totales():
    """Suma total de ingresos de todas las ventas."""
    ventas = obtener_ventas_completas()
    return sum(v["total"] for v in ventas)
