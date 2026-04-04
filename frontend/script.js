const state = {
  nodes: [],
  images: [],
  detections: [],
};

function navigateTo(pageName) {
  document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
  document.getElementById(`${pageName}-page`)?.classList.add("active");
  document.querySelector(`[data-page="${pageName}"]`)?.classList.add("active");
  state.currentPage = pageName;
}

const nodesElement = document.getElementById("nodes");
const galleryElement = document.getElementById("gallery");
const detectionsElement = document.getElementById("detections");
const captureButton = document.getElementById("capture-btn");
const captureStatus = document.getElementById("capture-status");
const contributeForm = document.getElementById("contribute-form");
const contributeStatus = document.getElementById("contribute-status");
const gpsBtn = document.getElementById("gps-btn");
const gpsStatus = document.getElementById("gps-status");
const latitudeInput = document.getElementById("latitude");
const longitudeInput = document.getElementById("longitude");
const mapResetBtn = document.getElementById("map-reset-btn");
const mapCanvas = document.getElementById("world-map");

const worldMapImage = new Image();
worldMapImage.src = "/static/world-map.svg";

const mapState = {
  panX: 0,
  panY: 0,
  zoom: 1,
  dragging: false,
  lastX: 0,
  lastY: 0,
  loaded: false,
};

async function fetchJson(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    throw new Error(`Request failed for ${url}`);
  }
  return response.json();
}

function latestDetectionCountByNode() {
  const latestImageByNode = new Map();
  for (const image of state.images) {
    if (!latestImageByNode.has(image.node_id)) {
      latestImageByNode.set(image.node_id, image.id);
    }
  }

  const countByNode = new Map();
  for (const [nodeId, imageId] of latestImageByNode.entries()) {
    const count = state.detections.filter((item) => item.node_id === nodeId && item.image_id === imageId).length;
    countByNode.set(nodeId, count);
  }

  return countByNode;
}

function renderNodes() {
  const detectionCount = latestDetectionCountByNode();

  nodesElement.innerHTML = "";
  for (const node of state.nodes) {
    const count = detectionCount.get(node.id) || 0;
    const card = document.createElement("article");
    card.className = `node-card ${count > 0 ? "detecting" : ""}`;
    card.innerHTML = `
      <span class="badge ${node.status}">${node.status}</span>
      <h3>${node.id}</h3>
      <p>${node.owner ? `Owner: ${node.owner}` : "System telescope node"}</p>
      <p>Lat: ${node.latitude.toFixed(4)} | Lon: ${node.longitude.toFixed(4)}</p>
      <p>Latest detections: <strong>${count}</strong></p>
    `;
    nodesElement.appendChild(card);
  }
}

function renderGallery() {
  galleryElement.innerHTML = "";
  const latest = state.images.slice(0, 12);

  if (latest.length === 0) {
    galleryElement.innerHTML = "<p class='muted'>No images captured yet.</p>";
    return;
  }

  for (const image of latest) {
    const card = document.createElement("figure");
    card.className = "image-card";
    card.innerHTML = `
      <img src="/data/${image.processed_path}" alt="${image.node_id} capture" loading="lazy" />
      <figcaption>
        <strong>${image.node_id}</strong><br />
        ${new Date(image.captured_at).toLocaleString()}<br />
        Detections: ${image.detection_count}
      </figcaption>
      <div class="card-actions">
        <a class="download-btn" href="/images/${image.id}?kind=processed" download>Processed</a>
        <a class="download-btn" href="/images/${image.id}?kind=raw" download>Raw</a>
      </div>
    `;
    galleryElement.appendChild(card);
  }
}

function renderDetections() {
  detectionsElement.innerHTML = "";
  const latest = state.detections.slice(0, 20);

  if (latest.length === 0) {
    detectionsElement.innerHTML = "<p class='muted'>No detections yet.</p>";
    return;
  }

  for (const detection of latest) {
    const { x, y, w, h, area } = detection.bbox;
    const item = document.createElement("div");
    item.className = "detection-item";
    item.innerHTML = `
      <strong>${detection.node_id}</strong> | ${new Date(detection.captured_at).toLocaleString()}<br />
      Image ID: ${detection.image_id}<br />
      Box: (${x}, ${y}, ${w}, ${h}) | Area: ${area.toFixed(1)}
      <div class="card-actions" style="padding: 0.55rem 0 0;">
        <a class="download-btn" href="/images/${detection.image_id}?kind=processed" download>Processed</a>
        <a class="download-btn" href="/images/${detection.image_id}?kind=raw" download>Raw</a>
      </div>
    `;
    detectionsElement.appendChild(item);
  }
}

function projectNode(node, mapWidth, mapHeight) {
  return {
    x: ((node.longitude + 180) / 360) * mapWidth,
    y: ((90 - node.latitude) / 180) * mapHeight,
  };
}

