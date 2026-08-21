# 🎯 CamSight

**CamSight** is a real-time object detection web app. It detects 80 common
object classes — people, cars, animals, phones, and more — live from your
webcam, right in the browser. Built with [Ultralytics YOLO11](https://docs.ultralytics.com/)
for detection and [Streamlit](https://streamlit.io/) + [streamlit-webrtc](https://github.com/whitphx/streamlit-webrtc)
for the real-time video interface.

No training required — it runs on a model pretrained on the COCO dataset,
so it works out of the box.

---

## ✨ Features

- **Live webcam detection** — runs entirely in the browser via WebRTC, so it works both locally and after cloud deployment
- **Adjustable confidence threshold** — filter out low-confidence detections
- **Class filtering** — show only the object types you care about (e.g. just `person` and `car`)
- **Pretrained model** — no dataset, labeling, or training needed to get started
- **Lightweight** — uses the YOLO11 nano model for fast, near-real-time performance on CPU

---

## 📁 Project structure

```
camsight/
├── app.py                  # Streamlit UI — page layout, sidebar controls, wires everything together
├── utils/
│   ├── __init__.py         # Makes utils/ a Python package
│   ├── config.py           # Central constants: model path, defaults, RTC/WebRTC settings
│   └── detection.py        # Model loading + per-frame detection logic
├── models/                  # Custom-trained weights go here (empty by default)
│   └── .gitkeep
├── requirements.txt        # Python dependencies
├── packages.txt             # System-level dependencies (for Streamlit Cloud)
├── .gitignore
└── README.md
```

| File | Purpose |
|---|---|
| `app.py` | Only handles UI: page config, sidebar widgets (confidence slider, class filter), and starting the webcam stream. Contains no detection logic itself — it imports that from `utils/`. |
| `utils/config.py` | Every tunable constant in one place — model path, default confidence, WebRTC/STUN settings, app title/description. Change the model or defaults here without touching UI or detection code. |
| `utils/detection.py` | Loads the YOLO model (cached so it's not reloaded on every UI interaction) and builds the per-frame callback that runs detection and draws bounding boxes. This is where you'd add tracking, counting, or alert logic later. |
| `models/` | Empty for now — drop a fine-tuned `.pt` file here later and point `MODEL_PATH` in `config.py` at it. |
| `requirements.txt` | Python packages Streamlit Cloud (or your local `pip install`) installs |
| `packages.txt` | System libraries (`libgl1`, `ffmpeg`, etc.) required by OpenCV and `av` on Streamlit Cloud's Linux servers — without this, deployment fails with OpenCV import errors |
| `.gitignore` | Keeps model weights, virtual environments, and OS junk out of git |

**Why split it this way?** `app.py` stays short and readable — it's just
"what the page looks like." All the actual detection logic lives in
`utils/`, so as you add features (tracking, counting, custom models),
you're editing focused files instead of one growing script.

---

## 🖥️ Run locally

**1. Clone the repo**
```bash
git clone https://github.com/<your-username>/camsight.git
cd camsight
```

**2. Create a virtual environment** (recommended, keeps dependencies isolated)
```bash
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Run the app**
```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. Click **START** and allow camera
access when your browser prompts you.

> **Note:** The first run downloads the YOLO11n model weights (~5MB)
> automatically — this only happens once.

---

## ☁️ Deploy on Streamlit Community Cloud

**1. Push this project to GitHub**
```bash
git init
git add .
git commit -m "Initial commit: CamSight real-time object detector"
git branch -M main
git remote add origin https://github.com/<your-username>/camsight.git
git push -u origin main
```
Create the empty repository on GitHub first (via **New repository**) —
don't initialize it with a README there, to avoid a merge conflict with
this one.

**2. Deploy**
- Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
- Click **New app**
- Select the `camsight` repo, branch `main`, and set the main file path to `app.py`
- Click **Deploy**

Streamlit Cloud automatically installs everything in `requirements.txt`
and `packages.txt` before starting the app. `app.py` importing from
`utils/` works automatically since Streamlit runs from the repo root.

**3. First load after deploying**
The model weights download fresh on the server's first run, so the very
first visitor may see a short delay while YOLO11n downloads.

---

## ⚙️ How it works

1. `streamlit-webrtc` opens a WebRTC connection between the visitor's
   browser and the app, streaming their webcam feed frame by frame.
2. Each frame reaches `video_frame_callback` (built in `utils/detection.py`),
   which passes it to the YOLO11 model and gets back bounding boxes,
   class labels, and confidence scores.
3. `results[0].plot()` draws the detections onto the frame.
4. The annotated frame is streamed back to the browser in real time.

Because detection happens frame-by-frame in a callback, there's no
server-side video storage — frames are processed and discarded
continuously.

---

## 🌐 A note on camera access

Browsers only allow webcam access over **HTTPS** (or `localhost`) for
security reasons. Streamlit Community Cloud serves apps over HTTPS by
default, so this isn't something you need to configure — it just works
once deployed.

On some restrictive networks (corporate Wi-Fi, certain VPNs/firewalls),
the default STUN server may not be enough to establish a peer connection,
and video can fail to load even though the camera permission was granted.
If that happens, add a TURN server (e.g. Twilio's STUN/TURN service) as
a fallback — this only requires editing `RTC_CONFIGURATION` in
`utils/config.py`, nothing else in the project needs to change.

---

## 🛠️ Customization ideas

- **Swap the model** — change `MODEL_PATH` in `utils/config.py` to
  `"yolo11s.pt"` or `"yolo11m.pt"` for higher accuracy at the cost of speed
- **Object counting** — in `utils/detection.py`, tally how many of a given
  class appear per frame and surface the count in the sidebar
- **Object tracking** — swap `model(img, ...)` for
  `model.track(img, persist=True, ...)` in `detection.py` to assign
  persistent IDs to objects across frames
- **Alerts** — trigger a sound, log entry, or notification when a
  specific class is detected, from inside `video_frame_callback`
- **Custom classes** — fine-tune YOLO11 on your own labeled dataset
  (e.g. via [Roboflow](https://roboflow.com/)), drop the resulting
  weights into `models/`, and point `MODEL_PATH` at it in `config.py`

---

## 🧰 Tech stack

- [Ultralytics YOLO11](https://docs.ultralytics.com/) — object detection model
- [Streamlit](https://streamlit.io/) — app framework/UI
- [streamlit-webrtc](https://github.com/whitphx/streamlit-webrtc) — real-time browser video streaming
- [OpenCV](https://opencv.org/) (headless build) — image processing

---

## 📄 License

MIT — free to use, modify, and share.