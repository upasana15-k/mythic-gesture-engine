"""
Core ModernGL renderer for Mythic Gesture Engine.
Offscreen GPU renderer with:
  - Particle pass (additive blend)
  - GPU lightning bolt (fragment shader)
  - Dual-pass Gaussian bloom with lens-dirt fringe
  - Screen FX pass (heat, chroma-aberration, vignette, grain, flash)
"""

import numpy as np
import moderngl
from typing import Optional, Tuple, Dict, Any
from renderer.shaders import ShaderManager
from utils.logger import get_logger

logger = get_logger(__name__)

# Fullscreen quad: positions + texcoords
_QUAD_VERTS = np.array([
    -1.0,  1.0,  0.0, 1.0,
    -1.0, -1.0,  0.0, 0.0,
     1.0,  1.0,  1.0, 1.0,
     1.0, -1.0,  1.0, 0.0,
], dtype=np.float32)

_PARTICLE_FLOATS = 14
_MAX_PARTICLES   = 20_000


class GLRenderer:
    """
    GPU rendering subsystem for MGE.
    Five render passes: particles → lightning → bloom-H → bloom-V → screen-fx.
    """

    def __init__(self, width: int, height: int, title: str = "Mythic Gesture Engine") -> None:
        self.width  = width
        self.height = height
        self._time  = 0.0

        self._ctx = moderngl.create_context(standalone=True)
        logger.info("ModernGL standalone context created. GL version: %s", self._ctx.version_code)

        self._ctx.enable(moderngl.BLEND)
        self._ctx.enable(moderngl.PROGRAM_POINT_SIZE)

        self._shaders = ShaderManager(self._ctx)
        self._setup_shaders()
        self._setup_particle_system()
        self._setup_fbos()
        self._setup_lightning_quad()

        self._active_particles = 0
        logger.info("GLRenderer initialized offscreen: %dx%d", width, height)

    # ── Shader setup ──────────────────────────────────────────────────────────

    def _setup_shaders(self) -> None:
        self._prog_particle  = self._shaders.load("particle",   "particle.vert",  "particle.frag")
        self._prog_bloom     = self._shaders.load("bloom",      "bloom.vert",     "bloom.frag")
        self._prog_bg        = self._shaders.load("bg",         "bg.vert",        "bg.frag")
        self._prog_lightning = self._shaders.load("lightning",  "bloom.vert",     "lightning.frag")
        self._prog_screen_fx = self._shaders.load("screen_fx",  "bloom.vert",     "screen_fx.frag")

    # ── Buffer / VAO setup ────────────────────────────────────────────────────

    def _setup_particle_system(self) -> None:
        self._particle_vbo = self._ctx.buffer(
            reserve=_MAX_PARTICLES * _PARTICLE_FLOATS * 4
        )
        self._particle_vao = self._ctx.vertex_array(
            self._prog_particle,
            [(self._particle_vbo,
              "2f 4f 4f 1f 1f 1f 1i",
              "in_position", "in_color_start", "in_color_end",
              "in_size", "in_life_frac", "in_rotation", "in_type")]
        )

    def _make_quad_vao(self, prog) -> moderngl.VertexArray:
        qvbo = self._ctx.buffer(_QUAD_VERTS.tobytes())
        return self._ctx.vertex_array(prog, [(qvbo, "2f 2f", "in_position", "in_texcoord")])

    def _setup_fbos(self) -> None:
        def make_fbo():
            t = self._ctx.texture((self.width, self.height), 4)
            t.filter = (moderngl.LINEAR, moderngl.LINEAR)
            return self._ctx.framebuffer(color_attachments=[t]), t

        self._particle_fbo,  self._particle_tex  = make_fbo()
        self._bloom_fbo,     self._bloom_tex      = make_fbo()
        self._composite_fbo, self._composite_tex  = make_fbo()
        self._screen_fx_fbo, self._screen_fx_tex  = make_fbo()

        self._bloom_vao      = self._make_quad_vao(self._prog_bloom)
        self._quad_vao       = self._make_quad_vao(self._prog_bg)
        self._lightning_vao  = self._make_quad_vao(self._prog_lightning)
        self._screen_fx_vao  = self._make_quad_vao(self._prog_screen_fx)

    def _setup_lightning_quad(self) -> None:
        self._lightning_active    = False
        self._lightning_p1        = (0.0, 0.0)
        self._lightning_p2        = (0.0, 0.0)
        self._lightning_color     = (0.6, 0.8, 1.0, 1.0)
        self._lightning_intensity = 0.0

    # ── Public upload API ─────────────────────────────────────────────────────

    def upload_particles(self, particle_data: np.ndarray, count: int) -> None:
        if count == 0:
            self._active_particles = 0
            return
        self._particle_vbo.write(particle_data[:count].tobytes())
        self._active_particles = count

    def set_lightning(self, p1, p2, color=(0.6, 0.8, 1.0, 1.0), intensity=1.0) -> None:
        self._lightning_active    = True
        self._lightning_p1        = p1
        self._lightning_p2        = p2
        self._lightning_color     = color
        self._lightning_intensity = float(intensity)

    def set_lightning_points(self, p1, p2, color=(0.6, 0.8, 1.0, 1.0), intensity=1.0, branches=4) -> None:
        self._lightning_active    = True
        self._lightning_p1        = p1
        self._lightning_p2        = p2
        self._lightning_color     = color
        self._lightning_intensity = float(intensity)

    def clear_lightning(self) -> None:
        self._lightning_active    = False
        self._lightning_intensity = 0.0

    # ── Render ────────────────────────────────────────────────────────────────

    def render_frame(self, dt: float, screen_fx_uniforms: Dict[str, Any]) -> np.ndarray:
        """
        Five-pass render pipeline.
        Returns RGBA numpy array (height, width, 4) of the VFX + screen-fx overlay.
        """
        self._time += dt
        res = (float(self.width), float(self.height))

        # ── Pass 1: Particles → particle_fbo (additive) ─────────────────────
        self._particle_fbo.use()
        self._ctx.clear(0.0, 0.0, 0.0, 0.0)

        if self._active_particles > 0:
            self._ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE)
            if "u_resolution" in self._prog_particle:
                self._prog_particle["u_resolution"] = res
            self._particle_vao.render(moderngl.POINTS, vertices=self._active_particles)

        # ── Pass 1b: Lightning onto particle_fbo ────────────────────────────
        if self._lightning_active:
            self._ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE)
            p = self._prog_lightning
            p["u_resolution"] = res
            p["u_time"]        = self._time
            p["u_p1"]          = self._lightning_p1
            p["u_p2"]          = self._lightning_p2
            p["u_color"]       = self._lightning_color
            p["u_intensity"]   = self._lightning_intensity
            self._lightning_vao.render(moderngl.TRIANGLE_STRIP)

        # ── Pass 2: Bloom horizontal → bloom_fbo ────────────────────────────
        self._bloom_fbo.use()
        self._ctx.clear(0.0, 0.0, 0.0, 0.0)
        self._ctx.blend_func = (moderngl.ONE, moderngl.ZERO)
        self._particle_tex.use(0)
        pb = self._prog_bloom
        if "u_texture"    in pb: pb["u_texture"]    = 0
        if "u_resolution" in pb: pb["u_resolution"] = res
        if "u_pass"       in pb: pb["u_pass"]       = 0
        if "u_threshold"  in pb: pb["u_threshold"]  = 0.40   # clean bloom on highlights
        if "u_intensity"  in pb: pb["u_intensity"]  = 0.90   # luminous soft glow
        self._bloom_vao.render(moderngl.TRIANGLE_STRIP)

        # ── Pass 3: Bloom vertical composite → composite_fbo ────────────────
        self._composite_fbo.use()
        self._ctx.clear(0.0, 0.0, 0.0, 0.0)
        self._ctx.blend_func = (moderngl.ONE, moderngl.ZERO)
        self._particle_tex.use(0)
        self._bloom_tex.use(1)
        if "u_texture"      in pb: pb["u_texture"]      = 0
        if "u_bloom_texture" in pb: pb["u_bloom_texture"] = 1
        if "u_pass"         in pb: pb["u_pass"]         = 1
        if "u_intensity"    in pb: pb["u_intensity"]    = 0.90
        self._bloom_vao.render(moderngl.TRIANGLE_STRIP)

        # ── Pass 4: Screen FX → screen_fx_fbo ───────────────────────────────
        self._screen_fx_fbo.use()
        self._ctx.clear(0.0, 0.0, 0.0, 0.0)
        self._ctx.blend_func = (moderngl.ONE, moderngl.ZERO)
        self._composite_tex.use(0)

        sfx = self._prog_screen_fx
        if "u_texture"       in sfx: sfx["u_texture"]       = 0
        if "u_time"          in sfx: sfx["u_time"]          = self._time
        if "u_shake_offset"  in sfx:
            sfx["u_shake_offset"]  = screen_fx_uniforms.get("u_shake_offset", (0.0, 0.0))
        if "u_flash_color"   in sfx:
            sfx["u_flash_color"]   = screen_fx_uniforms.get("u_flash_color", (0.0, 0.0, 0.0, 0.0))
        if "u_ambient_light" in sfx:
            sfx["u_ambient_light"] = screen_fx_uniforms.get("u_ambient_light", (0.0, 0.0, 0.0, 0.0))
        if "u_vignette"      in sfx:
            sfx["u_vignette"]      = screen_fx_uniforms.get("u_vignette", 0.15)
        if "u_chroma"        in sfx:
            sfx["u_chroma"]        = screen_fx_uniforms.get("u_chroma", 0.0)
        if "u_heat"          in sfx:
            sfx["u_heat"]          = screen_fx_uniforms.get("u_heat", 0.0)
        if "u_flare"         in sfx:
            sfx["u_flare"]         = screen_fx_uniforms.get("u_flare", 0.0)
        self._screen_fx_vao.render(moderngl.TRIANGLE_STRIP)

        # ── Readback ─────────────────────────────────────────────────────────
        raw   = self._screen_fx_fbo.read(components=4)
        arr   = np.frombuffer(raw, dtype=np.uint8).reshape((self.height, self.width, 4))
        return np.flipud(arr)

    # ── Cleanup ───────────────────────────────────────────────────────────────

    def release(self) -> None:
        self._shaders.release()
        for obj in [
            self._particle_fbo,  self._bloom_fbo,
            self._composite_fbo, self._screen_fx_fbo,
            self._particle_tex,  self._bloom_tex,
            self._composite_tex, self._screen_fx_tex,
            self._particle_vbo,  self._particle_vao,
            self._quad_vao,      self._bloom_vao,
            self._lightning_vao, self._screen_fx_vao,
        ]:
            try:
                obj.release()
            except Exception:
                pass
        logger.info("GLRenderer released.")
