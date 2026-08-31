"""
Mythic Gesture Engine (MGE) — Main Entry Point.
Real-Time Computer Vision + GPU VFX Engine in Python.
Supports single-hand and dual-hand simultaneous casting.

Key bindings:
  C          → Start gesture calibration wizard (takes ~24 seconds)
  ESC / Q    → Quit
"""

import sys
import json
import time
import argparse
from pathlib import Path
from typing import List, Optional

import cv2
import numpy as np

from camera.capture import CameraCapture
from gesture.hand_tracker import HandTracker
from gesture.recognizer import GestureRecognizer, GestureResult
from gesture.calibrator import GestureCalibrator
from spells.spell_manager import SpellManager
from particles.particle_system import ParticleSystem
from renderer.gl_renderer import GLRenderer
from effects.screen_effects import ScreenEffectsManager
from effects.color_grader import CinematicColorGrader
from audio.audio_engine import AudioEngine
from ui.hud import HUD
from utils.fps_counter import FPSCounter
from utils.logger import setup_logging, get_logger

logger = get_logger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(description="Mythic Gesture Engine (MGE)")
    parser.add_argument("--config", type=str, default="config/settings.json")
    parser.add_argument("--test-camera",    action="store_true")
    parser.add_argument("--test-particles", action="store_true")
    parser.add_argument("--test-audio",     action="store_true")
    parser.add_argument("--calibrate",      action="store_true",
                        help="Start in calibration mode immediately")
    return parser.parse_args()


