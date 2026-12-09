"""Use a project-local Matplotlib config dir to avoid PermissionError
on ~/.matplotlib font cache locks (common on Windows)."""

import os
from pathlib import Path

_mpl_dir = Path(__file__).resolve().parent / ".mplconfig"
_mpl_dir.mkdir(exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(_mpl_dir)
