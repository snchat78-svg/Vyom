"""Dependency-light Phase 0/1 boundary characterization tests."""

from ai_core.conversation_manager import ConversationManager
from ai_core.conversation_result import ConversationStatus
from command_engine.intent import IntentEngine
from command_engine import executor
from memory.session_memory import SessionMemory
from voice.voice_controller import VoiceController


class FakeSpeechToText:
    error_message = ""

    def is_available(self):
        return True


class FakeTextToSpeech:
    error_message = ""

    def __init__(self):
        self.spoken = []

    def is_available(self):
        return True

    def speak(self, text):
        self.spoken.append(text)
        return {"success": True}

    def stop(self):
        return None


class FakeConversationManager:
    def __init__(self):
        self.voice_messages = []

    def process_voice(self, text):
        self.voice_messages.append(text)
        return {"success": True, "response": "Done", "status": "success"}


class ScriptedSpeechToText(FakeSpeechToText):
    """Hardware-free persistent-STT boundary used by voice lifecycle tests."""

    def __init__(self, events):
        self.events = list(events)
        self.started = 0
        self.stopped = 0
        self.recoveries = 0
        self.listen_calls = []

    def start_session(self):
        self.started += 1
        return True

    def stop_session(self):
        self.stopped += 1

    def recover_session(self):
        self.recoveries += 1
        return self.start_session()

    def listen(self, **kwargs):
        self.listen_calls.append(kwargs)
        event = self.events.pop(0) if self.events else {"status": "silence"}
        if isinstance(event, str):
            return {"success": True, "status": "recognized", "text": event}
        return {"success": False, "text": "", **event}


def run_voice(events):
    manager = FakeConversationManager()
    stt = ScriptedSpeechToText(events)
    tts = FakeTextToSpeech()
    controller = VoiceController(stt, tts, manager)
    assert controller.run() is True
    return controller, stt, tts, manager


def test_conversation_turn_is_bounded_and_structured():
    manager = ConversationManager(max_history=1, executor=lambda text: {"success": True, "message": text})
    result = manager.process_voice("नोटपैड open करो")
    manager.process_text("hello")

    assert result["status"] == ConversationStatus.SUCCESS.value
    turn = manager.snapshot()["history"][0]
    assert set(("timestamp", "source", "input_text", "language", "response_text", "status", "duration_ms")) <= set(turn)
    assert turn["source"] == "text"


def test_conversation_outcomes_use_executor_structure_not_response_wording():
    manager = ConversationManager(executor=lambda text: {"success": False, "status": "needs_selection", "message": "choose"})
    result = manager.process_voice("open file")
    assert result["status"] == ConversationStatus.NEEDS_SELECTION.value
    assert result["success"] is False


def test_failed_tts_still_prints_answer_to_console():
    manager = FakeConversationManager()
    controller = VoiceController(FakeSpeechToText(), FakeTextToSpeech(), manager)
    printed = []
    controller._safe_print = lambda message: printed.append(str(message))
    controller._speak_response = lambda _message: {
        "success": False,
        "message": "Hindi TTS voice is not installed.",
    }

    result = controller._execute_voice_command("bharat ki rajadhani kya hai")

    assert result["success"] is True
    assert any("Done" in line for line in printed)
    assert any("Hindi TTS voice is not installed" in line for line in printed)


def test_voice_controller_injection_routes_through_conversation_manager():
    manager = FakeConversationManager()
    tts = FakeTextToSpeech()
    controller = VoiceController(FakeSpeechToText(), tts, manager)

    result = controller._execute_voice_command("Vyom, open Notepad")

    assert manager.voice_messages == ["Vyom, open Notepad"]
    assert result["message"] == "Done"
    assert tts.spoken == ["Done"]


def test_wake_only_activates_with_tts_then_starts_command_listener():
    manager = FakeConversationManager()
    stt = ScriptedSpeechToText(["Vyom", "open Notepad"])
    tts = FakeTextToSpeech()
    controller = VoiceController(stt, tts, manager)
    controller.running = True

    activation = controller._wait_for_activation()
    controller._speak_activation_response()
    command = controller._listen_active_command()

    assert activation["activated"] is True
    assert controller.activated is True
    assert controller.state == "listening"
    assert "हाँ, बताइए।" in tts.spoken
    assert command == "open Notepad"
    assert len(stt.listen_calls) == 2


def test_wake_plus_command_strips_wake_and_keeps_session_active():
    controller, _, _, manager = run_voice(["Vyom open Notepad", "exit"])

    assert manager.voice_messages == ["open Notepad"]
    assert controller.activated is False


def test_continuous_commands_do_not_require_another_wake_word():
    _, _, _, manager = run_voice([
        "Vyom", "open Notepad", "close Notepad", "open Excel", "exit"
    ])

    assert manager.voice_messages == ["open Notepad", "close Notepad", "open Excel"]


