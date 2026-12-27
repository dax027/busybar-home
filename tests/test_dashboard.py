from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest

from busybar_home.clients.fake import FakeDeviceClient
from busybar_home.dashboard import DashboardController


def test_controller_activates_scene_and_tracks_selection() -> None:
    client = FakeDeviceClient()
    controller = DashboardController(client)

    state, snapshot = controller.activate("focus")

    assert state["active_preset"] == "focus"
    assert snapshot.connected is True
    assert client.scenes[-1].front.text == "BUSY"
    assert client.scenes[-1].back.text == "DEEP FOCUS"
    assert client.scenes[-1].rear_cue == "One task. No inbox."


def test_slow_preview_does_not_block_state_or_scene_selection() -> None:
    started, release = Event(), Event()

    class SlowPreview(FakeDeviceClient):
        def front_screen_frame(self):
            started.set()
            assert release.wait(3)
            return super().front_screen_frame()

    client = SlowPreview()
    controller = DashboardController(client)
    with ThreadPoolExecutor(max_workers=2) as pool:
        preview = pool.submit(controller.preview_snapshot)
        try:
            assert started.wait(2)
            assert pool.submit(controller.preview_snapshot).result(timeout=1) is None
            assert pool.submit(controller.state).result(timeout=1)["active_preset"] is None
            state, status = pool.submit(controller.activate, "available").result(timeout=1)
            assert state["active_preset"] == "available" and status.connected
        finally:
            release.set()
        assert preview.result(timeout=1) is not None
    assert client.screen_capture_count == 1


def test_scene_selection_returns_cached_health_without_rereading_device() -> None:
    class StatusFailsAfterFirstRead(FakeDeviceClient):
        reads = 0

        def snapshot(self):
            self.reads += 1
            if self.reads > 1:
                raise TimeoutError("device status timed out")
            return super().snapshot()

    client = StatusFailsAfterFirstRead(battery_percent=61)
    controller = DashboardController(client)
    cached = controller.device_status()

    state, status = controller.activate("available")

    assert state["active_preset"] == "available"
    assert status == cached
    assert client.reads == 1


def test_focus_scene_exposes_busy_checklist_animation() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("focus")
    focus = next(preset for preset in state["presets"] if preset["id"] == "focus")

    assert focus["front"]["text"] == "BUSY"
    assert focus["front_animated"] is True
    assert focus["front_preview"] == "/static/animations/busy_checklist_v2_72x16.webp"


def test_focused_scene_exposes_lock_animation_and_flow_cue() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("focused")
    focused = next(preset for preset in state["presets"] if preset["id"] == "focused")

    assert focused["front"]["text"] == "FOCUSED"
    assert focused["front"]["color"] == "#3FE7FF"
    assert focused["front_animated"] is True
    assert focused["front_preview"] == (
        "/static/animations/focused_lock_72x16.webp?v=20260824-autofocus"
    )
    assert focused["back"]["text"] == "FLOW STATE"
    assert focused["rear_cue"] == "Hold the thread."


def test_concentrating_scene_exposes_neural_animation_and_deep_work_cue() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("concentrating")
    concentrating = next(preset for preset in state["presets"] if preset["id"] == "concentrating")

    assert concentrating["front"]["text"] == "CONCENTRATING"
    assert concentrating["front"]["color"] == "#FFC857"
    assert concentrating["front_animated"] is True
    assert concentrating["front_preview"] == ("/static/animations/concentrating_neural_72x16.webp")
    assert concentrating["back"]["text"] == "DEEP WORK"
    assert concentrating["rear_cue"] == "Working it through."


def test_controller_toggles_dynamic_updates_without_device_command() -> None:
    client = FakeDeviceClient()
    controller = DashboardController(client)

    state = controller.set_dynamic(True)

    assert state["dynamic_enabled"] is True
    assert client.scenes == []


def test_controller_rejects_unknown_scene() -> None:
    controller = DashboardController(FakeDeviceClient())

    with pytest.raises(KeyError):
        controller.activate("unknown")


def test_coding_scene_exposes_terminal_style_and_personal_cue() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("coding")
    coding = next(preset for preset in state["presets"] if preset["id"] == "coding")

    assert coding["front"]["text"] == "CODING"
    assert coding["front_style"] == "terminal"
    assert coding["front_animated"] is True
    assert coding["front_preview"] == "/static/animations/coding_72x16.webp"
    assert coding["rear_cue"] == "Write. Run. Refine."


def test_gaming_scene_exposes_arcade_animation_and_personal_cue() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("gaming")
    gaming = next(preset for preset in state["presets"] if preset["id"] == "gaming")

    assert gaming["front"]["text"] == "GAMING"
    assert gaming["front_animated"] is True
    assert gaming["front_preview"] == "/static/animations/gaming_arcade_72x16.webp"
    assert gaming["back"]["text"] == "PLAYER ONE"
    assert gaming["rear_cue"] == "Relax. Play. Recharge."