function drawMap() {
  const ctx = mapCanvas.getContext("2d");
  const { width, height } = mapCanvas;
  ctx.clearRect(0, 0, width, height);

  ctx.fillStyle = "#061b2c";
  ctx.fillRect(0, 0, width, height);

  ctx.save();
  ctx.translate(mapState.panX, mapState.panY);
  ctx.scale(mapState.zoom, mapState.zoom);

  if (mapState.loaded) {
    ctx.drawImage(worldMapImage, 0, 0, width, height);
  }

  ctx.strokeStyle = "rgba(200, 230, 245, 0.12)";
  ctx.lineWidth = 1 / mapState.zoom;
  for (let i = 0; i <= 6; i += 1) {
    const y = (i / 6) * height;
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(width, y);
    ctx.stroke();
  }

  const detectionCount = latestDetectionCountByNode();

  for (const node of state.nodes) {
    const point = projectNode(node, width, height);
    const x = point.x;
    const y = point.y;
    const detected = (detectionCount.get(node.id) || 0) > 0;

    if (detected) {
      ctx.fillStyle = "rgba(249, 160, 63, 0.25)";
      ctx.beginPath();
      ctx.arc(x, y, 14, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.fillStyle = node.status === "active" ? "#58d39b" : "#8ea2b6";
    ctx.beginPath();
    ctx.arc(x, y, 5, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#ebf7ff";
    ctx.font = `${12 / mapState.zoom}px Bahnschrift`;
    ctx.fillText(node.id, x + 8 / mapState.zoom, y - 8 / mapState.zoom);
  }

  ctx.restore();
}

function resetMapView() {
  mapState.panX = 0;
  mapState.panY = 0;
  mapState.zoom = 1;
  drawMap();
}

async function refreshDashboard() {
  const [nodes, images, detections] = await Promise.all([
    fetchJson("/nodes"),
    fetchJson("/images"),
    fetchJson("/detections"),
  ]);

  state.nodes = nodes;
  state.images = images;
  state.detections = detections;

  renderNodes();
  renderGallery();
  renderDetections();
  drawMap();
}

captureButton.addEventListener("click", async () => {
  captureButton.disabled = true;
  captureStatus.textContent = "Capturing and processing sky images...";

  try {
    const result = await fetchJson("/capture", { method: "POST" });
    captureStatus.textContent = `Capture complete: ${result.count} images processed.`;
    await refreshDashboard();
  } catch (error) {
    captureStatus.textContent = `Capture failed: ${error.message}`;
  } finally {
    captureButton.disabled = false;
  }
});

mapResetBtn.addEventListener("click", resetMapView);

mapCanvas.addEventListener("pointerdown", (event) => {
  mapState.dragging = true;
  mapState.lastX = event.clientX;
  mapState.lastY = event.clientY;
  mapCanvas.setPointerCapture(event.pointerId);
});

mapCanvas.addEventListener("pointermove", (event) => {
  if (!mapState.dragging) {
    return;
  }

  const deltaX = event.clientX - mapState.lastX;
  const deltaY = event.clientY - mapState.lastY;
  mapState.panX += deltaX;
  mapState.panY += deltaY;
  mapState.lastX = event.clientX;
  mapState.lastY = event.clientY;
  drawMap();
});

mapCanvas.addEventListener("pointerup", (event) => {
  mapState.dragging = false;
  try {
    mapCanvas.releasePointerCapture(event.pointerId);
  } catch {
    // ignore capture release issues
  }
});

mapCanvas.addEventListener("pointerleave", () => {
  mapState.dragging = false;
});

mapCanvas.addEventListener("wheel", (event) => {
  event.preventDefault();
  const scaleFactor = event.deltaY < 0 ? 1.08 : 0.92;
  const nextZoom = Math.min(3, Math.max(0.7, mapState.zoom * scaleFactor));

  const rect = mapCanvas.getBoundingClientRect();
  const mouseX = event.clientX - rect.left;
  const mouseY = event.clientY - rect.top;
  const worldX = (mouseX - mapState.panX) / mapState.zoom;
  const worldY = (mouseY - mapState.panY) / mapState.zoom;

  mapState.panX = mouseX - worldX * nextZoom;
  mapState.panY = mouseY - worldY * nextZoom;
  mapState.zoom = nextZoom;
  drawMap();
}, { passive: false });

gpsBtn.addEventListener("click", (event) => {
  event.preventDefault();
  gpsBtn.disabled = true;
  gpsStatus.textContent = "Requesting location...";

  if (!navigator.geolocation) {
    gpsStatus.textContent = "Geolocation not supported on this device.";
    gpsBtn.disabled = false;
    return;
  }

  navigator.geolocation.getCurrentPosition(
    (position) => {
      const { latitude, longitude } = position.coords;
      latitudeInput.value = latitude;
      longitudeInput.value = longitude;
      gpsStatus.textContent = `✓ Location acquired: ${latitude.toFixed(4)}, ${longitude.toFixed(4)}`;
      gpsBtn.disabled = false;
    },
    (error) => {
      gpsStatus.textContent = `Location failed: ${error.message}`;
      gpsBtn.disabled = false;
    },
    { timeout: 10000 }
  );
});

contributeForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const submitButton = contributeForm.querySelector("button[type='submit']");
  submitButton.disabled = true;
  contributeStatus.textContent = "Uploading contributed image and running detection...";

  if (!latitudeInput.value || !longitudeInput.value) {
    contributeStatus.textContent = "Please get GPS location first.";
    submitButton.disabled = false;
    return;
  }

  try {
    const formData = new FormData(contributeForm);
    const response = await fetch("/contribute-image", {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      const payload = await response.json().catch(() => ({ detail: "Upload failed" }));
      throw new Error(payload.detail || "Upload failed");
    }

    const payload = await response.json();
    contributeStatus.textContent = `Contribution saved from ${payload.node.owner} (${payload.node.id}).`;
    contributeForm.reset();
    await refreshDashboard();
  } catch (error) {
    contributeStatus.textContent = `Contribution failed: ${error.message}`;
  } finally {
    submitButton.disabled = false;
  }
});

refreshDashboard().catch((error) => {
  captureStatus.textContent = `Unable to load dashboard: ${error.message}`;
});

worldMapImage.onload = () => {
  mapState.loaded = true;
  drawMap();
};

document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const pageName = btn.getAttribute("data-page");
    navigateTo(pageName);
  });
});