def test_silence_keeps_active_session_listening():
    _, stt, _, manager = run_voice(["Vyom", {"status": "silence"}, "open Notepad", "exit"])

    assert manager.voice_messages == ["open Notepad"]
    assert len(stt.listen_calls) == 4


def test_device_error_recovers_microphone_and_resumes_active_session():
    _, stt, _, manager = run_voice([
        "Vyom", {"status": "device_error"}, "open Notepad", "exit"
    ])

    assert stt.recoveries == 1
    assert stt.started == 2
    assert manager.voice_messages == ["open Notepad"]


def test_exit_stops_voice_only_after_prior_command_executes():
    controller, stt, tts, manager = run_voice(["Vyom", "open Notepad", "exit"])

    assert manager.voice_messages == ["open Notepad"]
    assert controller.running is False
    assert stt.stopped >= 1
    assert "ठीक है। मैं सुनना बंद कर रहा हूँ।" in tts.spoken


def test_intent_engine_recognizes_hindi_preference_and_self_questions():
    engine = IntentEngine()
    assert engine.detect("hindi men bat karo")["conversation_type"] == "language_preference"
    assert engine.detect("tumhara nam kya hai")["conversation_type"] == "identity"
    assert engine.detect("mera nam kya hai")["conversation_type"] == "user_name"
    assert engine.detect("kya kar rahe ho")["conversation_type"] == "activity"


def test_intent_engine_recognizes_romanized_hindi_conversation():
    engine = IntentEngine()
    assert engine.detect("namaste bhaiya kaise ho")["intent"] == "conversation"
    assert engine.detect("tum kaun ho")["intent"] == "conversation"
    assert engine.detect("kaise ho")["intent"] == "conversation"


def test_intent_engine_characterizes_english_hindi_hinglish_and_close():
    engine = IntentEngine()
    assert engine.detect("open Notepad")["intent"] == "open"
    assert engine.detect("नोटपैड खोल दो")["intent"] == "open"
    assert engine.detect("notepad kholo")["intent"] == "open"
    assert engine.detect("close Notepad")["intent"] == "close_app"


def test_session_memory_records_context_and_selection():
    memory = SessionMemory()
    memory.start_task("open report")
    memory.set_current_file("report.pdf")
    memory.set_pending_selection("report", ["a", "b"])

    assert memory.current_file == "report.pdf"
    assert memory.pending_selection is True
    assert memory.selection_options == ["a", "b"]


def test_executor_fast_paths_keep_open_search_on_tool_manager_and_close_on_live_hwnd(monkeypatch):
    calls = []
    close_calls = []
    close_resolutions = []

    class ToolBoundary:
        selection_manager = None

        def execute(self, intent):
            calls.append(intent)
            return {"success": True, "message": "handled"}

        def _resolve_foreground_for_close(self, target, observed_window):
            close_resolutions.append((target, dict(observed_window or {})))
            return {
                "success": True,
                "window": {"hwnd": 321, "title": "Notepad"},
                "observed_title": "Notepad",
            }

    class CapabilityBoundary:
        def execute(self, action):
            close_calls.append(action)
            return {
                "success": True,
                "stage": "verified",
                "message": "closed",
                "verification": {"verified": True},
            }

    monkeypatch.setattr(executor, "tool_manager", ToolBoundary())
    executor.autonomous_agent.context.clear_task()
    monkeypatch.setattr(
        executor.autonomous_agent,
        "capability_executor",
        CapabilityBoundary(),
    )
    monkeypatch.setattr(
        executor.autonomous_agent.world_state,
        "snapshot",
        lambda *args, **kwargs: {
            "current_window": {"hwnd": 321, "title": "Notepad"},
            "ui": {
                "available": True,
                "coherent": True,
                "active_window": {"hwnd": 321, "title": "Notepad"},
            },
        },
    )
    monkeypatch.setattr(
        executor.response_engine,
        "format",
        lambda **kwargs: "handled",
    )

    executor.execute("open Notepad")
    executor.execute("search file report")
    executor.execute("close Notepad")

    # Open/search remain on their existing ToolManager fast paths. Closing a
    # window must use the verified live-HWND capability, never ProcessManager.
    assert [call["intent"] for call in calls] == ["open", "search_file"]
    assert len(close_resolutions) == 1
    # Target-name comparison is case-insensitive; the resolved live HWND/title is authoritative.
    assert str(close_resolutions[0][0]).casefold() == "notepad"
    assert close_calls == [{
        "action": "close_application",
        "capability": "windows_ui",
        "target": "Notepad",
        "args": {"hwnd": 321},
    }]


