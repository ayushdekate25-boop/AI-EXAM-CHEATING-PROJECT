# AI Exam Cheating Detection

Quick start:

1. Create a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Start backend:

```powershell
python app.py
```

4. Open `index.html` in a browser (double-click or open file). The page will request camera access and post frames to the backend at `http://127.0.0.1:5000/analyze`.

Notes:
- The face detector uses OpenCV's bundled haarcascade, so no extra XML file is required.
- If you want the frontend served via HTTP, run a simple static server in the same folder (e.g., `python -m http.server 8000`) and open `http://127.0.0.1:8000`.

## GUI (Tkinter)

A self-contained desktop GUI is provided in `gui.py`. The GUI uses your default camera, displays a live preview with a face-area overlay, runs face detection using `face_detector.count_faces`, shows status updates and an activity log, and includes a 30-minute countdown timer.

Run the GUI with:

```powershell
python gui.py
```

Requirements for the GUI are in `requirements.txt` (ensure `Pillow` is installed).