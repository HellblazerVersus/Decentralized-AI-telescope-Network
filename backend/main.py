from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.detection import (
    DATA_DIR,
    ensure_data_store,
    get_image_by_id,
    list_detections,
    list_images,
    process_uploaded_image,
    run_capture,
)
from backend.nodes import add_or_update_contributed_node, get_nodes


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = PROJECT_ROOT / "frontend"

app = FastAPI(title="Decentralized AI Telescope Network (DAITN)", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ensure_data_store()

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
app.mount("/data", StaticFiles(directory=DATA_DIR), name="data")


@app.get("/")
def read_index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/nodes")
def get_telescope_nodes() -> list[dict]:
    return get_nodes()


@app.post("/capture")
def capture_from_nodes() -> dict:
    captures = run_capture(get_nodes())
    return {"captured": captures, "count": len(captures)}


@app.get("/images")
def get_images() -> list[dict]:
    return list_images()


@app.get("/images/{image_id}")
def get_image(image_id: str, kind: str = Query(default="processed", pattern="^(raw|processed)$")) -> FileResponse:
    image = get_image_by_id(image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="Image not found")

    path_key = "processed_path" if kind == "processed" else "raw_path"
    image_path = DATA_DIR / image[path_key]
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image file not found")

    return FileResponse(image_path)


@app.get("/detections")
def get_detection_results() -> list[dict]:
    return list_detections()


@app.post("/contribute-image")
async def contribute_image(
    owner: str = Form(...),
    node_id: str = Form(...),
    latitude: float = Form(...),
    longitude: float = Form(...),
    image: UploadFile = File(...),
) -> dict:
    if not owner.strip() or not node_id.strip():
        raise HTTPException(status_code=400, detail="Owner and node ID are required")
    if latitude < -90 or latitude > 90 or longitude < -180 or longitude > 180:
        raise HTTPException(status_code=400, detail="Invalid coordinates")

    contributed_node = add_or_update_contributed_node(
        node_id=node_id.strip(),
        latitude=latitude,
        longitude=longitude,
        owner=owner.strip(),
        status="active",
    )

    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Image file is empty")

    try:
        capture_record = process_uploaded_image(contributed_node, image_bytes, image.filename or "upload.jpg")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "message": "Contribution accepted",
        "node": contributed_node,
        "capture": capture_record,
    }
