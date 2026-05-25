"""
EXPORTACIÓN DE INFORMES
────────────────────────
Propósito: Exportar DataFrames a Excel (openpyxl) y PDF (reportlab).
Soporta múltiples hojas en Excel y formato profesional en PDF.
"""

import os
import pandas as pd
from config import Config


def exportar_excel(dataframes, nombres_hojas, filename="reporte.xlsx"):
    """
    Exporta múltiples DataFrames a un archivo Excel con formato.
    
    Args:
        dataframes: lista de DataFrames
        nombres_hojas: lista de nombres para cada hoja
        filename: nombre del archivo
    
    Returns: ruta completa del archivo generado
    """
    ruta = os.path.join(Config.EXPORT_DIR, filename)

    with pd.ExcelWriter(ruta, engine="openpyxl") as writer:
        for df, hoja in zip(dataframes, nombres_hojas):
            df.to_excel(writer, sheet_name=hoja, index=False)
            hoja_excel = writer.sheets[hoja]
            # Auto-ajustar ancho de columnas
            for col_idx, col in enumerate(df.columns, 1):
                max_len = max(
                    df[col].astype(str).map(len).max() if not df.empty else 0,
                    len(str(col))
                ) + 2
                hoja_excel.column_dimensions[
                    chr(64 + col_idx) if col_idx <= 26 else "A"
                ].width = min(max_len, 40)

    return ruta


def exportar_pdf(titulo, tablas_data, filename="reporte.pdf"):
    """
    Genera un PDF con reportlab con tablas formateadas.
    
    Args:
        titulo: título del reporte
        tablas_data: lista de tuplas (subtitulo, lista_de_columnas, lista_de_filas)
        filename: nombre del archivo
    """
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    )
    from reportlab.lib.units import cm

    ruta = os.path.join(Config.EXPORT_DIR, filename)
    doc = SimpleDocTemplate(ruta, pagesize=landscape(A4))
    estilos = getSampleStyleSheet()
    elementos = []

    # Título principal
    titulo_estilo = ParagraphStyle(
        "TituloReporte", parent=estilos["Title"],
        fontSize=20, spaceAfter=20, textColor=colors.HexColor("#1a1a2e")
    )
    elementos.append(Paragraph(titulo, titulo_estilo))
    elementos.append(Spacer(1, 0.5 * cm))

    for subtitulo, columnas, filas in tablas_data:
        if not filas:
            continue

        # Subtítulo
        sub_estilo = ParagraphStyle(
            "Subtitulo", parent=estilos["Heading2"],
            fontSize=14, spaceAfter=10, textColor=colors.HexColor("#16213e")
        )
        elementos.append(Paragraph(subtitulo, sub_estilo))

        # Tabla
        data = [list(columnas)] + [list(f) for f in filas]
        tabla = Table(data, repeatRows=1)
        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f3460")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("TOPPADDING", (0, 0), (-1, 0), 8),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#e8e8e8")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
            ("FONTSIZE", (0, 1), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f5f5")]),
        ]))
        elementos.append(tabla)
        elementos.append(Spacer(1, 0.5 * cm))

    doc.build(elementos)
    return ruta
