# HardwareIQ — AI-powered Linux Hardware Assistant

HardwareIQ is a local-first conversational assistant that answers questions about a Linux laptop's hardware. It gathers facts from read-only system interfaces and allow-listed utilities, normalises them into structured data, and uses an LLM with function/tool calling to explain the results.

## Features

- CPU inspection via `lscpu`
- RAM inspection via `/proc/meminfo`
- Storage inspection via `lsblk` JSON output
- GPU/display controller inspection via `lspci`
- LLM function calling with an explicit tool registry
- Deterministic no-API-key mode for basic demonstrations
- Conversation history for follow-up questions when an LLM is configured
- Pydantic result model, error handling and tests
- No arbitrary shell execution and no automatic `sudo`

## Architecture

1. User asks a natural-language question in the CLI.
2. The orchestrator sends the question and approved function definitions to an OpenAI-compatible chat-completions API.
3. The model may request one or more named tools.
4. The registry validates the tool name and arguments, then calls a fixed Python function.
5. The function gathers read-only hardware data and returns structured JSON.
6. The tool result is returned to the model, which writes a plain-language answer.
7. If no API key is configured, deterministic local mode provides hardware inspection without sending data off-device.

## Requirements

- Linux (Ubuntu/Debian recommended)
- Python 3.10+
- Optional: an OpenAI-compatible API key for natural-language LLM orchestration
- Optional system utilities: `lscpu`, `lsblk`, `lspci` (`pciutils` package provides `lspci`)

## Installation

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd HardwareIQ
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

For Ubuntu/Debian, install optional inspection utilities:

```bash
sudo apt update
sudo apt install util-linux pciutils
```

The application itself does not invoke `sudo`.

## Run without an external LLM

No API key is required for deterministic local inspection:

```bash
python -m app.main
```

Example questions:
- How much RAM do I have?
- What CPU is installed?
- Is my disk an SSD?
- What GPU do I have?

## Enable LLM tool calling

Set values in `.env`:

```env
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=
HARDWAREIQ_MODEL=gpt-4o-mini
```

For a compatible provider, set `OPENAI_BASE_URL` to its documented API endpoint and select a model that supports tool calling. Do not commit `.env`.

Then run:

```bash
python -m app.main
```

## Tests

```bash
pytest -q
```

Tests include rejection of unknown tools, rejection of model-supplied arguments, and verification that unsupported RAM-upgrade facts remain explicitly unknown.

## Safety and trust decisions

- **Allow-list:** only four fixed tool names are exposed to the model.
- **No shell:** subprocess calls use argument arrays and never `shell=True`.
- **No model-controlled command strings:** the model cannot choose executable names or command arguments.
- **Read-only:** commands and procfs reads inspect state only.
- **Least privilege:** no automatic privilege escalation. If a future feature needs privileged firmware data, it should explain the limitation and ask the user to run a separately reviewed read-only command.
- **Bounded execution:** subprocess timeout prevents a hung inspection command.
- **Honest uncertainty:** DIMM slot count and maximum motherboard capacity are reported as unknown unless a trustworthy source is implemented.
- **Privacy:** deterministic mode does not send hardware data to a remote service. LLM mode sends the user question and only the tool outputs needed for the answer to the configured provider.

## Accuracy and limitations

- `lscpu` reports CPU details exposed by the kernel.
- `/proc/meminfo` reports current memory statistics; it does not identify physical DIMM slots or motherboard capacity.
- `lsblk` reports block devices. A non-rotational disk is likely solid-state, but this alone does not prove NVMe; the transport field is shown separately.
- `lspci` lists detected PCI display controllers; it may not provide full GPU memory details.
- Some systems omit model names or hide firmware details. Missing information is not fabricated.
- Hardware upgrade compatibility requires authoritative motherboard/laptop documentation and is intentionally not guessed.

## Portability

The core implementation targets Linux. Utilities may be missing on minimal distributions; the tool returns a clear warning rather than crashing. Procfs and sysfs availability varies by environment, including containers and virtual machines.

## Future improvements

- Add distro-aware adapters and `/sys` fallback readers.
- Add optional, user-approved `dmidecode` integration with narrowly scoped permissions.
- Add Ollama/local-model adapter for fully offline natural-language responses.
- Add persistent, privacy-conscious conversation sessions.
- Add richer NVMe and GPU details with dedicated read-only parsers.
- Add integration tests using fixture command outputs.

## Project structure

```text
app/
  ai/          # LLM orchestration and system prompt
  api/         # reserved for optional HTTP API
  models/      # validated result models
  tools/       # allow-listed hardware inspection functions
  services/    # reserved for service-layer expansion
tests/         # safety and tool tests
```

## Author

Soniya Taj B
