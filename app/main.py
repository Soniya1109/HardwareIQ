from app.ai.orchestrator import HardwareAssistant

BANNER = """
 _   _               _                     _  ___
| | | |__ _ _ __ __| |_      _____  _ __  | |/ (_) __ _
| |_| / _` | '__/ _` \\ \\ /\\ / / _ \\| '__| | ' /| |/ _` |
|  _  | (_| | | | (_| |\\ V  V / (_) | |    | . \\| | (_| |
|_| |_|\\__,_|_|  \\__,_| \\_/\\_/ \\___/|_|    |_|\\_\\_|\\__, |
                                                        |___/
AI-powered Linux Hardware Assistant
Type 'exit' to quit. Type 'help' for examples.
"""

def main():
    assistant = HardwareAssistant()
    print(BANNER)
    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if question.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break
        if question.lower() == "help":
            print("Try: How much RAM do I have? | What CPU is installed? | Is my disk SSD? | What GPU do I have?")
            continue
        print("\nHardwareIQ:", assistant.ask(question))

if __name__ == "__main__":
    main()
