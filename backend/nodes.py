import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class TelescopeNode:
    id: str
    latitude: float
    longitude: float
    status: str

    def to_dict(self) -> dict:
        return asdict(self)


_NODES = [
    TelescopeNode(id="node-alpha", latitude=21.0285, longitude=105.8542, status="active"),
    TelescopeNode(id="node-beta", latitude=34.0522, longitude=-118.2437, status="active"),
    TelescopeNode(id="node-gamma", latitude=-33.8688, longitude=151.2093, status="inactive"),
]

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
CONTRIBUTED_NODES_FILE = DATA_DIR / "contributed_nodes.json"


def _ensure_contributed_nodes_store() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not CONTRIBUTED_NODES_FILE.exists():
        CONTRIBUTED_NODES_FILE.write_text("[]", encoding="utf-8")


def _read_contributed_nodes() -> list[dict]:
    _ensure_contributed_nodes_store()
    try:
        return json.loads(CONTRIBUTED_NODES_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def _write_contributed_nodes(nodes: list[dict]) -> None:
    CONTRIBUTED_NODES_FILE.write_text(json.dumps(nodes, indent=2), encoding="utf-8")


def get_nodes() -> list[dict]:
    base_nodes = [node.to_dict() for node in _NODES]
    return [*base_nodes, *_read_contributed_nodes()]


def get_active_nodes() -> list[dict]:
    return [node for node in get_nodes() if node["status"] == "active"]


def add_or_update_contributed_node(
    node_id: str,
    latitude: float,
    longitude: float,
    owner: str,
    status: str = "active",
) -> dict:
    nodes = _read_contributed_nodes()
    updated_node = {
        "id": node_id,
        "latitude": latitude,
        "longitude": longitude,
        "status": status,
        "owner": owner,
        "source": "contributed",
    }

    replaced = False
    for idx, node in enumerate(nodes):
        if node.get("id") == node_id:
            nodes[idx] = updated_node
            replaced = True
            break

    if not replaced:
        nodes.append(updated_node)

    _write_contributed_nodes(nodes)
    return updated_node
