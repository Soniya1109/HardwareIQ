import json
from app.models.hardware import HardwareResult
from app.tools.safe_exec import run_readonly

def inspect_storage() -> dict:
    output, error = run_readonly("lsblk", ["-J", "-o", "NAME,TYPE,SIZE,ROTA,TRAN,MODEL,MOUNTPOINT"])
    if error:
        return HardwareResult(category="storage", available=False, warnings=[error]).model_dump()
    try:
        raw = json.loads(output)
        devices = []
        def walk(items):
            for item in items:
                if item.get("type") == "disk":
                    devices.append({
                        "name": item.get("name"),
                        "size": item.get("size"),
                        "model": item.get("model"),
                        "transport": item.get("tran"),
                        "rotational": item.get("rota"),
                        "likely_ssd": item.get("rota") == False,
                        "mountpoints": item.get("mountpoints") or [],
                    })
                walk(item.get("children") or [])
        walk(raw.get("blockdevices", []))
        return HardwareResult(category="storage", data={"disks": devices}).model_dump()
    except (ValueError, TypeError):
        return HardwareResult(category="storage", available=False,
                              warnings=["Could not parse lsblk JSON output."]).model_dump()
