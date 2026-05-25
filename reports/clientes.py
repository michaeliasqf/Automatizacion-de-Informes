"""
REPORTES DE CLIENTES
─────────────────────
Propósito: Análisis de clientes usando Pandas.
"""

import pandas as pd


def reporte_clientes_ciudad(clientes_lista, ventas_lista):
    """
    Distribución de clientes por ciudad y su aporte en ventas.
    """
    df_clientes = pd.DataFrame(clientes_lista)
    df_ventas = pd.DataFrame(ventas_lista)

    if df_clientes.empty:
        return pd.DataFrame()

    # Ventas por cliente
    ventas_por_cliente = df_ventas.groupby("cliente_id").agg(
        total_gastado=("total", "sum"),
        compras=("id_venta", "count"),
    ).reset_index()

    # Combinar con datos de clientes
    merged = df_clientes.merge(
        ventas_por_cliente,
        left_on="_id",
        right_on="cliente_id",
        how="left"
    ).fillna(0)

    # Agrupar por ciudad
    por_ciudad = merged.groupby("ciudad").agg(
        clientes=("_id", "count"),
        ingresos_totales=("total_gastado", "sum"),
        transacciones=("compras", "sum"),
    ).reset_index()

    return por_ciudad.sort_values("ingresos_totales", ascending=False)


def reporte_top_clientes(ventas_lista, limite=5):
    """
    Top N clientes por volumen de compras.
    """
    df = pd.DataFrame(ventas_lista)
    if df.empty:
        return pd.DataFrame()

    top = df.groupby(["cliente_id", "cliente", "ciudad"]).agg(
        total_gastado=("total", "sum"),
        compras=("id_venta", "count"),
    ).reset_index()

    return top.sort_values("total_gastado", ascending=False).head(limite)
