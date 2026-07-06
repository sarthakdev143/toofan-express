"""Root-level pytest configuration."""
from __future__ import annotations

import sys
from pathlib import Path

# Add packages/shared to path so tests can import toofan_shared
sys.path.insert(0, str(Path(__file__).parent.parent / "packages" / "shared"))
