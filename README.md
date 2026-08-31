# 🪄 Mythic Gesture Engine (MGE)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![OpenGL 3.3](https://img.shields.io/badge/OpenGL-3.3%20Core-green.svg)](https://www.khronos.org/opengl/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Hands%200.10+-orange.svg)](https://developers.google.com/mediapipe)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Real-Time Computer Vision + GPU Visual Effects Engine** that transforms webcam hand gestures into cinematic, Doctor Strange / Elden Ring-style mythological magic spells with dynamic environment color grading and procedural elemental audio.

---

## 🌟 Key Features

* **🧠 Adaptive Self-Learning Calibration (`Press C`)**: 24-second calibration wizard that learns your specific hand dimensions, finger reach, and joint angles to eliminate false triggers and gesture overlap.
* **🧭 Orientation-Independent Recognition**: Palm-relative vector math projects finger knuckles along your hand's personal up-axis ($\vec{V} = \text{WRIST} \to \text{MIDDLE\_MCP}$), allowing accurate casting whether your hand is upright, tilted, or angled.
* **🌍 Real-Time Cinematic Environment Color Grading**: The physical camera background dynamically transforms into distinct mythological realms (Solar Ember for Fire, Glacial Arctic for Ice, Void Purple for Shadow, Emerald Forest for Nature).
* **⚡ Vectorized GPU Particle Simulation**: Simulates over 20,000+ particles at 60 FPS using NumPy Struct-of-Arrays (SoA) and ModernGL OpenGL 3.3 compute passes.
* **🎵 Procedural Elemental Audio Synthesis**: Cinema-grade procedural DSP audio generation (Tesla coil arcs, 42Hz supernova sub-bass, harmonic crystal chimes, pentatonic harp sweeps).
* **🙌 True Multi-Hand & Dual-Wield Combo Casting**: Cast independent spells simultaneously with both hands, or combine hands for ultimate dual-hand mythical arts (e.g. *Twin Lightning Arc*, *Solar Lotus Nova*, *Meteor Cataclysm*).
* **🔍 Live Diagnostic HUD**: Real-time per-finger tracking badges (**T**, **I**, **M**, **R**, **P**) with color-coded skeleton feedback.

---

## 📜 Elemental Spell Compendium

### Single-Hand Spells
| Gesture | Element & School | Environment Atmosphere | Sound Signature |
| :--- | :--- | :--- | :--- |
| 🖐️ **Open Palm** | 🌸 **Nature Bloom (Yggdrasil)** | Emerald Forest & Golden Rays | Pentatonic Harp Arpeggio & Gaia Bloom Chord |
| ✊ **Closed Fist** | 🔥 **Inferno Phoenix (Solar)** | Solar Amber & Deep Crimson | Flame Roar & 42Hz Supernova Sub-Bass Punch |
| 👆 **Index Point**| ⚡ **Thunder Tempest (Raiden)** | Electric Cyan & Teal Pop | Tesla Ionization Buzz & Supersonic Thunderclap |
| ✌️ **Peace Sign** | ❄️ **Glacial Blizzard (Arctic)** | Cold Ice-Cyan & Frost Exposure | Harmonic Crystal Bells & Glacier Shatter |
| 🤙 **Shaka / Thumb**| 🌑 **Eclipse Void (Dark Matter)**| Cosmic Void Purple & Shadow Crush| 24Hz Singularity Drone & Vacuum Implosion |
| 🔫 **Gun Sign**   | 💧 **Water Torrent (Leviathan)**| Deep Oceanic Azure & Teal Glow | Rushing Hydrodynamic Vortex & Tidal Wave |
| 3️⃣ **Three Fingers**| 🌀 **Cyclone Tempest (Anemoi)**| Ethereal Silver Gale & Aero Cyan | Swirling Cyclone Whoosh & Hurricane Gust |

### Dual-Hand Ultimate Combos
| Dual Gesture | Ultimate Spell | Visual Effect |
| :--- | :--- | :--- |
| 👐 **Dual Open Palms (Close)** | 🌸 **Solar Lotus Nova** | 3-Tier Multi-Layer Blooming Lotus Mandala with Living Vines |
| 👆👆 **Dual Index Points** | ⚡ **Twin Arc Lightning** | High-Voltage Connecting Electric Arc between Hands |
| ✊✊ **Dual Closed Fists** | 🔥 **Meteor Cataclysm** | Dual-Core Gravitational Fireball Convergence with Screen Shake |
| ✌️✌️ **Dual Peace Signs** | ❄️ **Absolute Zero Blizzard** | Dual-Vortex Cryo Shockwave & Frost Shatter Ring |

---

## 🏗️ Architecture Pipeline

```
Webcam Feed (Threaded OpenCV / DirectShow)
        ↓ BGR Frame
Real-Time Cinematic Color Grader (Dynamic LUT / CLAHE in LAB space)
        ↓
MediaPipe Hand Landmarker (3D Landmarks, Max 2 Hands)
        ↓
Spatial Slot Tracker & Palm-Relative Vector Classifier
        ↓
Adaptive Gesture Engine (Personalized Calibration Thresholds)
        ↓
Spell Lifecycle Manager (Phase Timelines & Dual-Combo Resolver)
        ├─ Vectorized NumPy Particle Engine (20k+ particles)
        ├─ Procedural Audio Engine (Pygame Mixer + Multi-Channel DSP)
        └─ Offscreen ModernGL Framebuffer (Bloom, Lightning, Shaders)
        ↓
Alpha-Composited RGBA Buffer + Dynamic Sacred Geometry HUD
        ↓
OpenCV Display Window (60 FPS V-Sync)
```

---

## 🚀 Quick Start

### Prerequisites
* **Python 3.10+**
* Webcam connected to your computer

### Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/mythic-gesture-engine.git
cd mythic-gesture-engine

# Install dependencies
pip install -r requirements.txt
```

### Running the Engine

```bash
python main.py
```

### Keyboard Shortcuts
* **`C`** — Start the **Interactive Calibration Wizard** (~24 seconds).
* **`ESC` / `Q`** — Quit the application.

---

## 📁 Repository Structure

```
MGE/
├── main.py                     # Main engine loop & orchestrator
├── requirements.txt            # Python dependencies
├── README.md                   # Documentation
├── config/
│   ├── settings.json           # Display, particle, and camera config
│   ├── spells.json             # Spell timing and visual parameters
│   └── gesture_calibration.json# Saved personalized hand calibration data
├── camera/
│   └── capture.py              # Low-latency threaded webcam capture
├── gesture/
│   ├── hand_tracker.py         # MediaPipe wrapper with EMA smoothing
│   ├── recognizer.py           # Palm-relative vector classifier
│   ├── calibrator.py           # Interactive personalized calibration wizard
│   └── gestures.py             # Gesture definitions & cooldown configurations
├── spells/                     # Modular spell classes (Fire, Lightning, Ice, etc.)
├── particles/                  # Vectorized NumPy particle simulation
├── effects/
│   ├── color_grader.py         # Real-time environment color grading
│   └── screen_effects.py       # Camera shake, chromatic aberration, flashes
├── renderer/                   # ModernGL offscreen OpenGL 3.3 renderer & shaders
├── audio/                      # Procedural DSP audio synthesizer & sound engine
├── ui/                         # Doctor Strange-style sacred geometry HUD & mandalas
└── utils/                      # Vector math, logging, and FPS utilities
```

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more information.
