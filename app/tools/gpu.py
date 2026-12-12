from app.models.hardware import HardwareResult
from app.tools.safe_exec import run_readonly

def inspect_gpu() -> dict:
    output, error = run_readonly("lspci", [])
    if error:
        return HardwareResult(category="gpu", available=False, warnings=[error]).model_dump()
    devices = [line.strip() for line in output.splitlines()
               if any(word in line.lower() for word in ("vga", "3d controller", "display controller"))]
    return HardwareResult(category="gpu", data={"controllers": devices}).model_dump()
