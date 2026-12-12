"""Safe command runner: fixed executable and fixed arguments only; never uses a shell."""
from __future__ import annotations
import shutil
import subprocess
from typing import Sequence

ALLOWED = {
    "lscpu": "/usr/bin/lscpu",
    "lsblk": "/usr/bin/lsblk",
    "lspci": "/usr/bin/lspci",
}

def run_readonly(command: str, args: Sequence[str] = ()) -> tuple[str | None, str | None]:
    if command not in ALLOWED:
        return None, "Command is not allow-listed."
    executable = shutil.which(command)
    if not executable:
        return None, f"Required utility '{command}' is not installed."
    # Arguments are supplied by our own code, never by the user or model.
    try:
        result = subprocess.run(
            [executable, *args],
            capture_output=True, text=True, timeout=8, check=False
        )
    except subprocess.TimeoutExpired:
        return None, f"'{command}' timed out."
    if result.returncode != 0:
        return None, (result.stderr.strip() or f"'{command}' failed.")
    return result.stdout, None
