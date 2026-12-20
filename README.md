# ♻️ E-Waste AI Vision

AI-Based E-Waste Safety & Recovery Assistant built with **Python**, **FastAPI**, **YOLO**, **Ultralytics**, **OpenCV**, **NumPy**, **Pillow**, and **JavaScript**. It helps identify electronic components from uploaded or camera-captured images and supports preliminary recognition of reusable and potentially hazardous e-waste components.

---

## Overview

E-Waste AI Vision is designed to support electronic waste identification and recovery:

- **Image Identification** – Users can upload images of discarded electronic devices for AI-based component detection.
- **Live Camera Detection** – Capture images using a camera for component identification.
- **AI Component Detection** – Detect and recognize electronic components using a YOLO object detection model.
- **Hazard Awareness** – Highlight potentially hazardous components that may require careful handling.
- **Detection Results** – Display identified components and their detection information.
- **Backend & API** – FastAPI handles application requests and provides interactive API documentation through `/docs`.

---

## Key Features

- **Image Upload** – Upload electronic waste images for component identification.
- **Live Camera Support** – Capture images through a connected camera.
- **AI Object Detection** – Identify electronic components using YOLO.
- **Computer Vision** – Process images using OpenCV and Pillow.
- **Component Recognition** – Recognize different electronic waste components.
- **Hazard Awareness** – Highlight potentially hazardous electronic components.
- **Detection Results** – Display AI prediction results and confidence information.
- **Dataset Training** – Support custom dataset preparation and model training.
- **API Integration** – Backend API support using FastAPI.
- **Web Interface** – User-friendly frontend for interacting with the AI system.

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Language | Python | Core application programming |
| Framework | FastAPI | Backend API and routing |
| Server | Uvicorn | ASGI application server |
| AI Model | YOLO | Electronic component object detection |
| AI Framework | Ultralytics | YOLO model training and inference |
| Computer Vision | OpenCV | Image processing and camera integration |
| Image Processing | Pillow | Image loading and manipulation |
| Numerical Computing | NumPy | Numerical operations |
| Validation | Pydantic | Request and data validation |
| ORM / Database | SQLAlchemy | Database modeling and management |
| Frontend | HTML5, CSS3, JavaScript | User interface and client-side functionality |

---

## Project Structure

```text
E-WasteGuard-AI/
├── run.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── backend/
│   ├── main.py
│   └── database.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── dataset/
│   ├── data.yaml
│   ├── images/
│   │   ├── train/
│   │   ├── val/
│   │   └── test/
│   └── labels/
│       ├── train/
│       ├── val/
│       └── test/
│
└── models/
    └── best.pt
```

*Note: Adjust the structure and filenames to match your actual repository. Include `database.py`, `run.py`, and model files only if they exist in your project.*

---

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/E-WasteGuard-AI.git
```

### 2. Navigate to the Project Folder

```bash
cd E-WasteGuard-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Prepare the Dataset

Organize your dataset into training, validation, and testing folders using YOLO annotation format.

### 7. Configure Dataset

Update `dataset/data.yaml` with the correct dataset paths and component class names.

### 8. Run the Application

If `run.py` is your application entry point:

```bash
python run.py
```

Alternatively, if your FastAPI application is defined as `app` in `backend/main.py`:

```bash
python -m uvicorn backend.main:app --reload
```

### 9. Access the Application

Open your browser:

```text
http://127.0.0.1:8000/
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

---

## Dataset & Model

The project uses a custom electronic waste image dataset for training and evaluating the YOLO object detection model.

The dataset is organized into:

- **Training Dataset** – Images used to train the AI model.
- **Validation Dataset** – Images used to evaluate model performance during training.
- **Testing Dataset** – Images used to evaluate the trained model.
- **YOLO Annotations** – Bounding box labels for the electronic components.

The system is designed to recognize approximately 20 electronic waste component classes.

---

## Future Enhancements

- Improved real-time component detection.
- Advanced hazardous component identification.
- AI-powered recycling recommendations.
- Mobile application integration.
- Multilingual user interface.
- Enhanced model accuracy.
- Cloud-based model deployment.
- Integration with e-waste recycling platforms.

---

## Safety Disclaimer

AI-based component identification is intended for preliminary assistance and educational purposes. Predictions may be inaccurate. Do not handle or dismantle potentially hazardous electronic components based solely on AI results. Follow appropriate e-waste safety procedures and consult trained professionals.

---

## Developer

**GOKILAMANIKANDAN P**

Computer Science and Engineering Student

**Interests:** Artificial Intelligence, Machine Learning, Computer Vision, Python Development, Cloud Computing, DevOps and Software Development.

---

## License

This project is licensed under the MIT License.

---

⭐ If you find this project useful, consider giving it a star on GitHub!

**♻️ E-Waste AI Vision – Making Electronic Waste Identification Smarter with Artificial Intelligence.**
