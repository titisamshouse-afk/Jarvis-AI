from jarvis_ai.core import JarvisCore


def test_status_intent_contains_service_counts() -> None:
    core = JarvisCore()
    result = core.ask("status")
    assert result["intent"] == "status"
    assert "data" in result
    assert result["data"]["services_total"] == 0


def test_echo_intent_returns_message() -> None:
    core = JarvisCore()
    result = core.ask("echo hello")
    assert result["intent"] == "echo"
    assert result["response"] == "hello"
