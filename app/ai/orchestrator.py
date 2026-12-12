import json
from openai import OpenAI
from app.config import API_KEY, BASE_URL, MODEL
from app.ai.prompts import SYSTEM_PROMPT
from app.tools.registry import TOOL_SPECS, execute_tool

class HardwareAssistant:
    def __init__(self):
        self.client = OpenAI(api_key=API_KEY, base_url=BASE_URL) if API_KEY else None
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    def ask(self, question: str) -> str:
        if not question.strip():
            return "Please enter a question."
        if self.client is None:
            return self._local_mode(question)
        self.history.append({"role": "user", "content": question})
        try:
            for _ in range(5):
                response = self.client.chat.completions.create(
                    model=MODEL, messages=self.history, tools=TOOL_SPECS,
                    tool_choice="auto", temperature=0.1
                )
                message = response.choices[0].message
                if not message.tool_calls:
                    answer = message.content or "I couldn't produce an answer."
                    self.history.append({"role": "assistant", "content": answer})
                    return answer
                self.history.append({
                    "role": "assistant",
                    "content": message.content,
                    "tool_calls": [tc.model_dump(exclude_none=True) for tc in message.tool_calls]
                })
                for call in message.tool_calls:
                    result = execute_tool(call.function.name, call.function.arguments)
                    self.history.append({
                        "role": "tool", "tool_call_id": call.id,
                        "content": json.dumps(result)
                    })
            return "I reached the tool-call limit. Please ask a narrower question."
        except Exception as exc:
            return f"AI service error: {type(exc).__name__}. Check your API configuration and connection."

    def _local_mode(self, question: str) -> str:
        """Deterministic no-key mode makes the project runnable without an external LLM."""
        q = question.lower()
        selected = []
        if any(x in q for x in ("cpu", "processor", "core", "thread")):
            selected.append(("CPU", "get_cpu_info"))
        if any(x in q for x in ("ram", "memory")):
            selected.append(("RAM", "get_memory_info"))
        if any(x in q for x in ("disk", "ssd", "storage", "nvme")):
            selected.append(("Storage", "get_storage_info"))
        if any(x in q for x in ("gpu", "graphics", "graphic", "display")):
            selected.append(("GPU", "get_gpu_info"))
        if not selected:
            return ("I can inspect CPU, RAM, storage and GPU information. "
                    "Ask a question such as 'How much RAM do I have?'")
        lines = ["Hardware inspection results:"]
        for label, tool in selected:
            result = execute_tool(tool)
            lines.append(f"\n{label}:")
            if not result.get("available", True):
                lines.append("Unavailable: " + "; ".join(result.get("warnings", [])))
                continue
            for key, value in result.get("data", {}).items():
                lines.append(f"- {key}: {value}")
            for warning in result.get("warnings", []):
                lines.append(f"- Note: {warning}")
        lines.append("\nThis is verified system output; unknown specifications are not inferred.")
        return "\n".join(lines)
