"""
API ROUTES
──────────
Propósito: Endpoints REST para datos de la aplicación.
Estos endpoints alimentan los gráficos y tablas del frontend
con datos en formato JSON.
"""

from flask import Blueprint, jsonify
from database import (
    obtener_ventas_completas,
    obtener_clientes,
    obtener_productos,
    obtener_top_productos,
    obtener_ventas_por_ciudad,
    obtener_metodo_pago_analisis,
    obtener_ingresos_totales,
)
from reports import reporte_ventas_general, reporte_ventas_por_dia

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/resumen")
def resumen():
    """Endpoint: KPIs principales del dashboard."""
    ventas = obtener_ventas_completas()
    resumen = reporte_ventas_general(ventas)
    top = obtener_top_productos()
    ventas_ciudad = obtener_ventas_por_ciudad()
    metodos = obtener_metodo_pago_analisis()

    return jsonify({
        "kpis": {
            "total_ingresos": resumen["total_ingresos"],
            "promedio_venta": resumen["promedio_venta"],
            "num_transacciones": resumen["num_transacciones"],
            "total_clientes": len(obtener_clientes()),
            "total_productos": len(obtener_productos()),
        },
        "top_productos": [{"nombre": p[0], "cantidad": p[1]} for p in top],
        "ventas_por_ciudad": [
            {"ciudad": c, "total": t} for c, t in ventas_ciudad.items()
        ],
        "metodos_pago": [
            {"metodo": m, "total": t} for m, t in metodos.items()
        ],
    })


@api_bp.route("/ventas")
def ventas():
    """Endpoint: todas las ventas con detalles."""
    ventas = obtener_ventas_completas()
    return jsonify([{
        "id": v["id_venta"],
        "fecha": v["fecha"].isoformat(),
        "cliente": v["cliente"],
        "ciudad": v["ciudad"],
        "producto": v["producto"],
        "categoria": v["categoria"],
        "cantidad": v["cantidad"],
        "total": v["total"],
        "metodo_pago": v["metodo_pago"],
    } for v in ventas])


@api_bp.route("/tendencias")
def tendencias():
    """Endpoint: tendencias de ventas por día."""
    ventas = obtener_ventas_completas()
    df = reporte_ventas_por_dia(ventas)
    return jsonify({
        "fechas": df["fecha"].astype(str).tolist() if not df.empty else [],
        "ingresos": df["ingresos"].tolist() if not df.empty else [],
        "transacciones": df["transacciones"].tolist() if not df.empty else [],
    })
