"""
main.py — FastAPI application for OpenCV Vision Lab.

Endpoints:
    WS  /ws/video          — Bidirectional: send frames, receive settings
    POST /api/upload-overlay — Upload overlay image for arithmetic/bitwise modes
    GET  /api/health        — Health check
"""

import asyncio
import base64
import json

import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

from processor import process_frame
from plot_runner import generate_plot
from pydantic import BaseModel
from typing import List, Optional

class PlotRequest(BaseModel):
    plot_type: str
    x_data: List[float]
    y_data: Optional[List[float]] = None
    fmt: Optional[str] = None

# ── FastAPI App ───────────────────────────────────────────────────────────────

app = FastAPI(title="OpenCV Vision Lab", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Global state ─────────────────────────────────────────────────────────────

overlay_image = None   # Imagen de overlay cargada (ndarray o None)
prev_frame = None      # Frame anterior para motion detection


# ── Health check ─────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "overlay_loaded": overlay_image is not None,
    }


# ── Upload overlay ───────────────────────────────────────────────────────────

@app.post("/api/upload-overlay")
async def upload_overlay(file: UploadFile = File(...)):
    global overlay_image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        return {"status": "error", "message": "Could not decode image"}

    overlay_image = img
    return {
        "status": "ok",
        "filename": file.filename,
        "shape": list(img.shape),
    }

# ── Generate Plot ────────────────────────────────────────────────────────────

@app.post("/api/plot")
async def create_plot(req: PlotRequest):
    try:
        b64_image = generate_plot(
            plot_type=req.plot_type,
            x_data=req.x_data,
            y_data=req.y_data,
            fmt=req.fmt
        )
        return {"status": "ok", "image": b64_image}
    except Exception as e:
        return {"status": "error", "message": str(e)}



# ── WebSocket video stream ──────────────────────────────────────────────────

@app.websocket("/ws/video")
async def video_stream(ws: WebSocket):
    global prev_frame
    await ws.accept()
    print("[WS] WebSocket connection accepted")

    # Intentar abrir la cámara con diferentes backends y índices
    cap = None
    backends = [
        ("DEFAULT", cv2.CAP_ANY),
        ("MSMF", cv2.CAP_MSMF),
        ("DSHOW", cv2.CAP_DSHOW),
    ]
    for cam_index in [0, 1]:
        for backend_name, backend in backends:
            print(f"[CAM] Trying camera index {cam_index} with {backend_name}...")
            try:
                test_cap = cv2.VideoCapture(cam_index, backend)
                if test_cap.isOpened():
                    ret, test_frame = test_cap.read()
                    if ret and test_frame is not None:
                        print(f"[CAM] ✓ Camera {cam_index} ({backend_name}) opened! Frame: {test_frame.shape}")
                        cap = test_cap
                        break
                    else:
                        print(f"[CAM] ✗ Camera {cam_index} ({backend_name}) opened but can't read")
                        test_cap.release()
                else:
                    print(f"[CAM] ✗ Camera {cam_index} ({backend_name}) failed to open")
                    test_cap.release()
            except Exception as e:
                print(f"[CAM] ✗ Camera {cam_index} ({backend_name}) error: {e}")
        if cap is not None:
            break

    if cap is None:
        error_msg = "No camera found. Make sure your webcam is connected and not used by another app."
        print(f"[CAM] ERROR: {error_msg}")
        await ws.send_text(json.dumps({"error": error_msg}))
        await ws.close()
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    settings = {"mode": "camera"}
    frame_count = 0

    try:
        while True:
            # 1. Intentar recibir settings del frontend (non-blocking, 5ms timeout)
            try:
                data = await asyncio.wait_for(ws.receive_text(), timeout=0.005)
                new_settings = json.loads(data)
                if isinstance(new_settings, dict):
                    settings = new_settings
                    print(f"[WS] Settings updated: mode={settings.get('mode')}")
            except asyncio.TimeoutError:
                pass
            except json.JSONDecodeError:
                pass

            # 2. Capturar frame
            ret, frame = cap.read()
            if not ret:
                print("[CAM] Warning: Failed to read frame, retrying...")
                await asyncio.sleep(0.1)
                continue

            # Espejo horizontal
            frame = cv2.flip(frame, 1)

            # 3. Procesar
            processed, prev_frame = process_frame(
                frame, settings, overlay_image, prev_frame
            )

            # 4. Codificar a JPEG base64 y enviar
            _, buffer = cv2.imencode(
                ".jpg", processed, [cv2.IMWRITE_JPEG_QUALITY, 80]
            )
            encoded = base64.b64encode(buffer).decode("utf-8")
            await ws.send_text(json.dumps({"frame": encoded}))

            frame_count += 1
            if frame_count % 100 == 0:
                print(f"[STREAM] Sent {frame_count} frames")

            # ~30 fps
            await asyncio.sleep(0.033)

    except WebSocketDisconnect:
        print("[WS] Client disconnected")
    except Exception as e:
        print(f"[WS] Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        cap.release()
        print(f"[CAM] Camera released after {frame_count} frames")


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
