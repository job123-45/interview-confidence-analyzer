# AI Interview Coach

**AI Interview Coach** is a real-time computer vision application that leverages OpenCV and MediaPipe to provide comprehensive interview performance analysis. It tracks gaze patterns, detects blinking, analyzes emotional states, and generates detailed performance metrics with personalized coaching feedback.

## ✨ Features

### Core Capabilities
- **Real-time Gaze Tracking** — Detects gaze direction (LEFT/CENTER/RIGHT) with smoothing and calibration
- **Head Pose Estimation** — Calculates yaw, pitch, and roll angles for postural analysis
- **Blink Detection** — Tracks blinks using Eye Aspect Ratio (EAR) and measures blink rate
- **Emotion Analysis** — Lightweight emotion detection (Confident/Neutral/Concentrated/Anxious) without heavy ML models
- **Confidence Scoring** — Combined focus score (0-100) with trend analysis (IMPROVING/STABLE/DECLINING)
- **Nervous Event Detection** — Counts prolonged gaze breaks (>2.5s) indicating nervousness
- **Session Recording** — Optional video recording with live indicator
- **Real-time Warnings** — Prompts for camera awareness, excessive gaze breaks, high blink rates, low confidence

### Data & Export
- **Session Metrics** — Tracks FPS, duration, average/peak/lowest confidence
- **Blink Analytics** — Monitors total blinks and blink rate (blinks/minute)
- **CSV Export** — Exports comprehensive session data with timestamps, direction, confidence, emotions, head pose
- **Performance Summary** — Visual summary screen with personalized AI coaching suggestions

### UI/UX
- **Live Overlay UI** — Real-time metrics, emotion colored text, head pose display
- **Confidence Progress Bar** — Visual indicator of confidence level (green/yellow/red)
- **Summary Screen** — Detailed performance report with recommendations
- **Keyboard Controls** — intuitive shortcuts for all features

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Webcam (integrated or USB)
- 4GB RAM minimum

### Installation

1. **Clone the repository** (or download the files)
   ```bash
   git clone https://github.com/yourusername/ai-interview-coach.git
   cd ai-interview-coach
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv .venv
   
   # Windows
   .venv\Scripts\activate
   
   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

```bash
python main.py
```

**First-time setup:** The application will calibrate for 30 frames. Look straight at the camera and remain still.

## ⌨️ Keyboard Controls

| Key | Action |
|-----|--------|
| `ESC` | Quit application |
| `s` | Show performance summary |
| `e` | Export session to CSV |
| `r` | Reset calibration |
| `v` | Toggle video recording |

## 📊 Understanding the Metrics

### Confidence Score
- **HIGH (75+)** — Strong eye contact, stable focus
- **MODERATE (50-74)** — Decent focus with minor distractions
- **LOW (<50)** — Frequent gaze breaks, low focus

### Trend Analysis
- **↑ IMPROVING** — Confidence increased by >5 points
- **→ STABLE** — Confidence within ±5 point range
- **↓ DECLINING** — Confidence decreased by >5 points

### Blink Rate
- **Normal:** 12-15 blinks/minute
- **High (>25):** Stress indicator
- **Very High (>40):** Anxiety

### Nervous Events
- Triggered by gaze breaks >2.5 seconds
- Higher count = more nervousness

## 📁 Project Structure

```
ai-interview-coach/
├── main.py                    # Main application entry point
├── gaze_tracking.py           # Gaze detection & head pose & blink detection
├── scoring.py                 # Performance metrics & analytics
├── emotion_detector.py        # Lightweight emotion analysis
├── utils.py                   # UI rendering, video recording, CSV export
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── .gitignore                 # Git ignore patterns
└── exports/                   # Session recordings & CSV exports
```

## 🔧 Technical Details

### Gaze Tracking Algorithm
1. **Face Detection:** MediaPipe Face Mesh (468 landmarks)
2. **Eye Localization:** Extract iris and eye corner coordinates
3. **Gaze Vector:** Calculate iris position relative to eye center
4. **Normalization:** Scale by eye width for consistency
5. **Smoothing:** 10-frame sliding window average
6. **Calibration:** 30-frame baseline establishment
7. **Direction Mapping:** Compare to baseline with threshold

### Blink Detection
- **Eye Aspect Ratio (EAR):** Vertical/horizontal eye distance ratio
- **Threshold:** EAR < 0.2 indicates closed eye
- **Confirmation:** 2+ consecutive frames to confirm
- **Rate:** Interpolated from total blinks and duration

### Emotion Detection
- Lightweight analysis based on head pose + eye state
- No heavy CNN/RNN models
- Real-time processing: 25-30 FPS

## 📈 Session Export

Exported CSV contains:
- Timestamp, direction, confidence, focus score
- Nervous events, blink count, emotion, FPS
- Head pose angles (yaw/pitch/roll)

## 🚀 Future Enhancements

- Multi-face support
- Cloud integration
- Advanced emotion classifiers
- Speech analytics
- Web dashboard
- Mobile app
- Custom calibration profiles
- Comparison across sessions

## 🔒 Privacy

- **Local processing** only — no cloud uploads
- **No external API calls**
- Full user control over data

## 🐛 Troubleshooting

**Camera not detected:** Modify `camera_index` in main.py

**Low FPS:** Reduce resolution or close other apps

**Calibration fails:** Ensure good lighting and visibility

**Recording fails:** Check write permissions and disk space

## 📄 License

MIT License — see LICENSE file

## 🤝 Contributing

Fork → Create branch → Commit → Push → Pull Request

## 📞 Support

Open issues on GitHub for bugs and feature requests

---

**Made with ❤️ for interview coaching & confidence building**

