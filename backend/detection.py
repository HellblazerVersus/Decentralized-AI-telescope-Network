import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import cv2
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
IMAGES_DIR = DATA_DIR / "images"
PROCESSED_DIR = DATA_DIR / "processed"
CAPTURES_FILE = DATA_DIR / "captures.json"
DETECTIONS_FILE = DATA_DIR / "detections.json"


def ensure_data_store() -> None:
    """Create required local data directories and JSON indexes."""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    if not CAPTURES_FILE.exists():
        CAPTURES_FILE.write_text("[]", encoding="utf-8")
    if not DETECTIONS_FILE.exists():
        DETECTIONS_FILE.write_text("[]", encoding="utf-8")


def _read_json(path: Path) -> list[dict]:
    ensure_data_store()
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def _write_json(path: Path, data: list[dict]) -> None:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _simulate_sky(node_id: str, capture_index: int) -> np.ndarray:
    """Generate a synthetic sky frame with stars and a moving object."""
    height, width = 480, 640
    image = np.zeros((height, width, 3), dtype=np.uint8)

    rng_seed = abs(hash((node_id, capture_index))) % (2**32)
    rng = np.random.default_rng(rng_seed)

    star_count = 90
    xs = rng.integers(0, width, size=star_count)
    ys = rng.integers(0, height, size=star_count)
    brightness = rng.integers(120, 210, size=star_count)

    for x, y, b in zip(xs, ys, brightness):
        radius = int(rng.integers(1, 3))
        cv2.circle(image, (int(x), int(y)), radius, (int(b), int(b), int(b)), -1)

    offset = abs(hash(node_id)) % 97
    moving_x = int((capture_index * 37 + offset) % width)
    moving_y = int((capture_index * 21 + offset // 2) % height)
    cv2.circle(image, (moving_x, moving_y), 7, (255, 255, 255), -1)

    return image


def _detect_bright_objects(image: np.ndarray) -> tuple[np.ndarray, list[dict]]:
    """Find bright regions and draw bounding boxes for detected objects."""
    annotated = image.copy()
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, threshold = cv2.threshold(blurred, 215, 255, cv2.THRESH_BINARY)

    contours, _ = cv2.findContours(threshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    detections: list[dict] = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 8 or area > 2000:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(
            annotated,
            "Object",
            (x, max(16, y - 6)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 255, 0),
            1,
            cv2.LINE_AA,
        )
        detections.append({"x": int(x), "y": int(y), "w": int(w), "h": int(h), "area": float(area)})

    return annotated, detections


def run_capture(nodes: list[dict]) -> list[dict]:
    """Simulate capture across active nodes, process images, and persist metadata."""
    ensure_data_store()
    captures = _read_json(CAPTURES_FILE)
    detections = _read_json(DETECTIONS_FILE)

    capture_index = len(captures) + 1
    timestamp = datetime.now(timezone.utc).isoformat()

    session_results: list[dict] = []

    for node in nodes:
        if node["status"] != "active":
            continue

        image_id = str(uuid4())
        raw_filename = f"{image_id}_raw.jpg"
        processed_filename = f"{image_id}_processed.jpg"

        raw_frame = _simulate_sky(node["id"], capture_index)
        processed_frame, found_objects = _detect_bright_objects(raw_frame)

        cv2.imwrite(str(IMAGES_DIR / raw_filename), raw_frame)
        cv2.imwrite(str(PROCESSED_DIR / processed_filename), processed_frame)

        capture_record = {
            "id": image_id,
            "node_id": node["id"],
            "captured_at": timestamp,
            "raw_path": f"images/{raw_filename}",
            "processed_path": f"processed/{processed_filename}",
            "detection_count": len(found_objects),
        }
        captures.append(capture_record)
        session_results.append(capture_record)

        for obj in found_objects:
            detections.append(
                {
                    "id": str(uuid4()),
                    "image_id": image_id,
                    "node_id": node["id"],
                    "captured_at": timestamp,
                    "bbox": obj,
                }
            )

    _write_json(CAPTURES_FILE, captures)
    _write_json(DETECTIONS_FILE, detections)

    return session_results


def list_images() -> list[dict]:
    captures = _read_json(CAPTURES_FILE)
    return sorted(captures, key=lambda item: item["captured_at"], reverse=True)


def list_detections() -> list[dict]:
    detections = _read_json(DETECTIONS_FILE)
    return sorted(detections, key=lambda item: item["captured_at"], reverse=True)


def get_image_by_id(image_id: str) -> dict | None:
    for image in _read_json(CAPTURES_FILE):
        if image["id"] == image_id:
            return image
    return None


def process_uploaded_image(node: dict, image_bytes: bytes, original_filename: str) -> dict:
    """Process an uploaded astronomy image and persist the raw and processed versions."""
    ensure_data_store()
    captures = _read_json(CAPTURES_FILE)
    detections = _read_json(DETECTIONS_FILE)

    image_id = str(uuid4())
    timestamp = datetime.now(timezone.utc).isoformat()

    suffix = Path(original_filename or "upload.jpg").suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}:
        suffix = ".jpg"

    raw_filename = f"{image_id}_raw{suffix}"
    processed_filename = f"{image_id}_processed.jpg"

    np_bytes = np.frombuffer(image_bytes, dtype=np.uint8)
    raw_frame = cv2.imdecode(np_bytes, cv2.IMREAD_COLOR)
    if raw_frame is None:
        raise ValueError("Unsupported image format or empty image data")

    processed_frame, found_objects = _detect_bright_objects(raw_frame)

    cv2.imwrite(str(IMAGES_DIR / raw_filename), raw_frame)
    cv2.imwrite(str(PROCESSED_DIR / processed_filename), processed_frame)

    capture_record = {
        "id": image_id,
        "node_id": node["id"],
        "captured_at": timestamp,
        "raw_path": f"images/{raw_filename}",
        "processed_path": f"processed/{processed_filename}",
        "detection_count": len(found_objects),
        "source": "contributed",
    }
    captures.append(capture_record)

    for obj in found_objects:
        detections.append(
            {
                "id": str(uuid4()),
                "image_id": image_id,
                "node_id": node["id"],
                "captured_at": timestamp,
                "bbox": obj,
                "source": "contributed",
            }
        )

    _write_json(CAPTURES_FILE, captures)
    _write_json(DETECTIONS_FILE, detections)

    return capture_record
