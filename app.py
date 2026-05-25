import os
import json
from datetime import datetime
import pandas as pd
import numpy as np
from flask import Flask, render_template, request, send_file, redirect, url_for, flash, jsonify
from flask.json.provider import DefaultJSONProvider

from config import Config
from database.connection import close_db


class CustomJSONProvider(DefaultJSONProvider):
    """Serializa tipos numpy a JSON correctamente."""
    def default(self, obj):
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, (np.ndarray,)):
            return obj.tolist()
        return super().default(obj)
from database.queries import (
    obtener_ventas_completas,
    obtener_clientes,
    obtener_productos,
    obtener_top_productos,
    obtener_ventas_por_ciudad,
    obtener_metodo_pago_analisis,
    obtener_ingresos_totales,
    obtener_ventas_por_periodo,
)
from reports import (
    reporte_ventas_general,
    reporte_ventas_por_dia,
    reporte_ventas_por_categoria,
)
from reports.clientes import reporte_clientes_ciudad, reporte_top_clientes
from reports.productos import reporte_productos_categoria, reporte_rentabilidad_productos
from reports.exportador import exportar_excel, exportar_pdf
from api.routes import api_bp

app = Flask(__name__)
app.json = CustomJSONProvider(app)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY

app.register_blueprint(api_bp)

# ─── Cerrar conexión MongoDB al finalizar petición ───
app.teardown_appcontext(close_db)


# ──────────────────── RUTAS PRINCIPALES ────────────────────

@app.route("/")
def index():
    """Dashboard principal con KPIs y gráficos."""
    return render_template("index.html")


@app.route("/reportes/ventas")
def reporte_ventas():
    return render_template("reportes/ventas.html")


@app.route("/reportes/clientes")
def reporte_clientes():
    return render_template("reportes/clientes.html")


@app.route("/reportes/productos")
def reporte_productos():
    return render_template("reportes/productos.html")


# ──────────────────── GENERAR INFORMES ────────────────────

@app.route("/informes/generar", methods=["GET", "POST"])
def generar_informe():
    """Genera informes personalizados con filtros."""
    if request.method == "POST":
        tipo_reporte = request.form.get("tipo_reporte")
        formato = request.form.get("formato", "excel")
        fecha_inicio_str = request.form.get("fecha_inicio")
        fecha_fin_str = request.form.get("fecha_fin")

        fecha_inicio = None
        fecha_fin = None
        if fecha_inicio_str:
            fecha_inicio = datetime.fromisoformat(fecha_inicio_str)
        if fecha_fin_str:
            fecha_fin = datetime.fromisoformat(fecha_fin_str)

        ventas = obtener_ventas_por_periodo(fecha_inicio, fecha_fin)
        clientes = obtener_clientes()
        productos = obtener_productos()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"informe_{tipo_reporte}_{timestamp}"

        if formato == "excel":
            dataframes = []
            nombres_hojas = []

            if tipo_reporte in ("ventas", "completo"):
                df = pd.DataFrame(ventas)
                if not df.empty:
                    cols = ["id_venta", "fecha", "cliente", "ciudad",
                            "producto", "categoria", "cantidad", "total", "metodo_pago"]
                    dataframes.append(df[cols])
                    nombres_hojas.append("Ventas")

            if tipo_reporte in ("clientes", "completo"):
                df_clientes = pd.DataFrame(clientes)
                if not df_clientes.empty:
                    dataframes.append(df_clientes)
                    nombres_hojas.append("Clientes")

            if tipo_reporte in ("productos", "completo"):
                df_productos = pd.DataFrame(productos)
                if not df_productos.empty():
                    dataframes.append(df_productos)
                    nombres_hojas.append("Productos")

            if dataframes:
                ruta = exportar_excel(dataframes, nombres_hojas, f"{filename}.xlsx")
                flash(f"Informe exportado: {filename}.xlsx", "success")
                return send_file(ruta, as_attachment=True)

        elif formato == "pdf":
            tablas = []

            if tipo_reporte in ("ventas", "completo") and ventas:
                cols = ["ID", "Fecha", "Cliente", "Ciudad", "Producto",
                        "Cant.", "Total", "Pago"]
                filas = [
                    (v["id_venta"], v["fecha"].strftime("%d/%m/%Y"),
                     v["cliente"], v["ciudad"], v["producto"],
                     v["cantidad"], f"${v['total']:,.0f}", v["metodo_pago"])
                    for v in ventas[:50]
                ]
                tablas.append(("Ventas", cols, filas))

            if tipo_reporte in ("clientes", "completo") and clientes:
                cols = ["ID", "Nombre", "Ciudad", "Registro"]
                filas = [
                    (c["_id"], c["nombre"], c["ciudad"],
                     c["fecha_registro"].strftime("%d/%m/%Y"))
                    for c in clientes
                ]
                tablas.append(("Clientes", cols, filas))

            if tipo_reporte in ("productos", "completo") and productos:
                cols = ["ID", "Nombre", "Categoría", "Precio"]
                filas = [
                    (p["_id"], p["nombre"], p["categoria"], f"${p['precio']:,.0f}")
                    for p in productos
                ]
                tablas.append(("Productos", cols, filas))

            if tablas:
                titulo = f"Informe de {tipo_reporte.capitalize()}"
                ruta = exportar_pdf(titulo, tablas, f"{filename}.pdf")
                flash(f"Informe exportado: {filename}.pdf", "success")
                return send_file(ruta, as_attachment=True)

        flash("No hay datos para el informe solicitado.", "warning")
        return redirect(url_for("generar_informe"))

    return render_template("informes/generar.html")


# ──────────────────── EXPORTACIÓN RÁPIDA ────────────────────

@app.route("/exportar/<tipo>")
def exportar(tipo):
    """Exportación rápida con un clic."""
    ventas = obtener_ventas_completas()
    clientes = obtener_clientes()
    productos = obtener_productos()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if tipo == "ventas":
        df = pd.DataFrame(ventas)
        if df.empty:
            flash("No hay datos de ventas.", "warning")
            return redirect(url_for("index"))
        cols = ["id_venta", "fecha", "cliente", "ciudad",
                "producto", "categoria", "cantidad", "total", "metodo_pago"]
        ruta = exportar_excel(
            [df[cols]], ["Ventas"], f"ventas_{timestamp}.xlsx"
        )
        return send_file(ruta, as_attachment=True)

    elif tipo == "clientes":
        df = pd.DataFrame(clientes)
        if df.empty:
            flash("No hay datos de clientes.", "warning")
            return redirect(url_for("index"))
        ruta = exportar_excel([df], ["Clientes"], f"clientes_{timestamp}.xlsx")
        return send_file(ruta, as_attachment=True)

    elif tipo == "productos":
        df = pd.DataFrame(productos)
        if df.empty:
            flash("No hay datos de productos.", "warning")
            return redirect(url_for("index"))
        ruta = exportar_excel([df], ["Productos"], f"productos_{timestamp}.xlsx")
        return send_file(ruta, as_attachment=True)

    flash("Tipo de exportación no válido.", "error")
    return redirect(url_for("index"))


# ──────────────────── INICIAR ────────────────────

if __name__ == "__main__":
    os.makedirs(Config.EXPORT_DIR, exist_ok=True)
    app.run(debug=True, port=5000)
