from app.tools.registry import execute_tool

def test_unknown_tool_rejected():
    assert execute_tool("run_shell", "{}") == {"error": "Tool is not allow-listed."}

def test_tool_arguments_rejected():
    assert execute_tool("get_memory_info", '{"command":"whoami"}') == {
        "error": "This tool accepts no arguments."
    }

def test_memory_result_has_explicit_unknown_upgrade_fields():
    result = execute_tool("get_memory_info")
    assert result["category"] == "memory"
    assert "memory_slots" in result["data"]
    assert "maximum_supported_capacity" in result["data"]
