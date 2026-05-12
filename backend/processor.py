"""
processor.py — Toda la lógica de procesamiento de imagen con OpenCV.

Función pública:
    process_frame(frame, settings, overlay_image=None, prev_frame_ref=None) → (processed_frame, updated_prev_frame)
"""

import cv2
import numpy as np
import math

# ── Haar Cascades (se cargan una sola vez al importar el módulo) ──────────────
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)
eyes_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_eye.xml"
)

# ── Paleta de colores para text_demo y draw_shapes "all" ──────────────────────
COLORS = [
    (0, 255, 136),   # verde neon
    (0, 212, 255),   # cyan
    (255, 61, 90),   # rojo rosado
    (255, 170, 0),   # naranja
    (180, 100, 255), # morado
    (255, 255, 100), # amarillo
]


def hex_to_bgr(hex_color: str) -> tuple:
    """Convierte '#RRGGBB' a (B, G, R) para OpenCV."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return (0, 255, 136)  # fallback: verde neon
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return (b, g, r)


def draw_label(frame, text, pos=(15, 30), color=(0, 255, 136)):
    """Dibuja una etiqueta de texto con fondo semi-transparente."""
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.65
    thickness = 2
    (tw, th), baseline = cv2.getTextSize(text, font, scale, thickness)
    x, y = pos
    # Fondo oscuro
    overlay = frame.copy()
    cv2.rectangle(overlay, (x - 5, y - th - 8), (x + tw + 8, y + baseline + 5), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
    cv2.putText(frame, text, (x, y), font, scale, color, thickness, cv2.LINE_AA)


def draw_no_overlay(frame):
    """Muestra un aviso de que se requiere una imagen de overlay."""
    h, w = frame.shape[:2]
    darkened = (frame * 0.3).astype(np.uint8)
    cv2.putText(
        darkened,
        "OVERLAY REQUIRED",
        (w // 2 - 180, h // 2 - 15),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.0,
        (0, 100, 255),
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        darkened,
        "Upload an image in the control panel",
        (w // 2 - 220, h // 2 + 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (100, 160, 200),
        1,
        cv2.LINE_AA,
    )
    return darkened


# ══════════════════════════════════════════════════════════════════════════════
#  FUNCIÓN PRINCIPAL
# ══════════════════════════════════════════════════════════════════════════════

def process_frame(frame, settings, overlay_image=None, prev_frame=None):
    """
    Procesa un frame según los settings actuales.

    Args:
        frame:         Frame BGR de la cámara (640×480).
        settings:      Dict con las configuraciones del usuario.
        overlay_image: Imagen de overlay (puede ser None).
        prev_frame:    Frame anterior en escala de grises (para motion detection).

    Returns:
        (result, new_prev_frame):  Frame procesado y frame gris actualizado.
    """
    mode = settings.get("mode", "camera")
    result = frame.copy()
    h, w = frame.shape[:2]
    new_prev = prev_frame  # por defecto mantener el anterior

    # ── 1. Camera (raw) ──────────────────────────────────────────────────────
    if mode == "camera":
        draw_label(result, "MODE: Camera (Raw)")

    # ── 2. Grayscale ─────────────────────────────────────────────────────────
    elif mode == "grayscale":
        gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
        result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        draw_label(result, "MODE: Grayscale")

    # ── 3. Face Detection ────────────────────────────────────────────────────
    elif mode == "face_detection":
        gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40)
        )
        for (x, y, fw, fh) in faces:
            cv2.rectangle(result, (x, y), (x + fw, y + fh), (0, 255, 80), 2)
            cv2.putText(
                result, "Rostro", (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 80), 2, cv2.LINE_AA,
            )
            # Detección de ojos dentro de la cara
            roi_gray = gray[y : y + fh, x : x + fw]
            eyes = eyes_cascade.detectMultiScale(roi_gray, 1.1, 4)
            for (ex, ey, ew, eh) in eyes:
                center = (x + ex + ew // 2, y + ey + eh // 2)
                cv2.circle(result, center, ew // 2, (0, 180, 255), 1)
        draw_label(result, f"MODE: Face Detection | Faces: {len(faces)}")

    # ── 4. Draw Shapes ───────────────────────────────────────────────────────
    elif mode == "draw_shapes":
        shape = settings.get("shape", "rectangle")
        color = hex_to_bgr(settings.get("color", "#00ff88"))
        thickness = int(settings.get("thickness", 2))
        filled = settings.get("filled", False)
        t = -1 if filled else thickness
        cx, cy = w // 2, h // 2

        if shape == "rectangle" or shape == "all":
            cv2.rectangle(result, (cx - 100, cy - 70), (cx + 100, cy + 70), color if shape != "all" else COLORS[0], t)
        if shape == "circle" or shape == "all":
            offset_x = 180 if shape == "all" else 0
            cv2.circle(result, (cx + offset_x, cy), 60, color if shape != "all" else COLORS[1], t)
        if shape == "line" or shape == "all":
            c = color if shape != "all" else COLORS[2]
            offset_y = -120 if shape == "all" else 0
            cv2.line(result, (cx - 120, cy + offset_y - 40), (cx + 120, cy + offset_y + 40), c, thickness)
            cv2.line(result, (cx - 120, cy + offset_y + 40), (cx + 120, cy + offset_y - 40), c, thickness)
            cv2.line(result, (cx, cy + offset_y - 50), (cx, cy + offset_y + 50), c, thickness)
        if shape == "triangle" or shape == "all":
            c = color if shape != "all" else COLORS[3]
            offset_x = -180 if shape == "all" else 0
            pts = np.array([
                [cx + offset_x, cy - 70],
                [cx + offset_x - 80, cy + 50],
                [cx + offset_x + 80, cy + 50],
            ], np.int32)
            if filled and shape != "all":
                cv2.fillPoly(result, [pts], c)
            else:
                cv2.polylines(result, [pts], True, c, thickness)
        if shape == "ellipse" or shape == "all":
            c = color if shape != "all" else COLORS[4]
            offset_y = 120 if shape == "all" else 0
            cv2.ellipse(result, (cx - 80, cy + offset_y), (90, 50), 0, 0, 360, c, t)
        if shape == "polygon" or shape == "all":
            c = color if shape != "all" else COLORS[5]
            offset_x = 80 if shape == "all" else 0
            offset_y = 120 if shape == "all" else 0
            n_sides = 6
            pts = []
            for i in range(n_sides):
                angle = 2 * math.pi * i / n_sides - math.pi / 2
                px = int(cx + offset_x + 55 * math.cos(angle))
                py = int(cy + offset_y + 55 * math.sin(angle))
                pts.append([px, py])
            pts = np.array(pts, np.int32)
            if filled and shape != "all":
                cv2.fillPoly(result, [pts], c)
            else:
                cv2.polylines(result, [pts], True, c, thickness)

        draw_label(result, f"MODE: Draw Shapes | {shape}")

    # ── 5. Text Demo ─────────────────────────────────────────────────────────
    elif mode == "text_demo":
        fonts = [
            (cv2.FONT_HERSHEY_SIMPLEX,        "SIMPLEX"),
            (cv2.FONT_HERSHEY_PLAIN,          "PLAIN"),
            (cv2.FONT_HERSHEY_DUPLEX,         "DUPLEX"),
            (cv2.FONT_HERSHEY_COMPLEX,        "COMPLEX"),
            (cv2.FONT_HERSHEY_TRIPLEX,        "TRIPLEX"),
            (cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, "SCRIPT"),
        ]
        for i, ((font, name), color) in enumerate(zip(fonts, COLORS)):
            cv2.putText(
                result, f"[{name}] Hello OpenCV!",
                (20, 75 + i * 60), font, 0.85, color, 2, cv2.LINE_AA,
            )
        draw_label(result, "MODE: Text Demo (cv2.putText)")

    # ── 6. Blur ──────────────────────────────────────────────────────────────
    elif mode == "blur":
        ksize = int(settings.get("ksize", 15))
        ksize = max(1, ksize | 1)  # garantizar impar
        result = cv2.GaussianBlur(result, (ksize, ksize), 0)
        draw_label(result, f"MODE: Gaussian Blur | kernel={ksize}")

    # ── 7. Canny ─────────────────────────────────────────────────────────────
    elif mode == "canny":
        t1 = int(settings.get("canny_t1", 50))
        t2 = int(settings.get("canny_t2", 150))
        gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, t1, t2)
        result = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        draw_label(result, f"MODE: Canny Edges | t1={t1} t2={t2}")

    # ── 8. Contours ──────────────────────────────────────────────────────────
    elif mode == "contours":
        gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        _, thresh = cv2.threshold(blurred, 100, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(result, contours, -1, (0, 255, 0), 1)
        draw_label(result, f"MODE: Contours | Count: {len(contours)}")

    # ── 9. Add ───────────────────────────────────────────────────────────────
    elif mode == "add":
        if overlay_image is None:
            result = draw_no_overlay(frame)
        else:
            overlay = cv2.resize(overlay_image, (w, h))
            result = cv2.add(frame, overlay)
            draw_label(result, "MODE: cv2.add()")

    # ── 10. Weighted ─────────────────────────────────────────────────────────
    elif mode == "weighted":
        if overlay_image is None:
            result = draw_no_overlay(frame)
        else:
            alpha = float(settings.get("alpha", 0.5))
            beta = 1.0 - alpha
            overlay = cv2.resize(overlay_image, (w, h))
            result = cv2.addWeighted(frame, alpha, overlay, beta, 0)
            draw_label(result, f"MODE: addWeighted | alpha={alpha:.2f}")

    # ── 11. Subtract ─────────────────────────────────────────────────────────
    elif mode == "subtract":
        if overlay_image is None:
            result = draw_no_overlay(frame)
        else:
            overlay = cv2.resize(overlay_image, (w, h))
            result = cv2.subtract(frame, overlay)
            draw_label(result, "MODE: cv2.subtract()")

    # ── 12. Absdiff ──────────────────────────────────────────────────────────
    elif mode == "absdiff":
        if overlay_image is None:
            result = draw_no_overlay(frame)
        else:
            overlay = cv2.resize(overlay_image, (w, h))
            result = cv2.absdiff(frame, overlay)
            draw_label(result, "MODE: cv2.absdiff()")

    # ── 13. Bitwise AND ──────────────────────────────────────────────────────
    elif mode == "bitwise_and":
        if overlay_image is None:
            result = draw_no_overlay(frame)
        else:
            overlay = cv2.resize(overlay_image, (w, h))
            gray_ov = cv2.cvtColor(overlay, cv2.COLOR_BGR2GRAY)
            _, mask = cv2.threshold(gray_ov, 50, 255, cv2.THRESH_BINARY)
            result = cv2.bitwise_and(frame, frame, mask=mask)
            draw_label(result, "MODE: bitwise_and")

    # ── 14. Bitwise OR ───────────────────────────────────────────────────────
    elif mode == "bitwise_or":
        if overlay_image is None:
            result = draw_no_overlay(frame)
        else:
            overlay = cv2.resize(overlay_image, (w, h))
            result = cv2.bitwise_or(frame, overlay)
            draw_label(result, "MODE: bitwise_or")

    # ── 15. Bitwise XOR ──────────────────────────────────────────────────────
    elif mode == "bitwise_xor":
        if overlay_image is None:
            result = draw_no_overlay(frame)
        else:
            overlay = cv2.resize(overlay_image, (w, h))
            result = cv2.bitwise_xor(frame, overlay)
            draw_label(result, "MODE: bitwise_xor")

    # ── 16. Bitwise NOT ──────────────────────────────────────────────────────
    elif mode == "bitwise_not":
        result = cv2.bitwise_not(frame)
        draw_label(result, "MODE: bitwise_not (Inverted)")

    # ── 17. Color Detection ──────────────────────────────────────────────────
    elif mode == "color_detection":
        hue = int(settings.get("hue", 60))
        hue_range = int(settings.get("hue_range", 30))
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower = np.array([max(0, hue - hue_range), 50, 50])
        upper = np.array([min(180, hue + hue_range), 255, 255])
        mask = cv2.inRange(hsv, lower, upper)
        detected = cv2.bitwise_and(frame, frame, mask=mask)
        darkened = (frame * 0.2).astype(np.uint8)
        mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        result = np.where(mask_3ch > 0, detected, darkened)
        draw_label(result, f"MODE: Color Detection | hue={hue} range={hue_range}")

    # ── 18. Motion Detection ─────────────────────────────────────────────────
    elif mode == "motion":
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)
        motion_count = 0

        if prev_frame is not None:
            diff = cv2.absdiff(prev_frame, gray)
            _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
            thresh = cv2.dilate(thresh, None, iterations=2)
            contours, _ = cv2.findContours(
                thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            for c in contours:
                if cv2.contourArea(c) > 500:
                    x, y, cw, ch = cv2.boundingRect(c)
                    cv2.rectangle(result, (x, y), (x + cw, y + ch), (0, 255, 0), 2)
                    motion_count += 1

        new_prev = gray
        draw_label(result, f"MODE: Motion Detection | Zones: {motion_count}")

    # ── 19. Template Matching ────────────────────────────────────────────────
    elif mode == "template":
        gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
        th, tw_t = h // 6, w // 6
        ty, tx = h // 2 - th // 2, w // 2 - tw_t // 2
        template = gray[ty : ty + th, tx : tx + tw_t]

        res_match = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res_match)

        # Template region (azul)
        cv2.rectangle(result, (tx, ty), (tx + tw_t, ty + th), (255, 0, 0), 2)
        # Best match (rojo)
        cv2.rectangle(
            result, max_loc,
            (max_loc[0] + tw_t, max_loc[1] + th),
            (0, 0, 255), 3,
        )
        draw_label(result, f"MODE: Template Matching | Score: {max_val:.2f}")

    # ── 20. Sketch ───────────────────────────────────────────────────────────
    elif mode == "sketch":
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        inv = cv2.bitwise_not(gray)
        blurred_inv = cv2.GaussianBlur(inv, (21, 21), 0)
        sketch = cv2.divide(gray, cv2.bitwise_not(blurred_inv), scale=256.0)
        result = cv2.cvtColor(sketch, cv2.COLOR_GRAY2BGR)
        draw_label(result, "MODE: Pencil Sketch")

    # ── 21. Cartoon ──────────────────────────────────────────────────────────
    elif mode == "cartoon":
        smooth = cv2.bilateralFilter(frame, 9, 75, 75)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur = cv2.medianBlur(gray, 5)
        edges = cv2.adaptiveThreshold(
            blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 2
        )
        edges_3ch = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        result = cv2.bitwise_and(smooth, edges_3ch)
        draw_label(result, "MODE: Cartoon Effect")

    # ── Fallback ─────────────────────────────────────────────────────────────
    else:
        draw_label(result, f"MODE: {mode} (unknown)", color=(0, 100, 255))

    return result, new_prev
