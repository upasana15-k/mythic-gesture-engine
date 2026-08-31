"""
Shader loader and cache manager for Mythic Gesture Engine.
Reads GLSL files from assets/shaders/ and compiles ModernGL programs.
"""

from pathlib import Path
from typing import Dict
import moderngl
from utils.logger import get_logger

logger = get_logger(__name__)

_SHADER_DIR = Path(__file__).parent.parent / "assets" / "shaders"


class ShaderManager:
    """Loads, compiles, and caches ModernGL shader programs."""

    def __init__(self, ctx: moderngl.Context) -> None:
        self._ctx = ctx
        self._cache: Dict[str, moderngl.Program] = {}

    def _read(self, filename: str) -> str:
        path = _SHADER_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Shader not found: {path}")
        return path.read_text(encoding="utf-8")

    def load(self, name: str, vert: str, frag: str) -> moderngl.Program:
        """
        Load (or return cached) a shader program.

        Args:
            name: Cache key.
            vert: Vertex shader filename (relative to assets/shaders/).
            frag: Fragment shader filename.

        Returns:
            Compiled moderngl.Program.
        """
        if name in self._cache:
            return self._cache[name]

        vert_src = self._read(vert)
        frag_src = self._read(frag)

        try:
            prog = self._ctx.program(
                vertex_shader=vert_src,
                fragment_shader=frag_src
            )
            self._cache[name] = prog
            logger.debug("Shader compiled: %s (%s + %s)", name, vert, frag)
            return prog
        except Exception as exc:
            logger.error("Shader compile error [%s]: %s", name, exc)
            raise

    def get(self, name: str) -> moderngl.Program:
        """Return a previously loaded shader program by name."""
        if name not in self._cache:
            raise KeyError(f"Shader '{name}' not loaded.")
        return self._cache[name]

    def release(self) -> None:
        """Release all compiled shader programs."""
        for prog in self._cache.values():
            prog.release()
        self._cache.clear()
        logger.debug("All shaders released.")
