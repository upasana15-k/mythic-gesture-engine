"""
Pygame Mixer Audio Engine for Mythic Gesture Engine.
Manages polyphonic audio playback, channel fading, and asset loading.
"""

from pathlib import Path
from typing import Dict, Optional
import pygame
from audio.sound_generator import generate_all_sounds
from utils.logger import get_logger

logger = get_logger(__name__)

_SOUND_DIR = Path(__file__).parent.parent / "assets" / "sounds"


class AudioEngine:
    """
    Audio playback manager using pygame.mixer.
    Auto-synthesizes sounds if WAV files are missing.
    """

    def __init__(self, master_volume: float = 0.8) -> None:
        self.master_volume = master_volume
        self._sounds: Dict[str, pygame.mixer.Sound] = {}
        self._initialized = False

        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(32)
            self._initialized = True
            logger.info("AudioEngine initialized (pygame.mixer).")
        except Exception as exc:
            logger.error("Failed to initialize pygame.mixer: %s", exc)
            return

        # Ensure sounds exist
        generate_all_sounds()
        self._load_sounds()

    def _load_sounds(self) -> None:
        if not self._initialized:
            return

        for wav_file in _SOUND_DIR.glob("*.wav"):
            try:
                snd = pygame.mixer.Sound(str(wav_file))
                snd.set_volume(self.master_volume)
                self._sounds[wav_file.name] = snd
                logger.debug("Loaded sound asset: %s", wav_file.name)
            except Exception as exc:
                logger.error("Error loading sound %s: %s", wav_file.name, exc)

    def play(self, spell_name: str, sound_type: str = "cast") -> Optional[pygame.mixer.Channel]:
        """
        Play a sound associated with a spell.

        Args:
            spell_name: e.g. "fire", "lightning"
            sound_type: e.g. "cast", "finish", "loop"
        """
        if not self._initialized:
            return None

        key = f"{spell_name}_{sound_type}.wav"
        snd = self._sounds.get(key)
        if not snd:
            # Fallback to general cast/finish
            key = f"{spell_name}_cast.wav"
            snd = self._sounds.get(key)

        if snd:
            channel = snd.play()
            if channel:
                channel.set_volume(self.master_volume)
            return channel
        return None

    def set_master_volume(self, volume: float) -> None:
        self.master_volume = max(0.0, min(1.0, volume))
        for snd in self._sounds.values():
            snd.set_volume(self.master_volume)

    def stop_all(self) -> None:
        if self._initialized:
            pygame.mixer.stop()
