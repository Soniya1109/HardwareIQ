# HardwareIQ — AI-Powered Hardware Assistant

HardwareIQ is a local-first AI-powered conversational assistant that answers questions about a computer's hardware.

It collects hardware information through safe, read-only system inspection tools, converts results into structured data, and uses LLM function calling to provide understandable answers.

The project primarily targets Linux and includes macOS compatibility.

## Features

- CPU inspection and processor identification.
- RAM and memory statistics.
- Storage device inspection.
- GPU and display controller inspection.
- LLM function calling with an explicit tool registry.
- Deterministic local mode without an API key.
- Conversation history for follow-up questions when an LLM is configured.
- Structured hardware results using Pydantic.
- Error handling and automated tests.
- No arbitrary shell execution.
- No automatic sudo or privilege escalation.

## Architecture

1. User asks a natural-language hardware question.
2. The orchestrator processes the question.
3. The model can request approved hardware inspection tools.
4. The registry validates tool names and arguments.
5. Fixed Python functions collect hardware information.
6. Results are converted into structured data.
7. The assistant explains the results in natural language.
8. Without an API key, deterministic local mode provides hardware inspection.

## Technology Stack

- Python
- OpenAI-compatible API and function calling
- Pydantic
- Pytest
- macOS and Linux system utilities

## Requirements

- Python 3.9+
- macOS or Linux
- Optional OpenAI-compatible API key for LLM functionality
- Platform-specific hardware inspection utilities

## Installation

Clone the repository:

```bash
git clone https://github.com/Soniya1109/HardwareIQ.git
cd HardwareIQ
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

Start HardwareIQ:

```bash
python -m app.main
```

Example questions:

- What processor does my computer have?
- How much RAM does my computer have?
- What storage devices are available?
- What graphics processor does my computer use?
- Give me a summary of my hardware configuration.

Type `help` for examples and `exit` to quit.

## Enable LLM Tool Calling

Create a `.env` file using `.env.example` and configure:

```env
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=
HARDWAREIQ_MODEL=gpt-4o-mini
```

Use a compatible provider and model that support tool calling.

Never commit your `.env` file or expose API credentials.

## Testing

Run the automated tests:

```bash
python -m pytest -v
```

The test suite currently covers:

- Rejection of unknown tools.
- Rejection of invalid tool arguments.
- Explicit handling of unknown RAM upgrade specifications.
- Rejection of arbitrary command execution.

## Safety and Security

- **Allow-listed tools:** Only approved hardware inspection functions can be called.
- **No arbitrary shell execution:** Subprocess calls use argument arrays and do not use `shell=True`.
- **Validated arguments:** Model-generated arguments are checked before execution.
- **Read-only inspection:** Hardware tools collect system information without intentionally modifying system settings.
- **Least privilege:** No automatic sudo execution.
- **Bounded execution:** Subprocess timeouts prevent indefinitely hanging inspections.
- **Honest uncertainty:** Unknown hardware specifications are not fabricated.
- **Privacy:** Local deterministic mode does not send hardware information to a remote LLM provider.

## Accuracy and Limitations

- CPU details depend on the information exposed by the operating system.
- Memory statistics describe currently available system memory.
- Memory slot count and maximum supported RAM capacity may not be available.
- Storage classification depends on operating-system information.
- GPU memory and detailed hardware specifications may not be exposed on every system.
- Some hardware information may be unavailable due to operating-system restrictions.
- Missing information is reported as unknown rather than guessed.

## Portability

HardwareIQ primarily targets Linux and includes macOS-compatible hardware inspection for supported system information.

Linux inspection uses utilities and interfaces such as `lscpu`, `/proc/meminfo`, `lsblk` and `lspci`.

macOS inspection uses native system interfaces and utilities such as `sysctl` and `vm_stat`.

Some hardware details and utilities differ between operating systems. Unsupported information is reported with appropriate warnings.

## Future Improvements

- Expand macOS and Linux hardware inspection adapters.
- Add additional read-only system information sources.
- Integrate Ollama or other local LLMs for offline natural-language responses.
- Add richer NVMe and GPU information.
- Add more hardware inspection tests using fixture outputs.
- Introduce an optional HTTP API.

## Project Structure

```text
HardwareIQ/
├── app/
│   ├── ai/
│   │   ├── orchestrator.py
│   │   └── prompts.py
│   ├── models/
│   │   └── hardware.py
│   ├── tools/
│   │   ├── cpu.py
│   │   ├── gpu.py
│   │   ├── memory.py
│   │   ├── registry.py
│   │   ├── safe_exec.py
│   │   └── storage.py
│   ├── config.py
│   └── main.py
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Author

**Soniya Taj B.**

GitHub: https://github.com/Soniya1109

---

**Project:** HardwareIQ — AI-Powered Hardware Assistant