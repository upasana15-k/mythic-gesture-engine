"""
High-Fidelity Procedural Sound Synthesis Engine for Mythic Gesture Engine.
Synthesizes cinema-grade elemental audio signatures for all 7 spell schools
(Fire, Lightning, Ice, Nature, Shadow, Water, Wind) using multi-oscillator DSP,
harmonic resonance arrays, transient shaping, and filtered noise synthesis.
"""

import math
import wave
from pathlib import Path
import numpy as np
from utils.logger import get_logger

logger = get_logger(__name__)

_SOUND_DIR = Path(__file__).parent.parent / "assets" / "sounds"
SAMPLE_RATE = 44100


def _write_wav(filename: str, samples: np.ndarray) -> None:
    """Save float32 array [-1, 1] as 16-bit mono WAV file."""
    _SOUND_DIR.mkdir(parents=True, exist_ok=True)
    filepath = _SOUND_DIR / filename

    # Normalize and convert to 16-bit PCM
    samples = np.clip(samples, -1.0, 1.0)
    pcm = (samples * 32767).astype(np.int16)

    with wave.open(str(filepath), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())

    logger.debug("Generated cinema sound asset: %s", filename)


def generate_all_sounds(force_recreate: bool = False) -> None:
    """Synthesize high-fidelity sound effects for all spell schools."""
    _SOUND_DIR.mkdir(parents=True, exist_ok=True)

    generators = {
        # 🔥 Fire (Solar Phoenix)
        "fire_cast.wav":       lambda: _gen_fire_cast(0.75),
        "fire_explosion.wav":  lambda: _gen_fire_explosion(1.2),

        # ⚡ Lightning (Thunder Tempest)
        "lightning_cast.wav":   lambda: _gen_lightning_cast(0.65),
        "lightning_strike.wav": lambda: _gen_lightning_strike(1.4),

        # ❄️ Ice (Glacial Blizzard)
        "ice_cast.wav":   lambda: _gen_ice_cast(0.7),
        "ice_finish.wav": lambda: _gen_ice_shatter(1.1),

        # 🌸 Nature (Nature Bloom)
        "flower_cast.wav":   lambda: _gen_nature_chimes(0.85),
        "flower_finish.wav": lambda: _gen_nature_bloom_chord(1.5),

        # 🌑 Shadow (Eclipse Void)
        "shadow_cast.wav":   lambda: _gen_shadow_singularity(0.9),
        "shadow_finish.wav": lambda: _gen_shadow_implosion(1.3),

        # 💧 Water (Leviathan Torrent)
        "water_cast.wav":   lambda: _gen_water_torrent(0.8),
        "water_finish.wav": lambda: _gen_water_tidal_impact(1.2),

        # 🌀 Wind (Cyclone Tempest)
        "wind_cast.wav":   lambda: _gen_wind_cyclone_whoosh(0.75),
        "wind_finish.wav": lambda: _gen_wind_hurricane_burst(1.1),
    }

    for name, gen_fn in generators.items():
        path = _SOUND_DIR / name
        if force_recreate or not path.exists():
            samples = gen_fn()
            _write_wav(name, samples)


# ─── DSP Synthesis Primitives ──────────────────────────────────────────────────

def _noise(n: int, color: str = "white") -> np.ndarray:
    raw = np.random.uniform(-1.0, 1.0, n)
    if color == "pink":
        # 1/f noise approximation via cumulative filter
        b = np.cumsum(raw)
        return (b - np.mean(b)) / (np.std(b) + 1e-6)
    return raw


# ─── 1. Fire Audio Synthesis ──────────────────────────────────────────────────

