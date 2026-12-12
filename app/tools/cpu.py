
import platform
import subprocess

from app.models.hardware import HardwareResult
from app.tools.safe_exec import run_readonly


def inspect_cpu() -> dict:
    if platform.system() == "Darwin":
        return inspect_macos_cpu()

    return inspect_linux_cpu()


def inspect_macos_cpu() -> dict:
    data = {}

    commands = {
        "Processor": ["sysctl", "-n", "machdep.cpu.brand_string"],
        "Architecture": ["uname", "-m"],
        "Logical CPUs": ["sysctl", "-n", "hw.logicalcpu"],
        "Physical CPU Cores": ["sysctl", "-n", "hw.physicalcpu"],
        "CPU Frequency": ["sysctl", "-n", "hw.cpufrequency"],
    }

    for label, command in commands.items():
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=5,
                check=True,
            )

            value = result.stdout.strip()

            if label == "CPU Frequency" and value.isdigit():
                value = f"{int(value) / 1_000_000:.0f} MHz"

            if value:
                data[label] = value

        except (OSError, subprocess.SubprocessError):
            continue

    if not data:
        return HardwareResult(
            category="cpu",
            available=False,
            warnings=["Could not retrieve CPU information from macOS."]
        ).model_dump()

    return HardwareResult(
        category="cpu",
        data=data,
        warnings=["CPU frequency may not represent the current operating frequency."]
    ).model_dump()


def inspect_linux_cpu() -> dict:
    output, error = run_readonly("lscpu")

    if error:
        return HardwareResult(
            category="cpu",
            available=False,
            warnings=[error]
        ).model_dump()

    parsed = {}

    for line in output.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            parsed[key.strip()] = value.strip()

    wanted = [
        "Architecture",
        "CPU(s)",
        "Model name",
        "Thread(s) per core",
        "Core(s) per socket",
        "Socket(s)",
        "CPU max MHz",
    ]

    data = {key: parsed[key] for key in wanted if key in parsed}

    return HardwareResult(category="cpu", data=data).model_dump()
