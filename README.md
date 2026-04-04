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

# 🛰️ Decentralized AI Telescope Network

> Turning humanity into a decentralized space observatory.

---

## 📌 Overview

The **Decentralized AI Telescope Network** is a platform that enables users to upload telescope-captured space images, analyze them using AI to detect potential anomalies, and store results in a transparent and verifiable system.

This project explores how **AI + decentralized systems** can unlock distributed space observation and democratize access to astronomical research.

---

## 🚀 Problem Statement

- Space observation is highly **centralized** (NASA, ISRO, etc.)
- Massive amounts of **amateur telescope data remain unused**
- Manual analysis of astronomical data is **slow and inefficient**
- Lack of trust and verification in distributed data systems

---

## 💡 Solution

We propose a system that:
- Collects telescope images from users worldwide  
- Uses AI to detect **bright anomalies (candidate objects)**  
- Maps detected objects using pixel-based coordinates  
- Simulates decentralized storage and verification  
- Builds a collaborative space observation network  

---

## ⚙️ How It Works

1. 📸 User uploads a space image  
2. 🤖 AI processes the image:
   - Detects bright regions (candidate anomalies)
   - Identifies object coordinates (pixel-based)
3. 📊 Results are generated:
   - Detection label
   - Confidence score
   - Object position
4. 🔗 Data is stored (simulated decentralized layer)
5. 🌍 Dashboard displays observations
   
---

## 🔬 Key Features

- 🌌 Space image upload and processing  
- 🤖 AI-based anomaly detection (bright spot detection)  
- 📍 Object localization using pixel coordinates  
- 🔗 Simulated blockchain verification  
- 🌍 Global telescope network visualization (UI)  

---

## ⚠️ Limitations (Honest Disclosure)

- Current detection is based on **brightness, not full classification**
- Does not yet differentiate between stars, noise, or asteroids  
- No real astrometric calibration (RA/Dec conversion not implemented)  
- Blockchain and token systems are **simulated for prototype purposes**

---

## 🔮 Future Improvements

- 🌠 Temporal tracking (multi-frame object movement detection)  
- 📡 Astrometric calibration (pixel → celestial coordinates)  
- 🧠 Deep learning models for classification  
- 🔗 Real blockchain integration (Polygon smart contracts)  
- 🪙 Token-based incentive system  
- 🌐 Real-time global telescope integration  

---

## 🎯 Use Cases

- 🎓 Educational tool for astronomy students  
- 🧪 Research data pre-processing layer  
- 🌍 Citizen science platform  
- 📊 Distributed space data aggregation  

---

## 🏆 Project Vision

> To build a decentralized infrastructure where anyone can contribute to space discovery, transforming isolated observations into a global intelligence network.

---

## 📸 Demo Flow

1. Upload telescope image  
2. Run AI analysis  
3. View detected anomalies  
4. See verification output  
5. Explore network dashboard  

---

## 📜 License

This project is for educational and hackathon purposes.

---

## ⭐ Final Note

This is a **prototype system** designed to demonstrate the potential of combining **AI, decentralized systems, and space technology**.

We focus on **concept validation and system architecture**, with scalability in mind for real-world implementation.

---
