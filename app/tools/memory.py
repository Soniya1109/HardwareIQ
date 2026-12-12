
import platform
import subprocess
from pathlib import Path

from app.models.hardware import HardwareResult


def inspect_memory() -> dict:
    system = platform.system()

    if system == "Darwin":
        return inspect_macos_memory()

    return inspect_linux_memory()


def inspect_macos_memory() -> dict:
    data = {
        "total_gib": None,
        "available_gib": None,
        "used_estimate_gib": None,
        "source": "macOS sysctl and vm_stat",
        "memory_slots": "unknown",
        "maximum_supported_capacity": "unknown",
    }

    warnings = [
        "Memory slot count and maximum supported capacity are not reliably exposed by these macOS commands."
    ]

    try:
        total_output = subprocess.run(
            ["/usr/sbin/sysctl", "-n", "hw.memsize"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )

        total_bytes = int(total_output.stdout.strip())
        total_gib = total_bytes / (1024 ** 3)

        vm_output = subprocess.run(
            ["/usr/bin/vm_stat"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )

        output = vm_output.stdout
        page_size = 4096

        if "page size of" in output:
            page_size = int(
                output.split("page size of")[1].split("bytes")[0].strip()
            )

        available_pages = 0

        for line in output.splitlines():
            if line.startswith(
                ("Pages free:", "Pages inactive:", "Pages speculative:")
            ):
                value = line.split(":")[1].strip().rstrip(".")
                available_pages += int(value.replace(",", ""))

        available_gib = (available_pages * page_size) / (1024 ** 3)

        data.update({
            "total_gib": round(total_gib, 2),
            "available_gib": round(available_gib, 2),
            "used_estimate_gib": round(
                max(0, total_gib - available_gib), 2
            ),
        })

        return HardwareResult(
            category="memory",
            data=data,
            warnings=warnings,
        ).model_dump()

    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        warnings.append("Could not read complete macOS memory information: " + str(exc))

        return HardwareResult(
            category="memory",
            available=False,
            data=data,
            warnings=warnings,
        ).model_dump()


def inspect_linux_memory() -> dict:
    meminfo = Path("/proc/meminfo")

    data = {
        "total_gib": None,
        "available_gib": None,
        "used_estimate_gib": None,
        "source": "/proc/meminfo",
        "memory_slots": "unknown",
        "maximum_supported_capacity": "unknown",
    }

    if not meminfo.exists():
        return HardwareResult(
            category="memory",
            available=False,
            data=data,
            warnings=["/proc/meminfo is unavailable."],
        ).model_dump()

    values = {}

    try:
        for line in meminfo.read_text().splitlines():
            if ":" in line:
                key, raw = line.split(":", 1)
                parts = raw.strip().split()

                if parts and parts[0].isdigit():
                    values[key] = int(parts[0])

    except PermissionError:
        return HardwareResult(
            category="memory",
            available=False,
            data=data,
            warnings=["Permission denied reading /proc/meminfo."],
        ).model_dump()

    total = values.get("MemTotal")
    available = values.get("MemAvailable")

    data.update({
        "total_gib": round(total / 1024 / 1024, 2) if total is not None else None,
        "available_gib": round(available / 1024 / 1024, 2) if available is not None else None,
        "used_estimate_gib": round(
            (total - available) / 1024 / 1024, 2
        ) if total is not None and available is not None else None,
    })

    return HardwareResult(
        category="memory",
        data=data,
        warnings=[
            "DIMM slot count and maximum capacity are not reliably exposed by /proc/meminfo."
        ],
    ).model_dump()