def test_meeting_scene_exposes_live_microphone_animation() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("meeting")
    meeting = next(preset for preset in state["presets"] if preset["id"] == "meeting")

    assert meeting["front"]["text"] == "ON A CALL"
    assert meeting["front_animated"] is True
    assert meeting["front_preview"] == "/static/animations/on_a_call_mic_72x16.webp"


def test_away_scene_exposes_brb_clock_animation() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("away")
    away = next(preset for preset in state["presets"] if preset["id"] == "away")

    assert away["front"]["text"] == "BRB"
    assert away["front_animated"] is True
    assert away["front_preview"] == "/static/animations/away_brb_clock_72x16.webp"
    assert away["back"]["text"] == "SHORT BREAK"
    assert away["rear_cue"] == "Pause. Reset. Return."


def test_available_scene_exposes_neon_animation() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("available")
    available = next(preset for preset in state["presets"] if preset["id"] == "available")

    assert available["front"]["text"] == "FREE"
    assert available["front_animated"] is True
    assert available["front_preview"] == "/static/animations/available_neon_72x16.webp"


def test_wife_scene_exposes_heartbeat_inversion_animation() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("wife")
    wife = next(preset for preset in state["presets"] if preset["id"] == "wife")

    assert wife["front"]["text"] == "I ♥ MY WIFE"
    assert wife["front_animated"] is True
    assert wife["front_preview"] == "/static/animations/love_my_wife_72x16.webp"
    assert wife["description"] == "Use when you're in trouble."
    assert wife["back"]["text"] == "LUCKY HUSBAND"
    assert wife["rear_cue"] == "Tell her. Show her."


def test_hacking_scene_exposes_cyberpunk_style_and_personal_cue() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("hacking")
    hacking = next(preset for preset in state["presets"] if preset["id"] == "hacking")

    assert hacking["front"]["text"] == "HACKING"
    assert hacking["front_style"] == "cyberpunk"
    assert hacking["front_animated"] is True
    assert hacking["front_preview"] == "/static/animations/hacking_fawkes_72x16.webp"
    assert hacking["rear_cue"] == "Map. Probe. Learn."


def test_low_social_battery_scene_exposes_battery_style_and_private_cue() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("low-social-battery")
    preset = next(item for item in state["presets"] if item["id"] == "low-social-battery")

    assert preset["front"]["text"] == "LOW SOCIAL"
    assert preset["front_style"] == "low_battery"
    assert preset["front_animated"] is True
    assert preset["front_preview"] == ("/static/animations/low_social_battery_72x16.webp")
    assert preset["back"]["text"] == "SOCIAL BATTERY"
    assert preset["rear_cue"] == "Quiet mode. Recharge."


def test_daydreaming_scene_exposes_sky_style_and_personal_cue() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("daydreaming")
    preset = next(item for item in state["presets"] if item["id"] == "daydreaming")

    assert preset["front"]["text"] == "DAYDREAMING"
    assert preset["front"]["color"] == "#69C6FF"
    assert preset["front_style"] == "daydream"
    assert preset["front_animated"] is True
    assert preset["front_preview"] == "/static/animations/daydreaming_72x16.webp"
    assert preset["back"]["text"] == "WANDER MODE"
    assert preset["rear_cue"] == "Let ideas drift."


def test_get_out_scene_exposes_warning_animation() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("get-out")
    preset = next(item for item in state["presets"] if item["id"] == "get-out")

    assert preset["front"]["text"] == "GET OUT"
    assert preset["front"]["color"] == "#FF3030"
    assert preset["front_animated"] is True
    assert preset["front_preview"] == (
        "/static/animations/get_out_72x16.webp?v=20260825-native-emoji"
    )
    assert preset["back"]["text"] == "ABSOLUTELY NOT"


def test_hungover_scene_exposes_recovery_animation() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("hungover")
    preset = next(item for item in state["presets"] if item["id"] == "hungover")

    assert preset["front"]["text"] == "HUNGOVER"
    assert preset["front"]["color"] == "#A6FF5C"
    assert preset["front_animated"] is True
    assert preset["front_preview"] == "/static/animations/hungover_72x16.webp"
    assert preset["back"]["text"] == "RECOVERY MODE"
    assert preset["rear_cue"] == "Water. Coffee. Survive."


def test_exhausted_scene_exposes_low_energy_animation() -> None:
    controller = DashboardController(FakeDeviceClient())

    state, _snapshot = controller.activate("exhausted")
    preset = next(item for item in state["presets"] if item["id"] == "exhausted")

    assert preset["front"]["text"] == "EXHAUSTED"
    assert preset["front"]["color"] == "#9AC4FF"
    assert preset["front_animated"] is True
    assert preset["front_preview"] == "/static/animations/exhausted_72x16.webp"
    assert preset["back"]["text"] == "POWER SAVE"
    assert preset["rear_cue"] == "Minimum viable effort."