def _gen_fire_cast(duration: float) -> np.ndarray:
    """Roaring fire ignition with rising flame sweep and crackling embers."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Rising flame roar frequency sweep (90Hz -> 280Hz)
    freqs = 90.0 + 190.0 * (t / duration) ** 1.5
    phase = 2 * np.pi * np.cumsum(freqs) / SAMPLE_RATE
    roar = np.sin(phase) + 0.4 * np.sin(2.0 * phase)

    # Filtered turbulent pink noise flame
    flame_noise = _noise(n, "pink") * 0.5
    mod = 1.0 + 0.4 * np.sin(2 * np.pi * 18.0 * t)

    # Stochastic ember crackle pops
    crackles = np.zeros(n)
    pop_indices = np.random.choice(n, size=int(duration * 40), replace=False)
    crackles[pop_indices] = np.random.uniform(0.4, 0.9, len(pop_indices))

    # Envelope: quick swell and rich fiery tail
    env = np.sin(np.pi * np.clip(t / duration, 0.0, 1.0) ** 0.6)
    return (roar * 0.45 + flame_noise * mod * 0.4 + crackles * 0.25) * env


def _gen_fire_explosion(duration: float) -> np.ndarray:
    """Massive supernova detonation: 42Hz sub punch + concussive blast roar."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Heavy Sub-bass punch (42Hz -> 28Hz)
    sub_freq = 42.0 * np.exp(-1.5 * t)
    sub_phase = 2 * np.pi * np.cumsum(sub_freq) / SAMPLE_RATE
    sub = np.sin(sub_phase) * np.exp(-2.2 * t)

    # Broadband concussive explosion blast
    blast = _noise(n, "white") * np.exp(-3.5 * t)
    rumble = _noise(n, "pink") * np.exp(-1.8 * t)

    # Shockwave distortion saturation
    sig = sub * 0.65 + blast * 0.5 + rumble * 0.35
    return np.tanh(sig * 1.5) * 0.95


# ─── 2. Lightning Audio Synthesis ──────────────────────────────────────────────

def _gen_lightning_cast(duration: float) -> np.ndarray:
    """High-voltage Tesla coil electric buzzing arc with stochastic sparks."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Tesla ionization buzz (120Hz base with sharp 240Hz, 360Hz, 1200Hz harmonics)
    buzz = (0.5 * np.sin(2 * np.pi * 120.0 * t) +
            0.4 * np.sin(2 * np.pi * 240.0 * t) +
            0.3 * np.sin(2 * np.pi * 360.0 * t) +
            0.3 * np.sin(2 * np.pi * 1200.0 * t + np.sin(2 * np.pi * 45.0 * t) * 4.0))

    # Electric spark discharge bursts
    spark_noise = _noise(n, "white") * (np.sin(2 * np.pi * 60.0 * t) > 0.3).astype(float)
    env = np.exp(-1.8 * (duration - t)) * (1.0 - np.exp(-15.0 * t))
    return (buzz * 0.55 + spark_noise * 0.45) * env


def _gen_lightning_strike(duration: float) -> np.ndarray:
    """Supersonic crack transient followed by rolling 35Hz thunder detonation."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Instantaneous supersonic crack (first 0.04s)
    crack_len = int(SAMPLE_RATE * 0.04)
    crack = np.zeros(n)
    crack[:crack_len] = _noise(crack_len, "white") * np.exp(-np.linspace(0, 8.0, crack_len))

    # Deep seismic thunder sub (36Hz)
    thunder_sub = np.sin(2 * np.pi * 36.0 * t) * np.exp(-1.8 * t)

    # Rolling chaotic rumble with multi-phase echoes
    rumble = _noise(n, "pink") * (1.0 + 0.5 * np.sin(2 * np.pi * 7.5 * t)) * np.exp(-1.4 * t)

    sig = crack * 0.85 + thunder_sub * 0.6 + rumble * 0.45
    return np.clip(sig, -1.0, 1.0)


# ─── 3. Ice Audio Synthesis ────────────────────────────────────────────────────

