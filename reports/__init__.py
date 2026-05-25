"""
REPORTES DE VENTAS
───────────────────
Propósito: Generar análisis de ventas usando Pandas.
Cada función recibe datos crudos y retorna DataFrames procesados
listos para visualización o exportación.
"""

import pandas as pd


def reporte_ventas_general(ventas_lista):
    """
    Reporte general de ventas:
    - Total de ingresos
    - Promedio por venta
    - Cantidad de transacciones
    - DataFrame con todas las ventas
    """
    df = pd.DataFrame(ventas_lista)
    if df.empty:
        return {
            "total_ingresos": 0,
            "promedio_venta": 0,
            "num_transacciones": 0,
            "df": df,
        }
    return {
        "total_ingresos": round(df["total"].sum(), 2),
        "promedio_venta": round(df["total"].mean(), 2),
        "num_transacciones": len(df),
        "df": df,
    }


def reporte_ventas_por_dia(ventas_lista):
    """
    Agrupa ventas por día (fecha) para ver tendencias diarias.
    """
    df = pd.DataFrame(ventas_lista)
    if df.empty:
        return pd.DataFrame()
    df["fecha"] = pd.to_datetime(df["fecha"])
    agrupado = df.groupby(df["fecha"].dt.date).agg(
        ingresos=("total", "sum"),
        transacciones=("id_venta", "count"),
    ).reset_index()
    agrupado.columns = ["fecha", "ingresos", "transacciones"]
    return agrupado.sort_values("fecha")


def reporte_ventas_por_categoria(ventas_lista):
    """
    Agrupa ingresos por categoría de producto.
    """
    df = pd.DataFrame(ventas_lista)
    if df.empty:
        return pd.DataFrame()
    agrupado = df.groupby("categoria").agg(
        ingresos=("total", "sum"),
        unidades=("cantidad", "sum"),
    ).reset_index()
    return agrupado.sort_values("ingresos", ascending=False)
