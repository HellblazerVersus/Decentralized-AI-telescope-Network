# DAITN - Decentralized AI Telescope Network

Local full-stack prototype of a decentralized telescope network with simulated AI detection.

## Stack

- Backend: FastAPI
- Frontend: HTML, CSS, Vanilla JavaScript
- Vision processing: OpenCV
- Python environment and dependency management: uv
- Storage: local JSON files and image folders

## Run Locally

1. Install dependencies:

	```bash
	uv sync
	```

2. Start the app:

	```bash
	uv run python main.py
	```

3. Open:

	http://127.0.0.1:8000

## Added Contribution Flow

- Astronomers / telescope holders can upload sky images from the dashboard.
- Upload includes node ID and latitude/longitude.
- Backend processes uploaded images and updates the world map with contributed nodes.

# daitn2