def _gen_ice_cast(duration: float) -> np.ndarray:
    """Crystalline frost chime with pure harmonic crystal resonance."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # High crystalline bell harmonics
    chimes = [1480.0, 2220.0, 2960.0, 4440.0]
    crystal_sig = np.zeros(n)
    for i, f in enumerate(chimes):
        st = i * 0.05
        mask = t >= st
        crystal_sig[mask] += (
            np.sin(2 * np.pi * f * (t[mask] - st)) *
            np.exp(-4.5 * (t[mask] - st)) * (1.0 / (i + 1))
        )

    # Frost breath shimmer
    frost_shimmer = _noise(n, "white") * np.exp(-3.0 * t) * 0.15
    return crystal_sig * 0.65 + frost_shimmer


def _gen_ice_shatter(duration: float) -> np.ndarray:
    """Shattering crystal glacier fracture with glass shard tinkles."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Immediate shatter impact noise
    impact = _noise(n, "white") * np.exp(-9.0 * t)

    # Multi-frequency resonant glass pings (2400Hz, 3200Hz, 4100Hz, 5800Hz)
    pings = [2400.0, 3200.0, 4100.0, 5800.0]
    shard_sig = np.zeros(n)
    for i, freq in enumerate(pings):
        delay = i * 0.03 + np.random.uniform(0, 0.02)
        mask = t >= delay
        shard_sig[mask] += (
            np.sin(2 * np.pi * freq * (t[mask] - delay)) *
            np.exp(-12.0 * (t[mask] - delay)) * 0.3
        )

    return (impact * 0.7 + shard_sig * 0.5) * np.clip(1.0 - t / duration, 0.0, 1.0)


# ─── 4. Nature Audio Synthesis ─────────────────────────────────────────────────

def _gen_nature_chimes(duration: float) -> np.ndarray:
    """Ascending celestial pentatonic harp arpeggio (D5, F#5, A5, C#6, E6)."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    notes = [587.33, 739.99, 880.00, 1108.73, 1318.51]  # D5, F#5, A5, C#6, E6
    sig = np.zeros(n)
    for i, freq in enumerate(notes):
        st = i * 0.08
        mask = t >= st
        # Sine fundamental + delicate 2nd harmonic
        note_wave = (
            np.sin(2 * np.pi * freq * (t[mask] - st)) +
            0.35 * np.sin(4 * np.pi * freq * (t[mask] - st))
        )
        sig[mask] += note_wave * np.exp(-3.8 * (t[mask] - st)) * 0.35

    # Gentle forest wind breeze
    breeze = _noise(n, "pink") * np.sin(np.pi * t / duration) * 0.12
    return sig + breeze


def _gen_nature_bloom_chord(duration: float) -> np.ndarray:
    """Majestic blooming World Tree chord with singing bowl resonance."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Warm D Major 9th chord (D3, A3, F#4, C#5, E5)
    chord_freqs = [146.83, 220.00, 369.99, 554.37, 659.25]
    sig = np.zeros(n)
    for freq in chord_freqs:
        # Subtle vibrato on higher harmonics
        vib = 1.0 + 0.008 * np.sin(2 * np.pi * 4.5 * t)
        sig += np.sin(2 * np.pi * freq * vib * t) * (1.0 / math.sqrt(freq / 100.0))

    env = np.sin(np.pi * (t / duration) ** 0.7) ** 1.5
    return (sig / len(chord_freqs)) * env * 0.85


# ─── 5. Shadow Audio Synthesis ─────────────────────────────────────────────────