def load_settings(config_path: str) -> dict:
    path = Path(config_path)
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def main():
    args = parse_args()

    # 1. Logging
    settings  = load_settings(args.config)
    log_level = settings.get("debug", {}).get("log_level", "INFO")
    setup_logging(log_level)
    logger.info("Initializing Mythic Gesture Engine...")

    # 2. Window / Camera config
    cam_cfg = settings.get("camera", {})
    win_cfg = settings.get("window", {})
    width   = win_cfg.get("width",  1280)
    height  = win_cfg.get("height", 720)

    # 3. Audio test
    if args.test_audio:
        audio = AudioEngine()
        audio.play("fire", "cast");  time.sleep(1.0)
        audio.play("lightning", "strike"); time.sleep(1.0)
        return

    # 4. Renderer
    renderer = GLRenderer(width=width, height=height,
                          title=win_cfg.get("title", "Mythic Gesture Engine"))

    # 5. Camera
    camera = CameraCapture(
        index=cam_cfg.get("index", 0),
        width=cam_cfg.get("width", 1280),
        height=cam_cfg.get("height", 720),
        use_dshow=cam_cfg.get("use_dshow", True)
    )

    # 6. Subsystems — load calibration before creating recognizer
    calibration_data = GestureCalibrator.load()
    if calibration_data:
        logger.info("Personal gesture calibration loaded.")
    else:
        logger.info("No calibration found — using defaults. Press C to calibrate.")

    hand_tracker = HandTracker(
        max_hands=settings.get("hand_tracking", {}).get("max_hands", 2),
        min_detection_confidence=settings.get("hand_tracking", {}).get("min_detection_confidence", 0.45),
        min_tracking_confidence=settings.get("hand_tracking", {}).get("min_tracking_confidence", 0.40)
    )
    recognizer    = GestureRecognizer(calibration=calibration_data)
    calibrator    = GestureCalibrator(width=width, height=height)
    spell_manager = SpellManager()
    particle_system = ParticleSystem(
        max_particles=settings.get("particles", {}).get("max_particles", 20000)
    )
    screen_fx    = ScreenEffectsManager()
    color_grader = CinematicColorGrader()
    audio_engine = AudioEngine(
        master_volume=settings.get("audio", {}).get("master_volume", 0.85)
    )
    hud         = HUD(width=width, height=height)
    fps_counter = FPSCounter()

    # Auto-start calibration if --calibrate flag or no calibration exists
    if args.calibrate or calibration_data is None:
        calibrator.start()

    logger.info("All subsystems initialized. Entering main loop.")

    window_title = "Mythic Gesture Engine (MGE)"
    cv2.namedWindow(window_title, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_title, width, height)

    running = True
    try:
        while running:
            dt = fps_counter.tick()

            if cv2.getWindowProperty(window_title, cv2.WND_PROP_VISIBLE) < 1:
                break

            # a. Camera frame
            ret, frame = camera.get_frame()
            if not ret or frame is None:
                time.sleep(0.003)
                continue
            if frame.shape[1] != width or frame.shape[0] != height:
                frame = cv2.resize(frame, (width, height))
            cam_frame_bgr = cv2.flip(frame, 1)

            # b. Hand tracking (always runs — needed for calibration too)
            hands = hand_tracker.process(cam_frame_bgr)

            # ── Calibration mode ───────────────────────────────────────────
            if calibrator.is_active:
                display_frame = calibrator.process_frame(cam_frame_bgr.copy(), hands, dt)
                cv2.imshow(window_title, display_frame)

                # When calibration finishes — apply learned thresholds immediately
                if calibrator.is_complete:
                    new_thresh = calibrator.get_thresholds()
                    if new_thresh:
                        recognizer.apply_calibration(new_thresh)
                        logger.info("Recognizer updated with personal calibration.")

                key = cv2.waitKey(1) & 0xFF
                if key == 27:  # ESC cancels calibration
                    calibrator.cancel()
                elif key in (ord('q'), ord('Q')):
                    running = False
                continue
            # ── End calibration mode ───────────────────────────────────────

            # c. Cinematic color grading
            graded_cam_bgr = color_grader.apply(cam_frame_bgr, dt, spell_manager.current_spell_name)

            # d. Gesture recognition
            gesture_results: List[GestureResult] = recognizer.update(hands, dt)

            # e. Spell triggering
            spell_manager.handle_gestures(gesture_results, hands)

            # f. Spell update
            spell_manager.update(dt, hands, particle_system, audio_engine, screen_fx)

            # g. Particles
            particle_system.update(dt)

            # h. Screen effects
            fx_uniforms = screen_fx.update(dt)

            # i. GPU render
            vbo_data, particle_count = particle_system.get_vbo_data()
            renderer.upload_particles(vbo_data, particle_count)
            spell_manager.render(renderer)
            vfx_rgba = renderer.render_frame(dt, fx_uniforms)

            # j. Composite VFX over graded camera
            vfx_bgr  = cv2.cvtColor(vfx_rgba[:, :, :3], cv2.COLOR_RGB2BGR)
            alpha    = (vfx_rgba[:, :, 3:4] / 255.0).astype(np.float32)
            composited = (graded_cam_bgr.astype(np.float32) * (1.0 - alpha) +
                          vfx_bgr.astype(np.float32) * alpha).astype(np.uint8)

            # k. HUD
            primary_result: Optional[GestureResult] = gesture_results[0] if gesture_results else None
            hud_rgba  = hud.render(
                fps=fps_counter.fps,
                gesture_result=primary_result,
                current_spell_name=spell_manager.current_spell_name,
                hands=hands, dt=dt,
                recognizer=recognizer,
                spell_manager=spell_manager
            )
            hud_bgr   = cv2.cvtColor(hud_rgba[:, :, :3], cv2.COLOR_RGBA2BGR)
            hud_alpha = (hud_rgba[:, :, 3:4] / 255.0).astype(np.float32)
            final_frame = (composited.astype(np.float32) * (1.0 - hud_alpha) +
                           hud_bgr.astype(np.float32) * hud_alpha).astype(np.uint8)

            # l. Calibration reminder if uncalibrated
            if not calibration_data and not calibrator.is_active:
                cv2.putText(final_frame, "Press C to calibrate gestures for YOUR hand",
                            (width // 2 - 310, height - 12),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 220, 80), 1, cv2.LINE_AA)

            cv2.imshow(window_title, final_frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (27, ord('q'), ord('Q')):
                running = False
            elif key in (ord('c'), ord('C')):
                logger.info("Starting calibration wizard...")
                calibrator.start()

    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received.")
    except Exception as exc:
        logger.critical("Fatal error in main loop: %s", exc, exc_info=True)
    finally:
        logger.info("Shutting down Mythic Gesture Engine...")
        cv2.destroyAllWindows()
        camera.stop()
        hand_tracker.close()
        renderer.release()
        sys.exit(0)


if __name__ == "__main__":
    main()