def test_executor_unknown_goal_uses_existing_autonomous_agent(monkeypatch):
    calls = []

    class AgentBoundary:
        def run(self, goal, intent):
            calls.append((goal, intent))
            return {"message": "planned", "success": True}

    monkeypatch.setattr(executor, "autonomous_agent", AgentBoundary())
    monkeypatch.setattr(executor.intent_engine, "detect", lambda text: {"intent": "unknown", "target": text})

    executor.execute("prepare my monthly report")

    assert calls == [("prepare my monthly report", {"intent": "unknown", "target": "prepare my monthly report"})]

def test_active_command_capture_is_bounded_for_noisy_microphone():
    stt = ScriptedSpeechToText(["open Notepad"])
    controller = VoiceController(stt, FakeTextToSpeech(), FakeConversationManager())
    controller.running = True

    command = controller._listen_active_command()

    assert command == "open Notepad"
    assert stt.listen_calls[0]["phrase_time_limit"] == 15


def test_console_display_romanizes_hindi_instead_of_writing_devanagari(monkeypatch):
    import sys

    class ASCIIOnlyStream:
        encoding = "utf-8"

        def __init__(self):
            self.parts = []

        def write(self, value):
            assert value.isascii(), "legacy console output must remain ASCII-safe"
            self.parts.append(value)

        def flush(self):
            return None

    stream = ASCIIOnlyStream()
    monkeypatch.setattr(sys, "stdout", stream)

    VoiceController._safe_print("Vyom : हाँ, बताइए।")

    assert stream.parts
    assert "Vyom :" in stream.parts[0]


def test_selection_parser_recovers_common_roman_hindi_stt_number_errors():
    parser = executor.intent_engine
    cases = {
        "number van": "1",
        "number wan": "1",
        "number won": "1",
        "number one": "1",
        "number 1 vala not kaise kholen": "1",
        "option one open": "1",
        "number do kholo": "2",
        "number tree": "3",
    }
    for spoken_text, expected in cases.items():
        assert parser._detect_selection(spoken_text) == expected


def test_selection_parser_does_not_treat_arbitrary_number_mentions_as_choices():
    parser = executor.intent_engine
    assert parser._detect_selection("please explain number theory") is None
    assert parser._detect_selection("what is the number of districts in Rajasthan") is None


def test_factual_unknown_is_not_reported_as_a_successful_answer():
    class Context:
        @staticmethod
        def snapshot():
            return {}

    class Agent:
        context = Context()

    class ToolBoundary:
        selection_manager = None

    class ResponseBoundary:
        last_knowledge_outcome = {
            "answer_status": "unknown",
            "reason": "no_source_or_network_unavailable",
            "source_count": 0,
        }

        @staticmethod
        def format(**_kwargs):
            return "Mujhe bharosemand source nahi mila."

    original_agent = executor.autonomous_agent
    original_tools = executor.tool_manager
    original_response = executor.response_engine
    try:
        executor.autonomous_agent = Agent()
        executor.tool_manager = ToolBoundary()
        executor.response_engine = ResponseBoundary()
        result = executor._natural_response(
            "bharat ki rajadhani kya hai",
            {"success": True, "status": "success", "stage": "conversation", "message": ""},
            {"intent": "conversation"},
        )
    finally:
        executor.autonomous_agent = original_agent
        executor.tool_manager = original_tools
        executor.response_engine = original_response

    assert result["success"] is False
    assert result["status"] == "unknown"
    assert result["stage"] == "knowledge_unknown"
    assert result["knowledge_outcome"]["source_count"] == 0


def test_conflicting_source_outcome_is_not_reported_as_a_successful_answer():
    class Context:
        @staticmethod
        def snapshot():
            return {}

    class Agent:
        context = Context()

    class ToolBoundary:
        selection_manager = None

    class ResponseBoundary:
        last_knowledge_outcome = {
            "answer_status": "conflicting_sources",
            "reason": "source_disagreement",
            "source_count": 2,
        }

        @staticmethod
        def format(**_kwargs):
            return "Sources disagree; unresolved."

    original_agent = executor.autonomous_agent
    original_tools = executor.tool_manager
    original_response = executor.response_engine
    try:
        executor.autonomous_agent = Agent()
        executor.tool_manager = ToolBoundary()
        executor.response_engine = ResponseBoundary()
        result = executor._natural_response(
            "what is the disputed fact?",
            {"success": True, "status": "success", "stage": "conversation", "message": ""},
            {"intent": "conversation"},
        )
    finally:
        executor.autonomous_agent = original_agent
        executor.tool_manager = original_tools
        executor.response_engine = original_response

    assert result["success"] is False
    assert result["status"] == "conflicting_sources"
    assert result["stage"] == "knowledge_conflict"