def _gen_shadow_singularity(duration: float) -> np.ndarray:
    """Sub-bass dark matter singularity drone with ominous frequency descent."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Descending gravitational carrier (55Hz -> 28Hz)
    freq = 55.0 * np.exp(-0.8 * t)
    phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    sub = np.sin(phase) + 0.4 * np.sin(2.0 * phase)

    # Phase-modulated ring modulator eerie tone
    ring_mod = np.sin(2 * np.pi * 180.0 * t) * np.sin(2 * np.pi * 28.0 * t)
    dark_noise = _noise(n, "pink") * np.sin(2 * np.pi * 12.0 * t) * 0.3

    env = np.sin(np.pi * t / duration) ** 0.8
    return (sub * 0.6 + ring_mod * 0.25 + dark_noise * 0.25) * env


def _gen_shadow_implosion(duration: float) -> np.ndarray:
    """Gravitational void collapse: Inward vacuum suction sweep + dark shockwave."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Reverse suction build-up (first 65% of time)
    suction_t = duration * 0.65
    n_suction = int(SAMPLE_RATE * suction_t)
    suction = np.zeros(n)
    suction_x = np.linspace(0, 1.0, n_suction)
    suction[:n_suction] = _noise(n_suction, "white") * (suction_x ** 3.0) * 0.7

    # Sudden sub-bass implosion pulse at suction_t
    pulse_mask = t >= suction_t
    t_pulse = t[pulse_mask] - suction_t
    implosion_sub = np.sin(2 * np.pi * 32.0 * t_pulse) * np.exp(-4.0 * t_pulse)
    implosion_burst = _noise(len(t_pulse), "pink") * np.exp(-5.0 * t_pulse)

    sig = suction
    sig[pulse_mask] += (implosion_sub * 0.7 + implosion_burst * 0.5)
    return np.tanh(sig * 1.4) * 0.9


# ─── 6. Water Audio Synthesis ──────────────────────────────────────────────────

def _gen_water_torrent(duration: float) -> np.ndarray:
    """Pressurized hydrodynamic vortex with rushing aquatic flow."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Frequency-modulated liquid resonance (320Hz modulated by 14Hz LFO)
    liquid_lfo = 1.0 + 0.45 * np.sin(2 * np.pi * 14.0 * t)
    liquid_freq = (280.0 + 120.0 * np.sin(2 * np.pi * 4.0 * t)) * liquid_lfo
    phase = 2 * np.pi * np.cumsum(liquid_freq) / SAMPLE_RATE
    flow = np.sin(phase) * 0.45

    # Rushing water noise
    rush = _noise(n, "pink") * 0.4 * liquid_lfo
    env = np.sin(np.pi * t / duration)
    return (flow + rush) * env * 0.9


def _gen_water_tidal_impact(duration: float) -> np.ndarray:
    """Crashing ocean tidal wave with low-frequency splash wash."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Heavy water crash impact
    impact = _noise(n, "white") * np.exp(-4.5 * t)
    # Low hydraulic body (65Hz)
    sub = np.sin(2 * np.pi * 65.0 * t) * np.exp(-3.0 * t)
    # Sustained surf spray wash
    wash = _noise(n, "pink") * np.exp(-1.5 * t) * (1.0 + 0.3 * np.sin(2 * np.pi * 6.0 * t))

    return (impact * 0.5 + sub * 0.4 + wash * 0.45) * np.clip(1.0 - t / duration, 0.0, 1.0)


# ─── 7. Wind Audio Synthesis ───────────────────────────────────────────────────

def _gen_wind_cyclone_whoosh(duration: float) -> np.ndarray:
    """Aerodynamic cyclone gale whoosh with oscillating atmospheric breeze."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Oscillating filter cut sweep
    wind_lfo = 0.5 * (1.0 + np.sin(2 * np.pi * 3.5 * t))
    whoosh = _noise(n, "pink") * (0.3 + 0.7 * wind_lfo)
    high_whistle = np.sin(2 * np.pi * (850.0 + 350.0 * wind_lfo) * t) * 0.2

    env = (np.sin(np.pi * t / duration) ** 2.0)
    return (whoosh * 0.7 + high_whistle * 0.3) * env


def _gen_wind_hurricane_burst(duration: float) -> np.ndarray:
    """Hurricane pressure burst with sharp gust attack and lingering air rush."""
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n, endpoint=False)

    # Rapid gust blast
    blast = _noise(n, "white") * np.exp(-5.0 * t)
    low_gust = np.sin(2 * np.pi * 55.0 * t) * np.exp(-2.5 * t)
    lingering_air = _noise(n, "pink") * np.exp(-1.8 * t)

    return (blast * 0.6 + low_gust * 0.35 + lingering_air * 0.45)
