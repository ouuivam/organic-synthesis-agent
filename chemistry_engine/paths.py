import os
import shutil
import sys
from pathlib import Path


def find_aizynth_exe():
    custom_path = os.getenv("AIZYNTH_EXE")

    if custom_path:
        custom_exe = Path(custom_path).expanduser()

        if custom_exe.is_file():
            return custom_exe

        return None

    detected_path = shutil.which("aizynthcli")

    if detected_path:
        return Path(detected_path)

    python_dir = Path(sys.executable).parent

    candidates = [
        python_dir / "aizynthcli.exe",
        python_dir / "Scripts" / "aizynthcli.exe",
    ]

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    return None