"""
REPORTES DE PRODUCTOS
──────────────────────
Propósito: Análisis de productos usando Pandas.
"""

import pandas as pd


def reporte_productos_categoria(productos_lista):
    """
    Conteo y valor total de productos por categoría.
    """
    df = pd.DataFrame(productos_lista)
    if df.empty:
        return pd.DataFrame()

    agrupado = df.groupby("categoria").agg(
        productos=("_id", "count"),
        precio_promedio=("precio", "mean"),
        precio_maximo=("precio", "max"),
        precio_minimo=("precio", "min"),
    ).reset_index()

    return agrupado.sort_values("productos", ascending=False)


def reporte_rentabilidad_productos(ventas_lista):
    """
    Rentabilidad por producto: ingresos generados vs cantidad vendida.
    """
    df = pd.DataFrame(ventas_lista)
    if df.empty:
        return pd.DataFrame()

    agrupado = df.groupby(["producto_id", "producto", "categoria"]).agg(
        ingresos_totales=("total", "sum"),
        unidades_vendidas=("cantidad", "sum"),
        precio_promedio=("precio_unitario", "mean"),
    ).reset_index()

    agrupado["participacion_pct"] = (
        agrupado["ingresos_totales"] / agrupado["ingresos_totales"].sum() * 100
    )

    return agrupado.sort_values("ingresos_totales", ascending=False)
