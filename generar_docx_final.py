"""
Genera la documentación profesional del proyecto OpenCV Vision Lab en formato DOCX.
Incluye diagramas de arquitectura generados con matplotlib, tablas, colores y formato avanzado.
"""

import io
import os
import textwrap
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm, Emu
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# ── CONFIG ───────────────────────────────────────────────────────────────────
AUTHOR = "Diego Ramos Gonzales"
DATE = "12 de mayo de 2026"
PROJECT_NAME = "OpenCV Vision Lab"
OUTPUT_PATH = r"C:\Users\instructortorre\Desktop\PYTHON_SEN\Documentacion_OpenCV_Vision_Lab.docx"

# Colores del tema oscuro del proyecto
COLORS = {
    "accent": "#00ff88",
    "accent2": "#00d4ff",
    "bg_app": "#060b0f",
    "bg_surface": "#0b1520",
    "border": "#1a3044",
    "text": "#b8cdd8",
    "text_bright": "#e0eef8",
    "danger": "#ff3d5a",
    "warning": "#ffaa00",
}


# ═══════════════════════════════════════════════════════════════════════════════
#  GENERACIÓN DE DIAGRAMAS (matplotlib)
# ═══════════════════════════════════════════════════════════════════════════════

def generate_architecture_diagram():
    """Genera un diagrama de arquitectura del sistema y devuelve bytes PNG."""
    fig, ax = plt.subplots(1, 1, figsize=(10, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    fig.patch.set_facecolor("#0b1520")
    ax.set_facecolor("#0b1520")

    # ── Helper para dibujar cajas con bordes redondeados
    def box(x, y, w, h, color, text, text_color="#e0eef8", fontsize=9, bold=False):
        rect = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.1",
            facecolor=color,
            edgecolor="#1a3044",
            linewidth=1.5,
        )
        ax.add_patch(rect)
        ax.text(
            x + w / 2, y + h / 2, text,
            ha="center", va="center",
            fontsize=fontsize, color=text_color,
            fontweight="bold" if bold else "normal",
            fontfamily="monospace",
        )

    # Fondo del diagrama
    title_text = "OpenCV Vision Lab - Diagrama de Arquitectura"
    ax.text(5, 6.7, title_text, ha="center", va="center", fontsize=13,
            color="#00ff88", fontweight="bold", fontfamily="sans-serif")

    # ── Capa USUARIO ──
    box(3.5, 5.7, 3, 0.6, "#060b0f", "USUARIO\nBrowser localhost:5173", "#4a6678", 8)

    # Flecha hacia abajo
    ax.annotate("", xy=(5, 5.7), xytext=(5, 5.2),
                arrowprops=dict(arrowstyle="->", color="#00ff88", lw=1.5))

    # ── Capa FRONTEND ──
    box(0.8, 3.8, 8.4, 1.3, "#070e15", "", "#e0eef8", 9)
    ax.text(5, 4.9, "REACT FRONTEND (Vite)", ha="center", va="center",
            fontsize=10, color="#00d4ff", fontweight="bold", fontfamily="sans-serif")

    # Componentes frontend
    box(1.2, 3.9, 2.2, 0.6, "#0f1d2a", "Sidebar\n(modos)", "#4a6678", 7)
    box(3.6, 3.9, 2.8, 0.6, "#0f1d2a", "VideoFeed\n(img tag)", "#4a6678", 7)
    box(6.6, 3.9, 2.2, 0.6, "#0f1d2a", "ControlPanel\n(sliders)", "#4a6678", 7)

    # Flecha hacia abajo (WebSocket)
    ax.annotate("", xy=(5, 3.8), xytext=(5, 3.2),
                arrowprops=dict(arrowstyle="->", color="#00ff88", lw=2))
    ax.text(5.3, 3.5, "WebSocket  /  HTTP", fontsize=7, color="#4a6678",
            fontfamily="monospace")

    # ── Capa BACKEND ──
    box(0.8, 1.7, 8.4, 1.4, "#070e15", "", "#e0eef8", 9)
    ax.text(5, 2.9, "PYTHON BACKEND (FastAPI + Uvicorn)", ha="center", va="center",
            fontsize=10, color="#00d4ff", fontweight="bold", fontfamily="sans-serif")

    box(1.2, 1.85, 3.5, 0.55, "#0f1d2a", "/ws/video  (WebSocket)", "#4a6678", 7)
    box(1.2, 1.25, 3.5, 0.55, "#0f1d2a", "/api/upload-overlay (REST)", "#4a6678", 7)
    box(5.0, 1.85, 3.5, 0.55, "#0f1d2a", "processor.py\n21 modos OpenCV", "#4a6678", 7)

    # Flecha hacia abajo (cámara)
    ax.annotate("", xy=(5, 1.7), xytext=(5, 1.0),
                arrowprops=dict(arrowstyle="->", color="#00ff88", lw=1.5))

    # ── Capa CÁMARA ──
    box(3, 0.3, 4, 0.6, "#060b0f", "CÁMARA WEB  (cv2.VideoCapture)", "#00ff88", 9, True)

    # Etiquetas de protocolo
    ax.text(1.5, 4.95, "WebSocket", fontsize=6.5, color="#00ff88",
            fontfamily="monospace", ha="center")
    ax.text(8.0, 4.95, "HTTP POST", fontsize=6.5, color="#ffaa00",
            fontfamily="monospace", ha="center")

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def generate_modes_diagram():
    """Genera un diagrama visual de los modos de procesamiento."""
    modes_by_cat = {
        "BASICO": ["camera", "grayscale"],
        "DETECCION": ["face_detection", "contours", "motion", "color_detection"],
        "DIBUJO": ["draw_shapes", "text_demo"],
        "FILTROS": ["blur", "canny"],
        "ARITMETICA": ["add", "weighted", "subtract", "absdiff"],
        "BITWISE": ["bitwise_and", "bitwise_or", "bitwise_xor", "bitwise_not"],
        "EFECTOS": ["sketch", "cartoon", "template"],
    }
    cat_list = list(modes_by_cat.keys())
    n_cats = len(cat_list)

    fig, axes = plt.subplots(1, n_cats, figsize=(16, 3.5))
    fig.patch.set_facecolor("#0b1520")

    cat_colors = ["#00ff88", "#00d4ff", "#ffaa00", "#ff3d5a",
                   "#a855f7", "#f97316", "#22d3ee"]

    for i, (cat_name, modes) in enumerate(modes_by_cat.items()):
        ax = axes[i]
        ax.set_facecolor("#0b1520")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

        color = cat_colors[i]
        # Título de categoría
        ax.text(0.5, 0.92, cat_name, ha="center", va="center",
                fontsize=8, color=color, fontweight="bold",
                fontfamily="sans-serif", transform=ax.transData)

        for j, mode in enumerate(modes):
            y = 0.78 - j * 0.17
            rect = FancyBboxPatch(
                (0.05, y - 0.06), 0.9, 0.13,
                boxstyle="round,pad=0.02",
                facecolor="#0f1d2a", edgecolor=color, linewidth=0.8,
            )
            ax.add_patch(rect)
            ax.text(0.5, y, mode, ha="center", va="center",
                    fontsize=6, color="#b8cdd8",
                    fontfamily="monospace", transform=ax.transData)

        if i < n_cats - 1:
            ax.axvline(x=1.0, ymin=0.05, ymax=0.95, color="#1a3044",
                       linewidth=1, linestyle="--")

    plt.tight_layout(pad=0.5)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def generate_data_flow_diagram():
    """Genera diagrama de flujo de datos (WebSocket)."""
    fig, ax = plt.subplots(1, 1, figsize=(10, 3.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.5)
    ax.axis("off")
    fig.patch.set_facecolor("#0b1520")
    ax.set_facecolor("#0b1520")

    def box(x, y, w, h, color, text, text_color="#e0eef8", fontsize=8):
        rect = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.08",
            facecolor=color, edgecolor="#1a3044", linewidth=1.2,
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, text,
                ha="center", va="center",
                fontsize=fontsize, color=text_color,
                fontfamily="monospace", fontweight="bold")

    # Frontend
    box(0.5, 1.2, 2.5, 1.2, "#070e15", "FRONTEND\n(React)", "#00d4ff", 9)

    # Backend
    box(7, 1.2, 2.5, 1.2, "#070e15", "BACKEND\n(FastAPI)", "#00d4ff", 9)

    # Flecha Frontend -> Backend (settings)
    ax.annotate("", xy=(7, 2.4), xytext=(3, 2.4),
                arrowprops=dict(arrowstyle="->", color="#ffaa00", lw=2))
    ax.text(5, 2.7, "settings JSON", ha="center", va="center",
            fontsize=7, color="#ffaa00", fontfamily="monospace")
    ax.text(5, 2.45, '{ mode, color, thickness, ... }', ha="center", va="center",
            fontsize=6, color="#4a6678", fontfamily="monospace")

    # Flecha Backend -> Frontend (frames)
    ax.annotate("", xy=(3, 1.2), xytext=(7, 1.2),
                arrowprops=dict(arrowstyle="->", color="#00ff88", lw=2))
    ax.text(5, 0.9, "frames base64 JPEG", ha="center", va="center",
            fontsize=7, color="#00ff88", fontfamily="monospace")
    ax.text(5, 0.65, "30 FPS", ha="center", va="center",
            fontsize=6, color="#4a6678", fontfamily="monospace")

    # Leyenda
    legend_y = 0.1
    ax.text(0.5, legend_y, "Leyenda:", fontsize=7, color="#4a6678",
            fontfamily="sans-serif", fontweight="bold")
    ax.plot([2.5], [legend_y + 0.08], marker="o", color="#ffaa00", markersize=8)
    ax.text(2.8, legend_y - 0.02, "Frontend -> Backend  (settings)", fontsize=6.5,
            color="#4a6678", fontfamily="monospace")
    ax.plot([5.5], [legend_y + 0.08], marker="o", color="#00ff88", markersize=8)
    ax.text(5.8, legend_y - 0.02, "Backend -> Frontend  (video frames)", fontsize=6.5,
            color="#4a6678", fontfamily="monospace")

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


# ═══════════════════════════════════════════════════════════════════════════════
#  FUNCIONES AUXILIARES DOCX
# ═══════════════════════════════════════════════════════════════════════════════

def set_cell_shading(cell, color_hex):
    """Aplica color de fondo a una celda de tabla."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)


def set_paragraph_spacing(paragraph, before=0, after=0):
    """Ajusta espaciado antes/después de un párrafo."""
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)


def add_styled_heading(doc, text, level=1):
    """Añade un heading con color personalizado."""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0, 212, 255) if level == 1 else RGBColor(0, 255, 136)
    set_paragraph_spacing(h, before=18 if level == 1 else 14, after=6)
    return h


def add_para(doc, text, bold=False, italic=False, size=11, color="#b8cdd8",
             align=None, spacing_after=6, font_name="Calibri"):
    """Añade un párrafo con estilo personalizado."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(*hex_to_rgb(color))
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font_name
    if align:
        p.alignment = align
    set_paragraph_spacing(p, after=spacing_after)
    return p


def hex_to_rgb(hex_color):
    """Convierte #RRGGBB a tupla (R, G, B)."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def add_bullet(doc, text, level=0, color="#b8cdd8", size=10.5):
    """Añade un elemento de lista."""
    p = doc.add_paragraph(style="List Bullet")
    p.clear()
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(*hex_to_rgb(color))
    run.font.name = "Calibri"
    if level > 0:
        p.paragraph_format.left_indent = Cm(1.5 * level)
    set_paragraph_spacing(p, after=2)
    return p


def add_table_row(table, cells_data, header=False):
    """Añade una fila a la tabla con formato."""
    row = table.add_row()
    for i, text in enumerate(cells_data):
        cell = row.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(str(text))
        run.font.size = Pt(9) if not header else Pt(9.5)
        run.font.name = "Calibri"
        if header:
            run.font.bold = True
            run.font.color.rgb = RGBColor(*hex_to_rgb("#060b0f"))
            set_cell_shading(cell, "#00ff88")
        else:
            run.font.color.rgb = RGBColor(*hex_to_rgb("#b8cdd8"))
            set_cell_shading(cell, "#0b1520" if i % 2 == 0 else "#0f1d2a")
    return row


def create_table(doc, headers, rows, col_widths=None):
    """Crea una tabla formateada con el tema oscuro."""
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    # Header
    add_table_row(table, headers, header=True)

    # Data rows
    for row_data in rows:
        add_table_row(table, row_data)

    # Aplicar anchos
    if col_widths:
        for row in table.rows:
            for i, width in enumerate(col_widths):
                row.cells[i].width = Cm(width)

    return table


def add_image_from_bytes(doc, img_bytes, width=Inches(5.5), caption=None):
    """Inserta una imagen desde bytes en el documento."""
    stream = io.BytesIO(img_bytes)
    p = doc.add_paragraph()
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    run = p.add_run()
    run.add_picture(stream, width=width)
    set_paragraph_spacing(p, after=2)

    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        r = cap.add_run(caption)
        r.font.size = Pt(8.5)
        r.font.italic = True
        r.font.color.rgb = RGBColor(*hex_to_rgb("#4a6678"))
        r.font.name = "Calibri"
        set_paragraph_spacing(cap, after=10)


# ═══════════════════════════════════════════════════════════════════════════════
#  CONSTRUCCIÓN DEL DOCUMENTO
# ═══════════════════════════════════════════════════════════════════════════════

def build_document():
    doc = Document()

    # ── Configurar márgenes ──
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # ── Estilos base ──
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    style.font.color.rgb = RGBColor(*hex_to_rgb("#b8cdd8"))
    style.paragraph_format.line_spacing = WD_LINE_SPACING.ONE_POINT_FIVE

    # Cambiar fondo de página (no es directamente posible en DOCX,
    # pero podemos usar un color de fondo de sección)
    sectPr = doc.sections[0]._sectPr
    bg = parse_xml(f'<w:pgBdr {nsdecls("w")}>'
                    f'<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
                    f'</w:pgBdr>')

    # ══════════════════════════════════════════════════════════════════════════
    #  PORTADA
    # ══════════════════════════════════════════════════════════════════════════

    # Espaciado superior
    for _ in range(4):
        doc.add_paragraph()

    # Línea decorativa
    line_p = doc.add_paragraph()
    line_p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = line_p.add_run("━" * 50)
    r.font.color.rgb = RGBColor(*hex_to_rgb("#00ff88"))
    r.font.size = Pt(10)
    set_paragraph_spacing(line_p, after=12)

    # Título principal
    title_p = doc.add_paragraph()
    title_p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = title_p.add_run("OpenCV Vision Lab")
    r.font.size = Pt(36)
    r.font.bold = True
    r.font.color.rgb = RGBColor(*hex_to_rgb("#00ff88"))
    r.font.name = "Calibri"
    set_paragraph_spacing(title_p, after=4)

    # Subtítulo
    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = sub_p.add_run("Sistema de Visión Computacional en Tiempo Real")
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor(*hex_to_rgb("#00d4ff"))
    r.font.name = "Calibri"
    set_paragraph_spacing(sub_p, after=6)

    # Descripción
    desc_p = doc.add_paragraph()
    desc_p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = desc_p.add_run("React + FastAPI + OpenCV + WebSocket")
    r.font.size = Pt(12)
    r.font.color.rgb = RGBColor(*hex_to_rgb("#4a6678"))
    r.font.name = "Calibri"
    set_paragraph_spacing(desc_p, after=6)

    # Segunda línea decorativa
    line_p2 = doc.add_paragraph()
    line_p2.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = line_p2.add_run("━" * 50)
    r.font.color.rgb = RGBColor(*hex_to_rgb("#00ff88"))
    r.font.size = Pt(10)
    set_paragraph_spacing(line_p2, after=30)

    # Información del autor
    info_items = [
        ("Autor", AUTHOR),
        ("Fecha", DATE),
        ("Versión", "1.0.0"),
        ("Repositorio", "PYTHON_SEN"),
    ]
    for label, value in info_items:
        ip = doc.add_paragraph()
        ip.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        r1 = ip.add_run(f"{label}:  ")
        r1.font.size = Pt(11)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(*hex_to_rgb("#00ff88"))
        r1.font.name = "Calibri"
        r2 = ip.add_run(value)
        r2.font.size = Pt(11)
        r2.font.color.rgb = RGBColor(*hex_to_rgb("#e0eef8"))
        r2.font.name = "Calibri"
        set_paragraph_spacing(ip, after=2)

    # Salto de página
    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    #  ÍNDICE / TABLA DE CONTENIDOS
    # ══════════════════════════════════════════════════════════════════════════

    toc_title = doc.add_paragraph()
    toc_title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = toc_title.add_run("TABLA DE CONTENIDOS")
    r.font.size = Pt(18)
    r.font.bold = True
    r.font.color.rgb = RGBColor(*hex_to_rgb("#00ff88"))
    r.font.name = "Calibri"
    set_paragraph_spacing(toc_title, after=14)

    toc_items = [
        ("1.", "Resumen Ejecutivo"),
        ("2.", "Stack Tecnológico"),
        ("3.", "Arquitectura del Sistema"),
        ("  3.1", "Backend (Python / FastAPI + OpenCV)"),
        ("  3.2", "Frontend (React + Vite + Tailwind)"),
        ("  3.3", "Comunicación Frontend-Backend"),
        ("4.", "Modos de Procesamiento (21 modos)"),
        ("  4.1", "Básico"),
        ("  4.2", "Detección"),
        ("  4.3", "Dibujo"),
        ("  4.4", "Filtros"),
        ("  4.5", "Aritmética de Imágenes"),
        ("  4.6", "Operaciones Bitwise"),
        ("  4.7", "Efectos Creativos"),
        ("5.", "Diseño de Interfaz de Usuario"),
        ("6.", "Guía de Instalación"),
        ("7.", "Conclusión y Próximos Pasos"),
    ]
    for num, title in toc_items:
        p = doc.add_paragraph()
        r1 = p.add_run(f"{num}  ")
        r1.font.size = Pt(11)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(*hex_to_rgb("#00ff88"))
        r2 = p.add_run(title)
        r2.font.size = Pt(11)
        r2.font.color.rgb = RGBColor(*hex_to_rgb("#b8cdd8"))
        r2.font.name = "Calibri"
        set_paragraph_spacing(p, after=3)

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    #  1. RESUMEN EJECUTIVO
    # ══════════════════════════════════════════════════════════════════════════

    add_styled_heading(doc, "1. Resumen Ejecutivo", level=1)

    add_para(doc,
        "OpenCV Vision Lab es una aplicación web interactiva de visión computacional "
        "que permite a los usuarios procesar video en tiempo real desde su cámara web. "
        "El sistema integra un potente backend en Python con FastAPI y OpenCV, "
        "conectado mediante WebSocket a una interfaz de usuario moderna desarrollada "
        "en React con Vite y Tailwind CSS."
    )
    add_para(doc,
        "La aplicación ofrece 21 modos distintos de procesamiento de imágenes, "
        "organizados en 7 categorías funcionales: desde operaciones básicas como "
        "escala de grises y detección de bordes, hasta efectos avanzados como "
        "detección de movimiento, reconocimiento facial, efecto cartoon, "
        "operaciones aritméticas entre imágenes y segmentación de color por HSV."
    )

    add_para(doc, "Flujo Principal del Sistema:", bold=True, color="#00d4ff", size=12)
    add_para(doc,
        "La cámara web captura frames en el backend → OpenCV procesa cada frame "
        "según el modo seleccionado → el frame se codifica en JPEG base64 → se "
        "transmite por WebSocket al frontend → React renderiza la imagen en un "
        "elemento <img>. Cuando el usuario ajusta un parámetro, el frontend envía "
        "la nueva configuración por el mismo WebSocket y el backend la aplica al "
        "siguiente frame, logrando una latencia mínima."
    )

    # Diagrama de flujo de datos
    add_para(doc, "Diagrama de Flujo de Comunicación:", bold=True, color="#00d4ff", size=11)
    flow_img = generate_data_flow_diagram()
    add_image_from_bytes(doc, flow_img, width=Inches(5.5),
                         caption="Figura 1: Flujo de comunicación entre Frontend y Backend via WebSocket.")

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    #  2. STACK TECNOLÓGICO
    # ══════════════════════════════════════════════════════════════════════════

    add_styled_heading(doc, "2. Stack Tecnologico", level=1)

    add_para(doc,
        "El proyecto se construye sobre un conjunto de tecnologías modernas "
        "cuidadosamente seleccionadas para garantizar rendimiento, escalabilidad "
        "y facilidad de desarrollo."
    )

    tech_headers = ["Capa", "Tecnologia", "Version", "Proposito"]
    tech_rows = [
        ["Frontend UI", "React", "19.x", "Interfaz de usuario reactiva basada en componentes"],
        ["Bundler", "Vite", "8.x", "Entorno de desarrollo rapido con HMR instantaneo"],
        ["Estilos", "Tailwind CSS", "3.x", "Framework de CSS utility-first con tema oscuro"],
        ["Backend API", "FastAPI", "0.111", "Framework async de Python para API y WebSocket"],
        ["Servidor ASGI", "Uvicorn", "0.29", "Servidor web ligero compatible con asyncio"],
        ["Vision por Comp.", "OpenCV", "4.9", "Libreria estandar de vision computacional"],
        ["Algebra Matricial", "NumPy", "1.26", "Operaciones eficientes con arrays/matrices"],
        ["Comunicacion", "WebSocket", "-", "Streaming bidireccional de baja latencia"],
        ["Upload Overlay", "HTTP REST", "-", "Subida de imagenes para modos aritmeticos"],
    ]
    create_table(doc, tech_headers, tech_rows, col_widths=[3, 3.5, 2, 7])
    doc.add_paragraph()  # espacio

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    #  3. ARQUITECTURA DEL SISTEMA
    # ══════════════════════════════════════════════════════════════════════════

    add_styled_heading(doc, "3. Arquitectura del Sistema", level=1)

    add_para(doc,
        "La arquitectura sigue un modelo cliente-servidor de dos capas, donde el "
        "frontend React se comunica con el backend FastAPI a traves de WebSocket "
        "para el streaming de video y HTTP para operaciones puntuales."
    )

    # Diagrama de arquitectura
    arch_img = generate_architecture_diagram()
    add_image_from_bytes(doc, arch_img, width=Inches(5.5),
                         caption="Figura 2: Diagrama de arquitectura general del sistema.")

    doc.add_paragraph()
    add_para(doc, "3.1 Backend (Python / FastAPI + OpenCV)", bold=True, color="#00d4ff", size=13)

    add_para(doc,
        "El backend es el corazon del sistema. Escrito en Python, utiliza FastAPI "
        "para exponer endpoints WebSocket y REST. El modulo principal main.py "
        "gestiona las conexiones, mientras que processor.py contiene toda la "
        "logica de procesamiento de imagenes con OpenCV."
    )

    add_para(doc, "Componentes del Backend:", bold=True, color="#00ff88")
    add_bullet(doc, "main.py — Aplicacion FastAPI: rutas WebSocket, CORS, upload de overlay, health check")
    add_bullet(doc, "processor.py — 21 modos de procesamiento OpenCV organizados en un switch central")
    add_bullet(doc, "WebSocket /ws/video — Canal bidireccional para streaming de video y configuracion")
    add_bullet(doc, "POST /api/upload-overlay — Endpoint REST para subir imagenes de superposicion")
    add_bullet(doc, "GET /api/health — Verificacion de estado del servidor")

    doc.add_paragraph()
    add_para(doc, "3.2 Frontend (React + Vite + Tailwind CSS)", bold=True, color="#00d4ff", size=13)

    add_para(doc,
        "El frontend es una aplicacion SPA (Single Page Application) construida "
        "con React 19 y Vite. Utiliza Tailwind CSS para el diseno con un tema "
        "oscuro personalizado que evoca una estetica tecnologica y futurista."
    )

    add_para(doc, "Componentes Principales:", bold=True, color="#00ff88")
    add_bullet(doc, "App.jsx — Estado global de la aplicacion (settings, WebSocket status, FPS)")
    add_bullet(doc, "TopBar.jsx — Barra superior con logo, modo activo, contador FPS y estado de conexion")
    add_bullet(doc, "Sidebar.jsx — Navegacion lateral con 7 categorias colapsables y 21 modos")
    add_bullet(doc, "VideoFeed.jsx — Conexion WebSocket y renderizado del stream de video en <img>")
    add_bullet(doc, "ControlPanel.jsx — Panel de controles dinamicos (sliders, color pickers, toggles)")
    add_bullet(doc, "ImageUploader.jsx — Componente de carga de imagenes para overlay")

    doc.add_page_break()

    add_para(doc, "3.3 Comunicacion Frontend-Backend", bold=True, color="#00d4ff", size=13)

    add_para(doc,
        "La comunicacion en tiempo real es el nucleo de la aplicacion. Se "
        "establece una unica conexion WebSocket persistente que maneja tanto "
        "el envio de frames procesados como la recepcion de configuraciones."
    )

    add_para(doc, "Enlace Descendente (Backend → Frontend):", bold=True, color="#00ff88")
    add_bullet(doc, "El backend captura un frame de la camara (640x480, ~30 FPS)")
    add_bullet(doc, "Aplica el procesamiento OpenCV segun el modo activo")
    add_bullet(doc, "Codifica el resultado como JPEG base64 (calidad 80%)")
    add_bullet(doc, "Envia JSON via WebSocket: {\"frame\": \"base64...\"}")
    add_bullet(doc, "El frontend actualiza el src del elemento <img> con data:image/jpeg;base64,...")

    add_para(doc, "Enlace Ascendente (Frontend → Backend):", bold=True, color="#00ff88")
    add_bullet(doc, "El usuario cambia un modo o ajusta un slider en el panel de control")
    add_bullet(doc, "El frontend envia JSON con la configuracion completa por WebSocket")
    add_bullet(doc, "Backend: {\"mode\": \"draw_shapes\", \"color\": \"#00ff88\", ...}")
    add_bullet(doc, "El backend recibe los settings con timeout de 5ms (no bloqueante)")
    add_bullet(doc, "Aplica los nuevos parametros al siguiente frame procesado")

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    #  4. MODOS DE PROCESAMIENTO
    # ══════════════════════════════════════════════════════════════════════════

    add_styled_heading(doc, "4. Modos de Procesamiento (21 modos)", level=1)

    add_para(doc,
        "El sistema cuenta con 21 modos de procesamiento de imagenes organizados "
        "en 7 categorias funcionales. Cada modo recibe el frame original BGR "
        "(640x480) y devuelve el frame procesado del mismo tamano."
    )

    # Diagrama de modos
    modes_img = generate_modes_diagram()
    add_image_from_bytes(doc, modes_img, width=Inches(6.0),
                         caption="Figura 3: Diagrama de los 21 modos organizados por categoria.")

    doc.add_paragraph()

    # ── 4.1 Básico ──
    add_styled_heading(doc, "4.1 Categoria: Basico", level=2)
    basic_headers = ["Modo", "Descripcion", "Funcion OpenCV"]
    basic_rows = [
        ["camera", "Transmision sin procesamiento, solo etiqueta del modo", "frame.copy()"],
        ["grayscale", "Convierte a escala de grises (3 canales para compatibilidad)", "cv2.cvtColor()"],
    ]
    create_table(doc, basic_headers, basic_rows, col_widths=[3, 7, 4.5])
    doc.add_paragraph()

    # ── 4.2 Detección ──
    add_styled_heading(doc, "4.2 Categoria: Deteccion", level=2)
    det_headers = ["Modo", "Descripcion", "Funcion OpenCV"]
    det_rows = [
        ["face_detection", "Deteccion de rostros y ojos usando clasificadores Haar Cascade",
         "CascadeClassifier.detectMultiScale()"],
        ["contours", "Deteccion y dibujo de contornos sobre umbral binario",
         "cv2.findContours() + cv2.drawContours()"],
        ["motion", "Deteccion de movimiento por diferencia entre frames consecutivos",
         "cv2.absdiff() + cv2.threshold()"],
        ["color_detection", "Segmentacion de color en espacio HSV con control de tono y tolerancia",
         "cv2.inRange() + cv2.bitwise_and()"],
    ]
    create_table(doc, det_headers, det_rows, col_widths=[3, 7, 4.5])
    doc.add_paragraph()

    # ── 4.3 Dibujo ──
    add_styled_heading(doc, "4.3 Categoria: Dibujo", level=2)
    draw_headers = ["Modo", "Descripcion", "Controles"]
    draw_rows = [
        ["draw_shapes", "Dibuja formas geometricas (rectangulo, circulo, linea, triangulo, "
         "elipse, poligono, todas) en el centro del frame con color, grosor y relleno",
         "shape, color, thickness, filled"],
        ["text_demo", "Demostracion de las 6 familias de fuentes de OpenCV con colores distintos",
         "Sin controles (demostracion visual)"],
    ]
    create_table(doc, draw_headers, draw_rows, col_widths=[3, 7, 4.5])
    doc.add_paragraph()

    # ── 4.4 Filtros ──
    add_styled_heading(doc, "4.4 Categoria: Filtros", level=2)
    filt_headers = ["Modo", "Descripcion", "Controles"]
    filt_rows = [
        ["blur", "Desenfoque Gaussiano con kernel ajustable (tamano impar 1-61)",
         "ksize (slider step=2)"],
        ["canny", "Deteccion de bordes Canny con dos umbrales configurables",
         "canny_t1 (0-100), canny_t2 (50-300)"],
    ]
    create_table(doc, filt_headers, filt_rows, col_widths=[3, 7, 4.5])
    doc.add_paragraph()

    # ── 4.5 Aritmética ──
    add_styled_heading(doc, "4.5 Categoria: Aritmetica de Imagenes", level=2)
    add_para(doc,
        "Estos modos requieren una imagen de overlay cargada a traves del panel "
        "de control. La imagen se redimensiona automaticamente a 640x480."
    )
    arith_headers = ["Modo", "Descripcion", "Funcion OpenCV"]
    arith_rows = [
        ["add", "Suma saturada pixel a pixel (sin overflow)", "cv2.add(frame, overlay)"],
        ["weighted", "Mezcla ponderada con control de transparencia (alpha)",
         "cv2.addWeighted(frame, alpha, overlay, 1-alpha, 0)"],
        ["subtract", "Resta saturada (valores negativos se clampean a 0)",
         "cv2.subtract(frame, overlay)"],
        ["absdiff", "Diferencia absoluta pixel a pixel |frame - overlay|",
         "cv2.absdiff(frame, overlay)"],
    ]
    create_table(doc, arith_headers, arith_rows, col_widths=[3, 7, 4.5])
    doc.add_paragraph()

    # ── 4.6 Bitwise ──
    add_styled_heading(doc, "4.6 Categoria: Operaciones Bitwise", level=2)
    bit_headers = ["Modo", "Descripcion", "Funcion OpenCV"]
    bit_rows = [
        ["bitwise_and", "AND bit a bit con mascara binaria del overlay",
         "cv2.bitwise_and(frame, frame, mask=mask)"],
        ["bitwise_or", "OR bit a bit entre frame y overlay",
         "cv2.bitwise_or(frame, overlay)"],
        ["bitwise_xor", "XOR bit a bit (resalta diferencias)",
         "cv2.bitwise_xor(frame, overlay)"],
        ["bitwise_not", "Inversion de colores (no requiere overlay)",
         "cv2.bitwise_not(frame)"],
    ]
    create_table(doc, bit_headers, bit_rows, col_widths=[3, 7, 4.5])
    doc.add_paragraph()

    # ── 4.7 Efectos ──
    add_styled_heading(doc, "4.7 Categoria: Efectos Creativos", level=2)
    eff_headers = ["Modo", "Descripcion", "Funcion OpenCV"]
    eff_rows = [
        ["sketch", "Efecto de dibujo a lapiz combinando inversion y division",
         "cv2.divide() + cv2.GaussianBlur()"],
        ["cartoon", "Efecto cartoon con suavizado bilateral y bordes adaptativos",
         "cv2.bilateralFilter() + cv2.adaptiveThreshold()"],
        ["template", "Busqueda de region similar usando Template Matching",
         "cv2.matchTemplate() + cv2.minMaxLoc()"],
    ]
    create_table(doc, eff_headers, eff_rows, col_widths=[3, 7, 4.5])

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    #  5. DISEÑO DE INTERFAZ DE USUARIO
    # ══════════════════════════════════════════════════════════════════════════

    add_styled_heading(doc, "5. Diseno de Interfaz de Usuario", level=1)

    add_para(doc,
        "La interfaz de usuario fue disenada con una estetica tecnologica y "
        "futurista, utilizando un tema oscuro profundo con acentos de neon "
        "brillante. El layout de tres columnas maximiza el espacio util y "
        "organiza la informacion de forma logica."
    )

    add_para(doc, "Paleta de Colores del Tema Oscuro:", bold=True, color="#00d4ff", size=12)

    color_headers = ["Variable CSS", "Color", "Hex", "Uso"]
    color_rows = [
        ["--bg-app", "Fondo mas oscuro", "#060b0f", "Fondo principal de la aplicacion"],
        ["--bg-surface", "Superficie oscura", "#0b1520", "Paneles laterales y sidebar"],
        ["--bg-surface2", "Superficie media", "#0f1d2a", "Hover states e inputs"],
        ["--bg-topbar", "Barra superior", "#070e15", "Barra de estado superior"],
        ["--accent", "Verde neon", "#00ff88", "Accion primaria, elementos activos"],
        ["--accent-dim", "Verde atenuado", "#00cc6a", "Hover del acento principal"],
        ["--accent2", "Cyan", "#00d4ff", "Informacion y badges"],
        ["--danger", "Rojo", "#ff3d5a", "Errores y estados de peligro"],
        ["--warning", "Naranja", "#ffaa00", "Advertencias"],
        ["--text", "Texto principal", "#b8cdd8", "Contenido y etiquetas"],
        ["--text-dim", "Texto secundario", "#4a6678", "Textos de baja prioridad"],
        ["--text-bright", "Texto brillante", "#e0eef8", "Titulos y texto destacado"],
        ["--border", "Borde", "#1a3044", "Bordes de componentes"],
        ["--border-dim", "Borde atenuado", "#112030", "Bordes secundarios"],
    ]
    create_table(doc, color_headers, color_rows, col_widths=[3, 3.5, 2.5, 6])
    doc.add_paragraph()

    add_para(doc, "Tipografia:", bold=True, color="#00d4ff", size=12)
    add_bullet(doc, "JetBrains Mono — Tipografia monoespaciada para etiquetas tecnicas, valores numericos y contadores FPS")
    add_bullet(doc, "Rajdhani — Tipografia sans-serif para titulos, categorias y branding general")

    add_para(doc, "Distribucion (Layout de 3 Columnas):", bold=True, color="#00d4ff", size=12)

    # Layout table
    layout_headers = ["Componente", "Ancho", "Funcion"]
    layout_rows = [
        ["Sidebar (izquierda)", "220px", "Navegacion de modos, 7 categorias colapsables"],
        ["VideoFeed (centro)", "flex: 1", "Stream de video con efecto scanline y esquinas decorativas"],
        ["ControlPanel (derecha)", "280px", "Controles dinamicos segun el modo activo"],
    ]
    create_table(doc, layout_headers, layout_rows, col_widths=[4, 3, 7.5])
    doc.add_paragraph()

    add_para(doc, "Caracteristicas Destacadas de la UI:", bold=True, color="#00d4ff", size=12)
    add_bullet(doc, "Animacion pulse-glow en el indicador de conexion y modo activo")
    add_bullet(doc, "Efecto scanline sobre el video para estetica tecnologica")
    add_bullet(doc, "Esquinas decorativas neon alrededor del visor de video")
    add_bullet(doc, "Categorias colapsables en la sidebar con animacion de transicion")
    add_bullet(doc, "Sliders personalizados con thumb verde neon y efecto glow")
    add_bullet(doc, "Toggle switch animado para opciones binarias (filled)")
    add_bullet(doc, "Badge del modo activo con indicador luminoso en la barra superior")
    add_bullet(doc, "Contador de FPS en tiempo real con numeros tabulares")
    add_bullet(doc, "Indicador de conexion WebSocket con codigo de colores (verde/amarillo/rojo)")
    add_bullet(doc, "Scrollbar personalizada con acento verde neon")

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    #  6. GUÍA DE INSTALACIÓN
    # ══════════════════════════════════════════════════════════════════════════

    add_styled_heading(doc, "6. Guia de Instalacion", level=1)

    add_para(doc, "Requisitos del Sistema:", bold=True, color="#00d4ff", size=12)
    add_bullet(doc, "Python 3.10 o superior")
    add_bullet(doc, "Node.js 18 o superior")
    add_bullet(doc, "Webcam conectada y con permisos de acceso")
    add_bullet(doc, "Sistema operativo: Windows, Linux o macOS")

    doc.add_paragraph()
    add_para(doc, "Paso 1: Instalacion del Backend", bold=True, color="#00ff88", size=11)

    add_para(doc, "Crear un entorno virtual e instalar las dependencias de Python:", size=10, color="#4a6678")
    add_para(doc,
        "python -m venv venv\n"
        "source venv/bin/activate     # Linux/Mac\n"
        "venv\\Scripts\\activate        # Windows\n\n"
        "pip install -r requirements.txt",
        size=9.5, color="#e0eef8", font_name="Courier New"
    )

    add_para(doc, "Dependencias (requirements.txt):", bold=True, color="#00ff88", size=10)
    add_para(doc,
        "fastapi==0.111.0\n"
        "uvicorn[standard]==0.29.0\n"
        "opencv-python==4.9.0.80\n"
        "numpy==1.26.4\n"
        "python-multipart==0.0.9",
        size=9, color="#e0eef8", font_name="Courier New"
    )

    doc.add_paragraph()
    add_para(doc, "Paso 2: Instalacion del Frontend", bold=True, color="#00ff88", size=11)

    add_para(doc, "Instalar las dependencias de Node.js y arrancar el servidor de desarrollo:", size=10, color="#4a6678")
    add_para(doc,
        "cd frontend\n"
        "npm install\n"
        "npm run dev",
        size=9.5, color="#e0eef8", font_name="Courier New"
    )

    add_para(doc, "Dependencias (package.json):", bold=True, color="#00ff88", size=10)
    add_para(doc,
        "react: ^19.2.6\n"
        "react-dom: ^19.2.6\n"
        "vite: ^8.0.12\n"
        "tailwindcss: ^3.4.19\n"
        "@vitejs/plugin-react: ^6.0.1",
        size=9, color="#e0eef8", font_name="Courier New"
    )

    doc.add_paragraph()
    add_para(doc, "Paso 3: Ejecucion", bold=True, color="#00ff88", size=11)

    add_para(doc,
        "1. Iniciar el backend: uvicorn main:app --reload --host 0.0.0.0 --port 8000\n"
        "2. Iniciar el frontend: npm run dev (desde la carpeta frontend)\n"
        "3. Abrir el navegador en http://localhost:5173\n"
        "4. Permitir el acceso a la camara web cuando el navegador lo solicite",
        size=10, color="#e0eef8", font_name="Calibri"
    )

    add_para(doc, "Configuracion del Proxy de Vite:", bold=True, color="#00ff88", size=10)
    add_para(doc,
        "El archivo vite.config.js configura un proxy para evitar problemas de CORS "
        "en desarrollo: /api → http://localhost:8000, /ws → ws://localhost:8000. "
        "Esto permite que el frontend use rutas relativas como /api/upload-overlay "
        "y ws://localhost:5173/ws/video.",
        size=10, color="#b8cdd8"
    )

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════════════════
    #  7. CONCLUSIÓN
    # ══════════════════════════════════════════════════════════════════════════

    add_styled_heading(doc, "7. Conclusion y Proximos Pasos", level=1)

    add_para(doc,
        "OpenCV Vision Lab demuestra con exito la integracion de un potente "
        "backend de procesamiento de imagenes en Python con una interfaz web "
        "moderna y reactiva. La arquitectura impulsada por WebSocket garantiza "
        "una experiencia altamente interactiva, permitiendo al usuario "
        "experimentar con 21 conceptos distintos de vision por computadora con "
        "retroalimentacion visual instantanea."
    )

    add_para(doc,
        "El proyecto ha sido desarrollado completamente siguiendo las mejores "
        "practicas de desarrollo de software: separacion de responsabilidades "
        "(backend/frontend), componentes modulares y reutilizables, diseno "
        "responsivo y accesible, y documentacion exhaustiva del codigo."
    )

    doc.add_paragraph()
    add_para(doc, "Logros Alcanzados:", bold=True, color="#00ff88", size=12)
    add_bullet(doc, "Streaming de video en tiempo real a ~30 FPS con latencia minima")
    add_bullet(doc, "21 modos de procesamiento OpenCV completamente funcionales")
    add_bullet(doc, "Interfaz de usuario reactiva con tema oscuro profesional")
    add_bullet(doc, "Arquitectura escalable y modular (frontend/backend independientes)")
    add_bullet(doc, "Comunicacion bidireccional eficiente via WebSocket")
    add_bullet(doc, "Controles interactivos en tiempo real (sliders, color pickers, toggles)")
    add_bullet(doc, "Sistema de carga de imagenes overlay para modos aritmeticos y bitwise")

    doc.add_paragraph()
    add_para(doc, "Proximas Extensiones Posibles:", bold=True, color="#00d4ff", size=12)

    ext_headers = ["Extension", "Tecnologia", "Complejidad"]
    ext_rows = [
        ["Deteccion de manos y gestos", "MediaPipe", "Media"],
        ["Deteccion de objetos en tiempo real", "YOLOv8 + Ultralytics", "Media-Alta"],
        ["Estimacion de pose corporal", "MediaPipe Pose", "Media"],
        ["Fondo virtual (background blur)", "MediaPipe Selfie Segmentation", "Media"],
        ["Reconocimiento facial", "face_recognition lib", "Alta"],
        ["Lectura de texto en pantalla (OCR)", "Tesseract + pytesseract", "Media"],
        ["Histograma de colores en tiempo real", "cv2.calcHist", "Baja"],
        ["Grabacion de video procesado", "cv2.VideoWriter", "Baja"],
        ["Soporte para multiples camaras", "Multiples VideoCapture", "Alta"],
    ]
    create_table(doc, ext_headers, ext_rows, col_widths=[6, 5, 3])
    doc.add_paragraph()

    # ── Línea de cierre ──
    doc.add_paragraph()
    close_p = doc.add_paragraph()
    close_p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    r = close_p.add_run("━" * 50)
    r.font.color.rgb = RGBColor(*hex_to_rgb("#00ff88"))
    r.font.size = Pt(10)
    set_paragraph_spacing(close_p, after=8)

    add_para(doc,
        "Documentacion generada el 12 de mayo de 2026 por Diego Ramos Gonzales.",
        size=10, color="#4a6678", align=WD_PARAGRAPH_ALIGNMENT.CENTER
    )

    # ── Guardar ──
    doc.save(OUTPUT_PATH)
    print(f"Documento creado exitosamente en: {OUTPUT_PATH}")
    return True


# ═══════════════════════════════════════════════════════════════════════════════
#  EJECUCIÓN
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    build_document()
