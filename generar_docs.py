import docx
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
import datetime

# Crear un nuevo documento
doc = docx.Document()

# Configurar el estilo base
style = doc.styles['Normal']
font = style.font
font.name = 'Arial'
font.size = Pt(11)

# Título principal
title = doc.add_paragraph()
title_run = title.add_run('DOCUMENTACIÓN DEL PROYECTO: OpenCV Vision Lab')
title_run.font.size = Pt(20)
title_run.font.bold = True
title_run.font.color.rgb = RGBColor(0, 51, 102)
title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

doc.add_paragraph()

# Información del autor y fecha
info_para = doc.add_paragraph()
info_run = info_para.add_run(f'Autor: Diego Ramos Gonzales\nFecha: 12/05/2026')
info_run.font.size = Pt(12)
info_run.font.bold = True
info_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

doc.add_paragraph()

# 1. Resumen Ejecutivo
heading1 = doc.add_heading('1. Resumen Ejecutivo', level=1)
heading1.runs[0].font.color.rgb = RGBColor(0, 102, 204)
doc.add_paragraph('El proyecto "OpenCV Vision Lab" es una aplicación web interactiva que permite a los usuarios procesar video en tiempo real desde su cámara web utilizando técnicas de visión por computadora. El sistema proporciona 21 modos de procesamiento de imágenes, incluyendo detección de rostros, filtros de color, dibujo de formas geométricas, manipulación aritmética de imágenes y detección de movimiento.')
doc.add_paragraph('El flujo principal del sistema consiste en capturar la transmisión de video en el backend, procesarla aplicando el modo seleccionado por el usuario en el frontend, y transmitir el resultado procesado de vuelta a la interfaz web con una latencia mínima a través de una conexión WebSocket.')

# 2. Arquitectura del Sistema
heading2 = doc.add_heading('2. Arquitectura del Sistema', level=1)
heading2.runs[0].font.color.rgb = RGBColor(0, 102, 204)
doc.add_paragraph('La arquitectura se divide en dos componentes principales (Frontend y Backend) que se comunican en tiempo real.')

doc.add_heading('2.1 Backend (Python / FastAPI)', level=2)
backend_list = [
    'FastAPI: Proporciona el marco de trabajo del servidor web para manejar conexiones WebSocket y endpoints RESTful.',
    'Uvicorn: Servidor ASGI de alto rendimiento que ejecuta la aplicación FastAPI.',
    'OpenCV (cv2): Motor de visión por computadora utilizado para capturar frames de la cámara y aplicar todo el procesamiento de imágenes.',
    'NumPy: Utilizado para operaciones matriciales avanzadas en el procesamiento de imágenes.',
    'WebSocket Endpoint (/ws/video): Maneja la conexión persistente bidireccional. Recibe la configuración del usuario y envía los frames de video procesados.',
    'REST Endpoint (/api/upload-overlay): Permite subir imágenes superpuestas requeridas por ciertos modos (como operaciones aritméticas).'
]
for item in backend_list:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('2.2 Frontend (React / Vite)', level=2)
frontend_list = [
    'React 18: Biblioteca para construir la interfaz de usuario reactiva.',
    'Vite: Herramienta de compilación para un entorno de desarrollo rápido.',
    'Tailwind CSS v3: Marco de trabajo de CSS para aplicar el diseño y un tema oscuro personalizado ("Dark Theme").',
    'Componentes Principales:',
    '  - App.jsx: Maneja el estado global de la configuración (settings), estado del WebSocket y la tasa de fotogramas (FPS).',
    '  - Sidebar.jsx: Navegación lateral que organiza los 21 modos de procesamiento en 7 categorías colapsables.',
    '  - ControlPanel.jsx: Panel dinámico que muestra controles interactivos (sliders, selectores de color, interruptores) específicos para el modo activo.',
    '  - VideoFeed.jsx: Gestiona la conexión WebSocket del lado del cliente y renderiza el flujo de video en un elemento <img>.',
    '  - ImageUploader.jsx: Componente para cargar imágenes superpuestas.'
]
for item in frontend_list:
    doc.add_paragraph(item, style='List Bullet')

