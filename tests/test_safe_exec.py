from app.tools.safe_exec import run_readonly

def test_arbitrary_command_rejected():
    output, error = run_readonly("bash", ["-c", "echo unsafe"])
    assert output is None
    assert "allow-listed" in error
