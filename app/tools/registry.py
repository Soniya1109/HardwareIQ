import json
from app.tools.cpu import inspect_cpu
from app.tools.memory import inspect_memory
from app.tools.storage import inspect_storage
from app.tools.gpu import inspect_gpu

TOOLS = {
    "get_cpu_info": inspect_cpu,
    "get_memory_info": inspect_memory,
    "get_storage_info": inspect_storage,
    "get_gpu_info": inspect_gpu,
}

TOOL_SPECS = [
    {"type": "function", "function": {"name": "get_cpu_info", "description": "Read CPU information from the Linux system.", "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}},
    {"type": "function", "function": {"name": "get_memory_info", "description": "Read installed and currently available RAM from /proc/meminfo. Slot count and maximum capacity may be unknown.", "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}},
    {"type": "function", "function": {"name": "get_storage_info", "description": "Read disk devices, size, transport and rotational status using lsblk.", "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}},
    {"type": "function", "function": {"name": "get_gpu_info", "description": "Read GPU/display controller names using lspci.", "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}},
]

def execute_tool(name: str, arguments: str = "{}") -> dict:
    if name not in TOOLS:
        return {"error": "Tool is not allow-listed."}
    try:
        args = json.loads(arguments or "{}")
    except json.JSONDecodeError:
        return {"error": "Invalid tool arguments."}
    if args != {}:
        return {"error": "This tool accepts no arguments."}
    return TOOLS[name]()