# 3. Comunicación Frontend - Backend
heading3 = doc.add_heading('3. Comunicación Frontend ↔ Backend', level=1)
heading3.runs[0].font.color.rgb = RGBColor(0, 102, 204)
doc.add_paragraph('La comunicación en tiempo real es el núcleo de la aplicación:')
doc.add_paragraph('1. Enlace Descendente (Backend → Frontend): El backend captura un frame de la cámara, lo procesa, lo codifica en formato JPEG base64 y lo envía a través del WebSocket. El frontend recibe esta cadena y actualiza el atributo src de la imagen.')
doc.add_paragraph('2. Enlace Ascendente (Frontend → Backend): Cuando el usuario ajusta un control (ej., cambia el color de una forma, mueve el slider de desenfoque), el frontend envía inmediatamente un objeto JSON con la nueva configuración a través de la misma conexión WebSocket. El backend aplica estos ajustes al siguiente frame procesado.')

# 4. Modos de Procesamiento (Categorías)
heading4 = doc.add_heading('4. Modos de Procesamiento Implementados', level=1)
heading4.runs[0].font.color.rgb = RGBColor(0, 102, 204)
doc.add_paragraph('El sistema cuenta con 21 modos organizados en las siguientes categorías:')

categories = [
    ('BÁSICO', ['Cámara cruda (Raw)', 'Escala de grises']),
    ('DETECCIÓN', ['Detección facial (Rostro y ojos usando Haar Cascades)', 'Contornos', 'Detección de Movimiento', 'Detección de Color (Segmentación HSV)']),
    ('DIBUJO', ['Formas Geométricas (Rectángulo, círculo, línea, etc.)', 'Demostración de fuentes de texto (cv2.putText)']),
    ('FILTROS', ['Desenfoque Gaussiano (Kernel ajustable)', 'Detección de Bordes Canny (Umbrales ajustables)']),
    ('ARITMÉTICA', ['Suma saturada (cv2.add)', 'Mezcla ponderada (addWeighted con control Alpha)', 'Resta saturada', 'Diferencia Absoluta']),
    ('BITWISE', ['Operaciones AND, OR, XOR y NOT']),
    ('EFECTOS', ['Efecto Boceto (Sketch)', 'Efecto Dibujo Animado (Cartoon)', 'Búsqueda de Plantillas (Template Matching)'])
]

for cat_name, modes in categories:
    cat_para = doc.add_paragraph(cat_name)
    cat_para.runs[0].font.bold = True
    for mode in modes:
        doc.add_paragraph(mode, style='List Bullet 2')

# 5. Diseño e Interfaz de Usuario
heading5 = doc.add_heading('5. Diseño e Interfaz de Usuario', level=1)
heading5.runs[0].font.color.rgb = RGBColor(0, 102, 204)
doc.add_paragraph('La interfaz fue diseñada con un enfoque técnico y futurista, empleando Tailwind CSS. Las características clave de la UI incluyen:')
ui_list = [
    'Tema Oscuro Profundo: Fondos oscuros (#060b0f, #0b1520) con acentos de neón brillante (#00ff88) para resaltar elementos activos.',
    'Tipografía: "JetBrains Mono" para datos técnicos, lectura de código y valores precisos. "Rajdhani" para encabezados y branding general.',
    'Retroalimentación Visual: Efectos de resplandor ("glow"), animaciones de pulso para indicar conexión activa, y contadores de FPS en tiempo real.',
    'Diseño de Tres Columnas: Una distribución lógica con navegación a la izquierda, visor central y controles dinámicos a la derecha.'
]
for item in ui_list:
    doc.add_paragraph(item, style='List Bullet')

# 6. Conclusión
heading6 = doc.add_heading('6. Conclusión', level=1)
heading6.runs[0].font.color.rgb = RGBColor(0, 102, 204)
doc.add_paragraph('El "OpenCV Vision Lab" demuestra cómo integrar un potente backend de procesamiento de imágenes en Python con una interfaz web moderna y reactiva en React. La arquitectura impulsada por WebSockets garantiza que la aplicación sea altamente interactiva, permitiendo al usuario experimentar con conceptos de visión por computadora con retroalimentación instantánea.')

# Guardar el documento
doc.save('c:\\Users\\instructortorre\\Desktop\\PYTHON_SEN\\Documentacion_OpenCV_Vision_Lab.docx')
print("Documento creado exitosamente.")
