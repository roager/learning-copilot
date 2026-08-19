"""Vercel entrypoint.

Vercel's Python runtime looks for a top-level `app` in one of a fixed set of
filenames (`index.py` among them) at the project root or inside `src/`/`app/`.
This module only re-exports the existing FastAPI instance from `src.api` so
that runtime behavior is identical to running `src.api:app` directly.

The sys.path insert makes the import work regardless of whether the loader
puts the project root or `src/` on sys.path.
"""

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.api import app  # noqa: E402

__all__ = ["app"]
