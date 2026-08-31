# 🪄 Mythic Gesture Engine (MGE)

A real-time **computer vision + GPU visual effects desktop engine** built in Python.

Transform your webcam hand gestures into movie-quality cinematic magical abilities inspired by mythology and fantasy.

---

## 🌟 Overview

The **Mythic Gesture Engine** is not a basic hand-tracking demo. It is a full-fledged modular real-time graphics and computer vision system. It reads your webcam feed, runs geometric hand gesture recognition, and drives a GPU-accelerated particle engine, custom GLSL shaders, camera shake/glow effects, and audio synthesis in real time.

---

## ⚡ Tech Stack

* **Language**: Python 3.10+
* **Computer Vision**: OpenCV + MediaPipe Hands (Legacy Solutions API)
* **Graphics & Rendering**: ModernGL + Pygame (OpenGL 3.3 Core Profile)
* **Vectorized Simulation**: NumPy (Struct-of-Arrays particle engine)
* **Audio Engine**: Pygame Mixer + Procedural NumPy WAV Synthesizer
* **Shaders**: GLSL (Point sprites, Gaussian Bloom, Heat Distortion, Lightning Arcs, Chromatic Aberration)

---

## 📜 Magical Spells & Gestures

| Spell | Gesture Required | Visual Effects |
| :--- | :--- | :--- |
| **🔥 Fire Magic** | `CLOSED_FIST` | Flame circle, ember burst, heat shimmer distortion, phoenix wing flash, explosion |
| **⚡ Lightning Strike** | `FINGER_POINT` | Electric charge, blue orb, procedural lightning arc shader, chromatic aberration, storm flash |
| **💧 Water Torrent** | `WAVE_MOTION` | Water droplets, ribbon stream trailing hand movement, ocean wave splash |
| **🌸 Nature Bloom** | `OPEN_PALM` / `LOTUS` | Petal sprinkle, blooming flowers, vine spiral, light shafts, golden lotus |
| **🌀 Wind Vortex** | `CIRCLE_MOTION` | Swirling leaves, expanding wind rings, tornado vortex, wind blades |
| **🌑 Shadow Realm** | `HORNS` | Dark smoke, purple energy aura, shadow tendrils, vignette, dark explosion |
| **❄️ Frost Shatter** | `PEACE_SIGN` | Snow flurry, ice crystal spikes, frost edge vignette, shatter burst |

---

## 🏗️ Architecture

```
Webcam (Threaded OpenCV)
        ↓ BGR Frame
MediaPipe Hands (RGB Landmarks)
        ↓ 21 Hand Landmarks
Gesture Recognizer (Geometry + Debouncing)
        ↓ Trigger Event
Spell Manager (Phase Timeline Animator)
        ↓
Particle System (NumPy SoA)  +  Screen Effects Manager
        ↓                               ↓
ModernGL Renderer (Offscreen FBO + Shader Pass)
        ├─ Camera Background Texture
        ├─ Point Sprite Particles (Bloom Pass)
        ├─ Procedural Lightning Pass
        └─ Fantasy HUD Overlay
        ↓
Pygame OpenGL Display Window (60 FPS)
```

---

## 🚀 Getting Started

### Prerequisites

* Python 3.10 or higher
* Webcam connected to system

### Installation

```bash
cd d:/projects/MGE
pip install -r requirements.txt
```

### Running the Application

```bash
python main.py
```

### Controls

* **Q / ESC**: Exit application
* **Webcam Gestures**: Perform any of the 7 gestures in front of your camera to cast spells!

---

## 🛠️ Verification & Test Modes

Run self-testing modes without needing a webcam:

```bash
# Test particle engine rendering
python main.py --test-particles

# Test audio synthesis engine
python main.py --test-audio
```

---

## 📁 Directory Structure

```
MGE/
├── main.py                # Main application entry point & loop
├── requirements.txt       # Dependencies
├── README.md              # Project documentation
├── config/                # JSON settings & spell definitions
├── camera/                # Threaded low-latency webcam capture
├── gesture/               # MediaPipe hand tracker & geometric recognizer
├── spells/                # Modular spell implementations (Fire, Lightning, etc.)
├── particles/             # Vectorized NumPy particle engine & configs
├── effects/               # Screen shake, flash, chromatic aberration, heat shimmer
├── animations/            # Timeline keyframe animator
├── renderer/              # ModernGL renderer & shader manager
├── audio/                 # Pygame Mixer engine & procedural sound generator
├── ui/                    # Fantasy HUD & magic rune circle generator
├── utils/                 # Math utilities, logger, FPS counter
└── assets/
    └── shaders/           # GLSL shaders (particle, bloom, lightning, screen_fx, bg)
```
