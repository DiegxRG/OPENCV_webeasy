# OpenCV Vision Lab — Plan Completo del Proyecto

> Sistema de visión computacional en tiempo real con React (frontend) y Python/FastAPI + OpenCV (backend).
> Comunicación por WebSocket para streaming de video, REST para subir imágenes de overlay.

---

## Tabla de Contenidos

1. [Resumen Ejecutivo](#1-resumen-ejecutivo)
2. [Stack Tecnológico](#2-stack-tecnológico)
3. [Arquitectura General](#3-arquitectura-general)
4. [Estructura de Carpetas](#4-estructura-de-carpetas)
5. [Comunicación Frontend ↔ Backend](#5-comunicación-frontend--backend)
6. [Módulos OpenCV — Todos los modos](#6-módulos-opencv--todos-los-modos)
7. [Backend — Detalle técnico](#7-backend--detalle-técnico)
8. [Frontend — Detalle técnico](#8-frontend--detalle-técnico)
9. [UI Layout y Dark Theme](#9-ui-layout-y-dark-theme)
10. [Settings JSON — Contrato de datos](#10-settings-json--contrato-de-datos)
11. [Fases de construcción](#11-fases-de-construcción)
12. [Dependencias e Instalación](#12-dependencias-e-instalación)
13. [Ideas de Extensión Futura](#13-ideas-de-extensión-futura)

---

## 1. Resumen Ejecutivo

La aplicación permite al usuario ver su cámara web en tiempo real y aplicar sobre ella distintos
modos de procesamiento de imagen usando OpenCV. Cada modo se activa desde la interfaz React,
los parámetros se ajustan con controles interactivos (sliders, color pickers, toggles), y el
resultado procesado se transmite de vuelta al browser como stream de video.

**Flujo principal:**

```
Webcam → OpenCV (backend) → JPEG base64 → WebSocket → React (frontend) → <img>
```

El usuario cambia de modo o ajusta un parámetro → el frontend envía el nuevo JSON de settings
por el mismo WebSocket → el backend lo aplica al siguiente frame → el usuario ve el resultado
en menos de un frame de latencia.

---

## 2. Stack Tecnológico

| Capa | Tecnología | Versión | Razón de elección |
|---|---|---|---|
| Frontend UI | React | 18 | Componentes reactivos, manejo de estado simple |
| Bundler | Vite | 5 | Arranque instantáneo, HMR rápido |
| Estilos | CSS custom properties | — | Dark theme sin dependencias extra |
| Backend API | FastAPI | 0.111 | Async nativo, WebSocket de primera clase |
| Servidor ASGI | Uvicorn | 0.29 | Compatible con async/await, ligero |
| Visión por computadora | OpenCV | 4.x | Estándar de la industria para CV en Python |
| Álgebra matricial | NumPy | 1.26 | Manipulación de arrays de imágenes |
| Comunicación video | WebSocket | — | Bidireccional, baja latencia, streaming |
| Comunicación overlay | HTTP REST | — | Upload de imagen una sola vez, más simple |

---

## 3. Arquitectura General

```
┌─────────────────────────────────────────────────────────────────┐
│                        USUARIO                                  │
│                 Browser en localhost:5173                       │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP + WebSocket
┌────────────────────────▼────────────────────────────────────────┐
│                   REACT FRONTEND (Vite)                         │
│                                                                 │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────────┐  │
│  │   Sidebar   │  │  VideoFeed   │  │     ControlPanel       │  │
│  │  (modos)    │  │  (<img> tag) │  │  (sliders, pickers)    │  │
│  └──────┬──────┘  └──────┬───────┘  └───────────┬────────────┘  │
│         │                │                       │               │
│         └────────────────▼───────────────────────┘               │
│                    App.jsx (estado global)                       │
│                    settings: { mode, color, ... }               │
│                    WebSocket client                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
          ┌──────────────┴──────────────┐
          │  ws://localhost:8000/ws/video│  ← frames base64 (←)
          │  settings JSON (→)          │
          │  POST /api/upload-overlay   │  ← imagen overlay (→)
          └──────────────┬──────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                   PYTHON BACKEND (FastAPI)                      │
│                                                                 │
│  ┌─────────────────┐      ┌──────────────────────────────────┐  │
│  │  /ws/video      │      │       processor.py               │  │
│  │  WebSocket      │─────▶│  process_frame(frame, settings)  │  │
│  │  handler        │      │                                  │  │
│  └─────────────────┘      │  switch(mode):                   │  │
│                           │    camera / face_detection /     │  │
│  ┌─────────────────┐      │    draw_shapes / text_demo /     │  │
│  │  POST /upload   │      │    blur / canny / contours /     │  │
│  │  overlay image  │─────▶│    add / weighted / subtract /   │  │
│  └─────────────────┘      │    absdiff / bitwise_* /         │  │
│                           │    sketch / cartoon / motion /   │  │
│  ┌─────────────────┐      │    color_detection / template    │  │
│  │  GET /health    │      └──────────────────────────────────┘  │
│  └─────────────────┘                    │                       │
│                                         ▼                       │
│                           ┌──────────────────────────────────┐  │
│                           │    cv2.VideoCapture(0)           │  │
│                           │    640×480 px  ~30 fps           │  │
│                           └──────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Estructura de Carpetas

```
opencv-vision-lab/
│
├── backend/
│   ├── main.py                  # FastAPI app: rutas, WebSocket, CORS
│   ├── processor.py             # Toda la lógica OpenCV (process_frame)
│   └── requirements.txt         # Dependencias Python
│
├── frontend/
│   ├── index.html               # Entry point con Google Fonts
│   ├── package.json             # Dependencias Node
│   ├── vite.config.js           # Config de Vite (proxy para API)
│   └── src/
│       ├── main.jsx             # ReactDOM.createRoot
│       ├── App.jsx              # Layout principal + estado global
│       ├── App.css              # Dark theme: variables + estilos base
│       └── components/
│           ├── VideoFeed.jsx    # WebSocket + <img> que muestra el stream
│           ├── Sidebar.jsx      # Lista de modos agrupados por categoría
│           ├── ControlPanel.jsx # Controles específicos por modo activo
│           └── ImageUploader.jsx# Botón para subir imagen de overlay
│
├── PLAN.md                      # Este archivo
└── README.md                    # Instrucciones de instalación y uso
```

---

## 5. Comunicación Frontend ↔ Backend

### WebSocket — `/ws/video`

Es el canal principal. Funciona de forma **bidireccional** en una sola conexión:

**Frontend → Backend** (cada vez que cambia un setting):
```json
{
  "mode": "draw_shapes",
  "shape": "circle",
  "color": "#00ff88",
  "thickness": 3,
  "filled": false
}
```

**Backend → Frontend** (por cada frame procesado, ~30 fps):
```json
{
  "frame": "/9j/4AAQSkZJRgAB..."
}
```
El campo `frame` es el JPEG del frame procesado codificado en base64. El frontend lo inyecta
como `src` de un elemento `<img>`:
```js
imgRef.current.src = `data:image/jpeg;base64,${data.frame}`
```

### REST — `POST /api/upload-overlay`

Se llama una sola vez cuando el usuario sube una imagen de overlay (para los modos de
aritmética y bitwise). Acepta `multipart/form-data` con el campo `file`.

```
POST http://localhost:8000/api/upload-overlay
Content-Type: multipart/form-data

{ file: <imagen .jpg/.png> }
```

Respuesta:
```json
{ "status": "ok", "shape": [480, 640, 3] }
```

### REST — `GET /api/health`

Verificación rápida de que el servidor está vivo. El frontend lo llama al montar para
mostrar el estado de conexión en el TopBar.

```json
{ "status": "ok", "overlay_loaded": true }
```

---

## 6. Módulos OpenCV — Todos los modos

Cada modo es una rama del `switch` en `processor.py`. La función siempre recibe el frame
original (BGR, 640×480) y devuelve el frame procesado del mismo tamaño.

---

### 6.1 Cámara Normal — `camera`

Sin ningún procesamiento. Solo devuelve el frame con el label del modo superpuesto.

```python
# No hace nada, solo pasa el frame
result = frame.copy()
```

**Uso:** Punto de referencia para comparar con otros modos.

---

### 6.2 Detección Facial — `face_detection`

Usa `CascadeClassifier` con el modelo `haarcascade_frontalface_default.xml` incluido en OpenCV.

```python
gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(40,40))

for (x, y, w, h) in faces:
    cv2.rectangle(result, (x, y), (x+w, y+h), (0, 255, 80), 2)
    cv2.putText(result, "Rostro", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0,255,80), 2)

    # Detección de ojos dentro del ROI del rostro
    roi_gray = gray[y:y+h, x:x+w]
    eyes = eyes_cascade.detectMultiScale(roi_gray, 1.1, 4)
    for (ex, ey, ew, eh) in eyes:
        cv2.circle(result, (x + ex + ew//2, y + ey + eh//2), ew//2, (0, 180, 255), 1)
```

**Parámetros:** ninguno (fijos en el código, se pueden exponer como sliders después).

---

### 6.3 Dibujar Formas — `draw_shapes`

Dibuja la forma seleccionada en el centro del frame. Si `shape == "all"`, dibuja todas juntas.

| Shape | Función OpenCV |
|---|---|
| `rectangle` | `cv2.rectangle()` |
| `circle` | `cv2.circle()` |
| `line` | `cv2.line()` (3 líneas cruzadas) |
| `triangle` | `cv2.polylines()` o `cv2.fillPoly()` |
| `ellipse` | `cv2.ellipse()` |
| `polygon` | `cv2.polylines()` con puntos calculados trigonométricamente |
| `all` | todas las anteriores en distintas posiciones y colores |

**Settings:**
- `shape` — qué forma dibujar
- `color` — color en hex (#RRGGBB) → se convierte a BGR en el backend
- `thickness` — grosor del borde (int, 1–10)
- `filled` — si es `true`, usa `thickness = -1` (relleno sólido)

---

### 6.4 Demo de cv2.putText — `text_demo`

Muestra las 6 familias de fuentes disponibles en OpenCV, cada una con un color distinto.

```python
fonts = [
    (cv2.FONT_HERSHEY_SIMPLEX,        "SIMPLEX"),
    (cv2.FONT_HERSHEY_PLAIN,          "PLAIN"),
    (cv2.FONT_HERSHEY_DUPLEX,         "DUPLEX"),
    (cv2.FONT_HERSHEY_COMPLEX,        "COMPLEX"),
    (cv2.FONT_HERSHEY_TRIPLEX,        "TRIPLEX"),
    (cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, "SCRIPT"),
]

for i, ((font, name), color) in enumerate(zip(fonts, COLORS)):
    cv2.putText(result, f"[{name}] Hello OpenCV!", (20, 75 + i*52), font, 0.85, color, 2)
```

**Firma completa de cv2.putText:**
```
cv2.putText(img, text, org, fontFace, fontScale, color, thickness, lineType, bottomLeftOrigin)
```
- `org` — coordenada (x, y) de la esquina inferior izquierda del texto
- `fontScale` — multiplicador del tamaño base de la fuente
- `lineType` — `cv2.LINE_AA` para anti-aliasing

---

### 6.5 Escala de Grises — `grayscale`

```python
gray   = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)  # volver a 3 canales para el stream
```

---

### 6.6 Blur Gaussiano — `blur`

```python
ksize  = int(settings.get("ksize", 15))
ksize  = max(1, ksize | 1)   # garantizar número impar
result = cv2.GaussianBlur(result, (ksize, ksize), 0)
```

**Settings:**
- `ksize` — tamaño del kernel (1–61, solo impares). El slider en el frontend debe enviar solo
  valores impares o el backend los redondea con `ksize | 1`.

---

### 6.7 Canny Edges — `canny`

```python
gray    = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
blurred = cv2.GaussianBlur(gray, (5, 5), 0)
edges   = cv2.Canny(blurred, threshold1, threshold2)
result  = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
```

**Settings:**
- `canny_t1` — umbral inferior (0–100, default: 50)
- `canny_t2` — umbral superior (50–300, default: 150)

**Regla de Canny:** se recomienda `t2 = 3 * t1` como punto de partida.

---

### 6.8 Contornos — `contours`

```python
gray      = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
blurred   = cv2.GaussianBlur(gray, (5, 5), 0)
_, thresh = cv2.threshold(blurred, 100, 255, cv2.THRESH_BINARY)
contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
cv2.drawContours(result, contours, -1, (0, 255, 0), 1)
cv2.putText(result, f"Contornos: {len(contours)}", ...)
```

---

### 6.9 cv2.add() — `add`

Suma saturada de dos imágenes. Los valores que superan 255 se clampean a 255 (no hay overflow).

```python
overlay = cv2.resize(overlay_image, (w, h))
result  = cv2.add(frame, overlay)
```

**Diferencia con `+` de NumPy:** NumPy hace overflow (255 + 10 = 9), OpenCV satura (255 + 10 = 255).

**Requiere imagen de overlay cargada.**

---

### 6.10 cv2.addWeighted() — `weighted`

Mezcla ponderada (blend) con control de transparencia:

```
resultado = src1 * alpha + src2 * beta + gamma
```

```python
alpha  = float(settings.get("alpha", 0.5))
beta   = 1.0 - alpha
overlay = cv2.resize(overlay_image, (w, h))
result  = cv2.addWeighted(frame, alpha, overlay, beta, 0)
```

**Settings:**
- `alpha` — peso de la cámara (0.0 – 1.0). Cuando alpha=1.0 solo se ve la cámara, cuando alpha=0.0 solo se ve el overlay.

**Requiere imagen de overlay cargada.**

---

### 6.11 cv2.subtract() — `subtract`

Resta saturada. Los valores negativos se clampean a 0.

```python
overlay = cv2.resize(overlay_image, (w, h))
result  = cv2.subtract(frame, overlay)
```

**Efecto visual:** las zonas donde el overlay es brillante se oscurecen en el resultado.

**Requiere imagen de overlay cargada.**

---

### 6.12 cv2.absdiff() — `absdiff`

Diferencia absoluta pixel a pixel: `|frame - overlay|`.

```python
overlay = cv2.resize(overlay_image, (w, h))
result  = cv2.absdiff(frame, overlay)
```

**Usos:**
- Comparar dos imágenes para encontrar diferencias
- Detección de movimiento (cuando se compara frame actual con anterior)

**Requiere imagen de overlay cargada.**

---

### 6.13 Bitwise AND — `bitwise_and`

Operación AND bit a bit usando una máscara binaria derivada del overlay.

```python
overlay   = cv2.resize(overlay_image, (w, h))
gray_ov   = cv2.cvtColor(overlay, cv2.COLOR_BGR2GRAY)
_, mask   = cv2.threshold(gray_ov, 50, 255, cv2.THRESH_BINARY)
result    = cv2.bitwise_and(frame, frame, mask=mask)
```

**Efecto:** solo se muestran los píxeles del frame donde la máscara es blanca. El resto queda negro.

---

### 6.14 Bitwise OR — `bitwise_or`

```python
overlay = cv2.resize(overlay_image, (w, h))
result  = cv2.bitwise_or(frame, overlay)
```

**Efecto:** combina los píxeles de ambas imágenes. Las zonas claras de cualquiera de las dos permanecen claras.

---

### 6.15 Bitwise XOR — `bitwise_xor`

```python
overlay = cv2.resize(overlay_image, (w, h))
result  = cv2.bitwise_xor(frame, overlay)
```

**Efecto:** resalta las diferencias entre ambas imágenes. Las zonas idénticas quedan negras.

---

### 6.16 Bitwise NOT — `bitwise_not`

Inversión de colores. No requiere overlay.

```python
result = cv2.bitwise_not(frame)
```

---

### 6.17 Detección de Color — `color_detection`

Segmenta el color seleccionado usando el espacio HSV (más robusto ante cambios de iluminación que BGR).

```python
hue       = int(settings.get("hue", 60))
hue_range = int(settings.get("hue_range", 30))
hsv       = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
lower     = np.array([max(0, hue - hue_range), 50, 50])
upper     = np.array([min(180, hue + hue_range), 255, 255])
mask      = cv2.inRange(hsv, lower, upper)
detected  = cv2.bitwise_and(frame, frame, mask=mask)
darkened  = (frame * 0.2).astype(np.uint8)
mask_3ch  = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
result    = np.where(mask_3ch > 0, detected, darkened)
```

**Settings:**
- `hue` — tono central en escala HSV (0–180). En OpenCV el hue va de 0 a 180, no 0–360.
- `hue_range` — tolerancia alrededor del hue central (5–60)

**Referencia de Hue:**

| Color | Hue OpenCV |
|---|---|
| Rojo | 0 – 10 y 170 – 180 |
| Naranja | 10 – 25 |
| Amarillo | 25 – 35 |
| Verde | 35 – 85 |
| Azul | 85 – 130 |
| Morado | 130 – 160 |

---

### 6.18 Detección de Movimiento — `motion`

Compara el frame actual con el anterior usando `absdiff`. Usa una variable global `prev_frame`
que se actualiza en cada llamada.

```python
gray      = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
gray      = cv2.GaussianBlur(gray, (21, 21), 0)

if prev_frame is not None:
    diff      = cv2.absdiff(prev_frame, gray)
    _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
    thresh    = cv2.dilate(thresh, None, iterations=2)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for c in contours:
        if cv2.contourArea(c) > 500:   # filtrar ruido pequeño
            x, y, cw, ch = cv2.boundingRect(c)
            cv2.rectangle(result, (x, y), (x+cw, y+ch), (0, 255, 0), 2)

prev_frame = gray
```

---

### 6.19 Template Matching — `template`

Busca en el frame la región más parecida al recorte central (que sirve como plantilla).

```python
gray     = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
th, tw   = h//6, w//6
ty, tx   = h//2 - th//2, w//2 - tw//2
template = gray[ty:ty+th, tx:tx+tw]

res_match        = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
_, max_val, _, max_loc = cv2.minMaxLoc(res_match)

# Dibuja plantilla (azul) y match encontrado (rojo)
cv2.rectangle(result, (tx, ty), (tx+tw, ty+th), (255, 0, 0), 2)
cv2.rectangle(result, max_loc, (max_loc[0]+tw, max_loc[1]+th), (0, 0, 255), 3)
cv2.putText(result, f"Match: {max_val:.2f}", ...)
```

---

### 6.20 Efecto Sketch — `sketch`

Simula un dibujo a lápiz combinando inversión y división.

```python
gray        = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
inv         = cv2.bitwise_not(gray)
blurred_inv = cv2.GaussianBlur(inv, (21, 21), 0)
sketch      = cv2.divide(gray, cv2.bitwise_not(blurred_inv), scale=256.0)
result      = cv2.cvtColor(sketch, cv2.COLOR_GRAY2BGR)
```

---

### 6.21 Efecto Cartoon — `cartoon`

Combina suavizado bilateral (que preserva bordes) con detección de bordes adaptativa.

```python
smooth = cv2.bilateralFilter(frame, 9, 75, 75)    # suaviza sin borrar bordes
gray   = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
blur   = cv2.medianBlur(gray, 5)
edges  = cv2.adaptiveThreshold(blur, 255,
           cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 2)
edges_3ch = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
result    = cv2.bitwise_and(smooth, edges_3ch)
```

---

## 7. Backend — Detalle técnico

### `main.py` — Responsabilidades

- Instanciar FastAPI
- Configurar CORS (allow origins `*` en desarrollo)
- Definir rutas: WebSocket `/ws/video`, POST `/api/upload-overlay`, GET `/api/health`
- Manejar el ciclo de vida del WebSocket: aceptar, recibir settings, enviar frames, limpiar
- Guardar globalmente la imagen de overlay y el frame anterior

### `processor.py` — Responsabilidades

- Una sola función pública: `process_frame(frame, settings) → frame`
- Todo el código OpenCV vive aquí, aislado de FastAPI
- Funciones auxiliares: `get_color()`, `hex_to_bgr()`, `draw_no_overlay()`

### Ciclo del WebSocket (pseudocódigo)

```python
@app.websocket("/ws/video")
async def video_stream(ws):
    await ws.accept()
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    settings = { "mode": "camera" }

    try:
        while True:
            # 1. Intentar recibir nuevos settings (no bloqueante, timeout 5ms)
            try:
                data     = await asyncio.wait_for(ws.receive_text(), timeout=0.005)
                settings = json.loads(data)
            except asyncio.TimeoutError:
                pass

            # 2. Capturar frame de la cámara
            ret, frame = cap.read()
            frame      = cv2.flip(frame, 1)   # efecto espejo

            # 3. Procesar según settings
            processed = process_frame(frame, settings)

            # 4. Comprimir y enviar
            _, buffer = cv2.imencode(".jpg", processed, [cv2.IMWRITE_JPEG_QUALITY, 80])
            encoded   = base64.b64encode(buffer).decode("utf-8")
            await ws.send_text(json.dumps({ "frame": encoded }))

            await asyncio.sleep(0.033)   # ~30 fps

    except WebSocketDisconnect:
        pass
    finally:
        cap.release()
```

### `requirements.txt`

```
fastapi==0.111.0
uvicorn[standard]==0.29.0
opencv-python==4.9.0.80
numpy==1.26.4
python-multipart==0.0.9
```

---

## 8. Frontend — Detalle técnico

### `App.jsx` — Estado global

```
estado:
  settings     → objeto JSON completo que se envía al backend
  wsStatus     → "connecting" | "connected" | "disconnected" | "error"
  fps          → número de frames por segundo
  overlayLoaded → bool

funciones:
  updateSetting(key, value)    → actualiza un campo de settings
  updateSettings(partialObj)   → actualiza varios campos a la vez
```

### `VideoFeed.jsx` — WebSocket + stream

```
- useEffect al montar: abre WebSocket a ws://localhost:8000/ws/video
- useEffect al cambiar settings: envía JSON por el WebSocket
  (usa settingsRef para evitar re-crear el WebSocket)
- onmessage: recibe JSON con campo "frame", actualiza imgRef.current.src
- Contador de FPS: incrementa cada frame, reporta cada segundo
- Cleanup al desmontar: ws.close()
```

### `Sidebar.jsx` — Lista de modos

```
CATEGORÍAS = [
  { label: "BÁSICO",      modos: ["camera", "grayscale"] },
  { label: "DETECCIÓN",   modos: ["face_detection", "contours", "motion", "color_detection"] },
  { label: "DIBUJO",      modos: ["draw_shapes", "text_demo"] },
  { label: "FILTROS",     modos: ["blur", "canny"] },
  { label: "ARITMÉTICA",  modos: ["add", "weighted", "subtract", "absdiff"] },
  { label: "BITWISE",     modos: ["bitwise_and", "bitwise_or", "bitwise_xor", "bitwise_not"] },
  { label: "EFECTOS",     modos: ["sketch", "cartoon", "template"] },
]

- Al hacer clic en un modo: llama onModeChange(mode)
- Resalta visualmente el modo activo
- Colapsa/expande categorías al hacer clic en el header
```

### `ControlPanel.jsx` — Controles por modo

| Modo activo | Controles que se muestran |
|---|---|
| `draw_shapes` | Selector de forma, color picker, slider thickness (1–10), toggle filled |
| `blur` | Slider kernel size (1–61, step 2 para mantener impar) |
| `canny` | Slider t1 (0–100), slider t2 (50–300) |
| `weighted` | Slider alpha (0.0–1.0, step 0.01) |
| `color_detection` | Slider hue (0–180), slider hue_range (5–60) |
| `add`, `subtract`, `absdiff` | Componente ImageUploader + estado "overlay cargado" |
| `bitwise_and`, `bitwise_or`, `bitwise_xor` | Componente ImageUploader |
| `bitwise_not`, `camera`, `grayscale`, etc. | Panel vacío con descripción del modo |

### `ImageUploader.jsx`

```
- Input type="file" oculto, botón custom con estilo dark
- Al seleccionar archivo: hace POST a /api/upload-overlay con FormData
- Muestra nombre del archivo y checkmark cuando el servidor confirma
- Si overlayLoaded es false y el modo lo necesita, muestra aviso
```

---

## 9. UI Layout y Dark Theme

### Layout

```
┌─────────────────────────────────────────────────────────────┐
│  TOPBAR                                                     │
│  cvLAB   OpenCV Vision System         ● connected  28 fps  │
├──────────────┬──────────────────────┬──────────────────────┤
│              │                      │                      │
│   SIDEBAR    │     VIDEO FEED       │   CONTROL PANEL      │
│   220px      │     flex: 1          │   280px              │
│              │                      │                      │
│  categorías  │  ┌────────────────┐  │  controles           │
│  colapsables │  │  640 × 480     │  │  específicos         │
│              │  │  <img>         │  │  del modo activo     │
│  modo activo │  └────────────────┘  │                      │
│  resaltado   │  [badge modo]        │  ImageUploader       │
│              │                      │  si corresponde      │
└──────────────┴──────────────────────┴──────────────────────┘
```

### Variables CSS del dark theme

```css
:root {
  /* Fondos */
  --bg-app:       #060b0f;   /* fondo de toda la app */
  --bg-surface:   #0b1520;   /* panels y sidebar */
  --bg-surface2:  #0f1d2a;   /* hover states, inputs */
  --bg-topbar:    #070e15;   /* barra superior */

  /* Bordes */
  --border:       #1a3044;
  --border-dim:   #112030;

  /* Colores de acento */
  --accent:       #00ff88;   /* verde neon — acciones primarias */
  --accent-dim:   #00cc6a;   /* hover del acento */
  --accent2:      #00d4ff;   /* cyan — información, badges */
  --danger:       #ff3d5a;   /* errores */
  --warning:      #ffaa00;   /* advertencias */

  /* Texto */
  --text:         #b8cdd8;   /* texto principal */
  --text-dim:     #4a6678;   /* texto secundario */
  --text-bright:  #e0eef8;   /* texto destacado */

  /* Fuentes */
  --font-mono:    "JetBrains Mono", monospace;   /* labels técnicos, código */
  --font-ui:      "Rajdhani", sans-serif;        /* headings, categorías */
}
```

### Fuentes (cargar en index.html)

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Rajdhani:wght@500;600;700&display=swap" rel="stylesheet">
```

---

## 10. Settings JSON — Contrato de datos

Este es el objeto completo con todos los campos posibles. No todos se usan en todos los modos;
el backend simplemente ignora los campos no relevantes para el modo activo.

```json
{
  "mode":        "draw_shapes",   // string — modo activo
  "shape":       "rectangle",     // rectangle | circle | line | triangle | ellipse | polygon | all
  "color":       "#00ff88",       // hex color — para formas y texto
  "thickness":   2,               // int 1–10 — grosor de línea
  "filled":      false,           // bool — forma rellena o solo borde
  "alpha":       0.5,             // float 0.0–1.0 — para addWeighted
  "ksize":       15,              // int impar 1–61 — kernel blur
  "canny_t1":    50,              // int 0–100 — umbral inferior Canny
  "canny_t2":    150,             // int 50–300 — umbral superior Canny
  "hue":         60,              // int 0–180 — tono HSV para detección de color
  "hue_range":   30               // int 5–60 — tolerancia del hue
}
```

---

## 11. Fases de construcción

### Fase 1 — Backend: WebSocket + cámara raw

**Objetivo:** Ver el stream de la cámara en el browser sin ningún procesamiento.

Tareas:
- Crear `main.py` con FastAPI y CORS
- Implementar `/ws/video` que capture de `cv2.VideoCapture(0)` y transmita frames base64
- Crear `requirements.txt` e instalar dependencias
- Probar el stream con una página HTML mínima (sin React aún)

Verificación: abrir un cliente WebSocket (wscat, Postman, o HTML simple) y ver los frames llegar.

---

### Fase 2 — Frontend: Layout + VideoFeed conectado

**Objetivo:** Ver la cámara en la app React.

Tareas:
- Inicializar proyecto Vite + React
- Crear `App.jsx` con layout de 3 columnas
- Crear `VideoFeed.jsx` con WebSocket y `<img>`
- Aplicar variables CSS del dark theme en `App.css`
- Verificar FPS counter en el TopBar

Verificación: ver la cámara en tiempo real en `localhost:5173`.

---

### Fase 3 — Modos de dibujo + detección facial

**Objetivo:** Los primeros modos funcionando con controles.

Tareas:
- Crear `processor.py` con `process_frame()`
- Implementar modos: `camera`, `grayscale`, `face_detection`, `draw_shapes`, `text_demo`
- Crear `Sidebar.jsx` con las categorías y modos
- Crear `ControlPanel.jsx` con controles para `draw_shapes` (shape, color, thickness, filled)
- Conectar el envío de settings por WebSocket al cambiar de modo

Verificación: cambiar entre modos desde la sidebar y ver el resultado en el video.

---

### Fase 4 — Filtros

**Objetivo:** Todos los filtros de imagen funcionando con sus sliders.

Tareas:
- Añadir modos a `processor.py`: `blur`, `canny`, `contours`, `motion`
- Añadir controles al `ControlPanel`: sliders para ksize, canny_t1, canny_t2
- Verificar que los sliders actualicen el stream en tiempo real

Verificación: mover el slider de blur y ver el efecto instantáneamente en el video.

---

### Fase 5 — Aritmética de imágenes

**Objetivo:** Todos los modos de aritmética con upload de overlay.

Tareas:
- Crear `ImageUploader.jsx` con POST a `/api/upload-overlay`
- Implementar endpoint `POST /api/upload-overlay` en `main.py`
- Añadir modos a `processor.py`: `add`, `weighted`, `subtract`, `absdiff`
- Slider de alpha para el modo `weighted`
- Mostrar aviso en el ControlPanel cuando el modo requiere overlay pero no hay cargado

Verificación: subir una imagen, activar `weighted`, mover el slider de alpha y ver el blend.

---

### Fase 6 — Bitwise + Efectos creativos

**Objetivo:** Completar todos los modos.

Tareas:
- Añadir modos: `bitwise_and`, `bitwise_or`, `bitwise_xor`, `bitwise_not`
- Añadir modos: `sketch`, `cartoon`, `color_detection`, `template`
- Sliders de hue y hue_range para `color_detection`
- Verificar todos los modos uno por uno

Verificación: todos los modos del sidebar funcionan sin errores.

---

### Fase 7 — Polish y UX

**Objetivo:** App presentable y agradable de usar.

Tareas:
- Animación de transición al cambiar de modo (fade del badge)
- Sidebar con animación de colapso/expansión de categorías
- Indicador visual cuando overlay está cargado vs faltante
- Botón de snapshot: capturar el frame actual y descargarlo como imagen
- Tooltip en cada modo explicando qué hace
- README con instrucciones de instalación

---

## 12. Dependencias e Instalación

### Backend

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate     # Linux/Mac
venv\Scripts\activate        # Windows

# Instalar dependencias
pip install -r requirements.txt

# Arrancar servidor
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**`requirements.txt`:**
```
fastapi==0.111.0
uvicorn[standard]==0.29.0
opencv-python==4.9.0.80
numpy==1.26.4
python-multipart==0.0.9
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

**`package.json` (dependencias):**
```json
{
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.0",
    "vite": "^5.3.0"
  }
}
```

**`vite.config.js`** (proxy para evitar CORS en desarrollo):
```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000',
      '/ws': { target: 'ws://localhost:8000', ws: true }
    }
  }
})
```

> Con el proxy de Vite configurado, el frontend puede llamar a `/api/upload-overlay`
> y `ws://localhost:5173/ws/video` sin problemas de CORS.

### Requisitos del sistema

- Python 3.10 o superior
- Node.js 18 o superior
- Webcam conectada y con permisos
- En Linux puede ser necesario: `sudo apt install libgl1-mesa-glx`

---

## 13. Ideas de Extensión Futura

Una vez que el proyecto base esté listo, estas son las extensiones más interesantes:

| Idea | Tecnología adicional | Complejidad |
|---|---|---|
| Detección de manos y gestos | MediaPipe | Media |
| Detección de objetos en tiempo real | YOLOv8 + Ultralytics | Media-Alta |
| Estimación de pose corporal | MediaPipe Pose | Media |
| Reconocimiento facial (quién eres) | face_recognition lib | Alta |
| Fondo virtual (background blur) | MediaPipe Selfie Segmentation | Media |
| Detección de QR y códigos de barras | pyzbar | Baja |
| Lectura de texto en pantalla (OCR) | Tesseract + pytesseract | Media |
| Histograma de colores en tiempo real | cv2.calcHist | Baja |
| Guardar video procesado | cv2.VideoWriter | Baja |
| Múltiples cámaras simultáneas | múltiples `VideoCapture` | Alta |

---

*Documento generado como guía de desarrollo. Actualizar a medida que avance el proyecto.*
