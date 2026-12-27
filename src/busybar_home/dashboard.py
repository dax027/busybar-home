"""State and presets for the local dashboard."""

from collections.abc import AsyncIterator
from dataclasses import dataclass, replace
from threading import Lock

from busybar_home.client import DeviceClient
from busybar_home.models import (
    DeviceLog,
    DeviceSnapshot,
    DisplayAnimation,
    DisplayFrame,
    DisplayScene,
    FrontStyle,
)
from busybar_home.ticker import TickerConfig, build_ticker_scene


@dataclass(frozen=True, slots=True)
class ScenePreset:
    """A named, selectable scene with UI metadata."""

    id: str
    label: str
    description: str
    scene: DisplayScene
    front_preview: str | None = None


SCENE_PRESETS = (
    ScenePreset(
        id="focus",
        label="Deep focus",
        description="A pencil works steadily through a focused task list.",
        scene=DisplayScene.from_text(
            "Deep focus",
            "BUSY",
            "DEEP FOCUS",
            "#FF5C35",
            "One task. No inbox.",
            FrontStyle.STATUS,
            DisplayAnimation("busy_checklist_v2_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/busy_checklist_v2_72x16.webp",
    ),
    ScenePreset(
        id="focused",
        label="Focused",
        description="An autofocus scan snaps a blurred wordmark into a crisp lock.",
        scene=DisplayScene.from_text(
            "Focused",
            "FOCUSED",
            "FLOW STATE",
            "#3FE7FF",
            "Hold the thread.",
            FrontStyle.STATUS,
            DisplayAnimation("focused_lock_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/focused_lock_72x16.webp?v=20260824-autofocus",
    ),
    ScenePreset(
        id="concentrating",
        label="Concentrating",
        description="A flashing PET-scan brain fires into a neural text marquee.",
        scene=DisplayScene.from_text(
            "Concentrating",
            "CONCENTRATING",
            "DEEP WORK",
            "#FFC857",
            "Working it through.",
            FrontStyle.STATUS,
            DisplayAnimation("concentrating_neural_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/concentrating_neural_72x16.webp",
    ),
    ScenePreset(
        id="meeting",
        label="In a meeting",
        description="A live microphone and level meter show that a call is active.",
        scene=DisplayScene.from_text(
            "In a meeting",
            "ON A CALL",
            "MEETING MODE",
            "#EF3D77",
            "Capture decisions.",
            FrontStyle.STATUS,
            DisplayAnimation("on_a_call_mic_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/on_a_call_mic_72x16.webp",
    ),
    ScenePreset(
        id="available",
        label="Available",
        description="A mint-green neon FREE sign flickers warmly to life.",
        scene=DisplayScene.from_text(
            "Available",
            "FREE",
            "RESET WINDOW",
            "#47D18C",
            "Clear quick replies.",
            FrontStyle.STATUS,
            DisplayAnimation("available_neon_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/available_neon_72x16.webp",
    ),
    ScenePreset(
        id="wife",
        label="I love my wife",
        description="Use when you're in trouble.",
        scene=DisplayScene.from_text(
            "I love my wife",
            "I ♥ MY WIFE",
            "LUCKY HUSBAND",
            "#FF477E",
            "Tell her. Show her.",
            FrontStyle.STATUS,
            DisplayAnimation("love_my_wife_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/love_my_wife_72x16.webp",
    ),
    ScenePreset(
        id="away",
        label="Stepped away",
        description="A ticking analog clock keeps a bold BRB status moving gently.",
        scene=DisplayScene.from_text(
            "Stepped away",
            "BRB",
            "SHORT BREAK",
            "#FFBF47",
            "Pause. Reset. Return.",
            FrontStyle.STATUS,
            DisplayAnimation("away_brb_clock_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/away_brb_clock_72x16.webp",
    ),
    ScenePreset(
        id="low-social-battery",
        label="Low social battery",
        description="Signal that your people-energy needs time to recharge.",
        scene=DisplayScene.from_text(
            "Low social battery",
            "LOW SOCIAL",
            "SOCIAL BATTERY",
            "#FF4D4D",
            "Quiet mode. Recharge.",
            FrontStyle.LOW_BATTERY,
            DisplayAnimation("low_social_battery_72x16.anim"),
        ),
        front_preview="/static/animations/low_social_battery_72x16.webp",
    ),
    ScenePreset(
        id="coding",
        label="Coding",
        description="Drop into a focused build-and-debug loop.",
        scene=DisplayScene.from_text(
            "Coding",
            "CODING",
            "BUILD MODE",
            "#42FF88",
            "Write. Run. Refine.",
            FrontStyle.TERMINAL,
            DisplayAnimation("coding_72x16.anim"),
        ),
        front_preview="/static/animations/coding_72x16.webp",
    ),
    ScenePreset(
        id="gaming",
        label="Gaming",
        description="A pixel controller powers up into a shifting arcade wordmark.",
        scene=DisplayScene.from_text(
            "Gaming",
            "GAMING",
            "PLAYER ONE",
            "#8B5CF6",
            "Relax. Play. Recharge.",
            FrontStyle.STATUS,
            DisplayAnimation("gaming_arcade_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/gaming_arcade_72x16.webp",
    ),
    ScenePreset(
        id="hacking",
        label="Hacking",
        description="A masked cyberpunk reveal that glitches into a neon wordmark.",
        scene=DisplayScene.from_text(
            "Hacking",
            "HACKING",
            "CYBER OPS",
            "#FF2DB2",
            "Map. Probe. Learn.",
            FrontStyle.CYBERPUNK,
            DisplayAnimation("hacking_fawkes_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/hacking_fawkes_72x16.webp",
    ),
    ScenePreset(
        id="daydreaming",
        label="Daydreaming",
        description="A soft sky-and-cloud signal for letting ideas wander.",
        scene=DisplayScene.from_text(
            "Daydreaming",
            "DAYDREAMING",
            "WANDER MODE",
            "#69C6FF",
            "Let ideas drift.",
            FrontStyle.DAYDREAM,
            DisplayAnimation("daydreaming_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/daydreaming_72x16.webp",
    ),
    ScenePreset(
        id="get-out",
        label="Get out",
        description="For emergencies requiring unusually direct communication.",
        scene=DisplayScene.from_text(
            "Get out",
            "GET OUT",
            "ABSOLUTELY NOT",
            "#FF3030",
            "Please try again later.",
            FrontStyle.STATUS,
            DisplayAnimation("get_out_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/get_out_72x16.webp?v=20260825-native-emoji",
    ),
    ScenePreset(
        id="hungover",
        label="Hungover",
        description="A queasy system-status report for mornings with consequences.",
        scene=DisplayScene.from_text(
            "Hungover",
            "HUNGOVER",
            "RECOVERY MODE",
            "#A6FF5C",
            "Water. Coffee. Survive.",
            FrontStyle.STATUS,
            DisplayAnimation("hungover_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/hungover_72x16.webp",
    ),
    ScenePreset(
        id="exhausted",
        label="Exhausted",
        description="A sagging status report with an energy meter approaching empty.",
        scene=DisplayScene.from_text(
            "Exhausted",
            "EXHAUSTED",
            "POWER SAVE",
            "#9AC4FF",
            "Minimum viable effort.",
            FrontStyle.STATUS,
            DisplayAnimation("exhausted_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/exhausted_72x16.webp",
    ),
    # Holiday scenes are listed in calendar order.
    ScenePreset(
        id="new-year",
        label="Happy New Year",
        description="A big 3-2-1 countdown, fireworks, and a midnight greeting.",
        scene=DisplayScene.from_text(
            "Happy New Year",
            "HAPPY NEW YEAR",
            "MIDNIGHT",
            "#FFC24C",
            "Happy New Year!",
            front_animation=DisplayAnimation("new_year_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/new_year_72x16.webp",
    ),
    ScenePreset(
        id="valentines-day",
        label="Valentine's Day",
        description="A love letter opens into a pulsing heart and a pink BE MINE.",
        scene=DisplayScene.from_text(
            "Valentine's Day",
            "BE MINE",
            "VALENTINE'S DAY",
            "#FF5E91",
            "Make someone feel loved.",
            front_animation=DisplayAnimation("valentines_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/valentines_72x16.webp?v=distinct-holidays",
    ),
    ScenePreset(
        id="st-patricks-day",
        label="St. Patrick's Day",
        description="A rainbow sweeps into a pot of gold and a pair of shamrocks.",
        scene=DisplayScene.from_text(
            "St. Patrick's Day",
            "ST PATRICK'S DAY",
            "FEELING LUCKY",
            "#56F897",
            "A little luck goes a long way.",
            front_animation=DisplayAnimation("st_patricks_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/st_patricks_72x16.webp?v=distinct-holidays",
    ),
    ScenePreset(
        id="easter",
        label="Happy Easter",
        description="A speckled egg cracks and a wee chick hops beside the greeting.",
        scene=DisplayScene.from_text(
            "Happy Easter",
            "HAPPY EASTER",
            "SPRING BREAK",
            "#B292FF",
            "Save some chocolate for later.",
            front_animation=DisplayAnimation("easter_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/easter_72x16.webp?v=distinct-holidays",
    ),
    ScenePreset(
        id="mothers-day",
        label="Happy Mother's Day",
        description="A pastel bouquet blooms into a pink Mother's Day greeting.",
        scene=DisplayScene.from_text(
            "Happy Mother's Day",
            "HAPPY MOTHER'S DAY",
            "FOR MOM",
            "#FF5E91",
            "Give Mom a call.",
            front_animation=DisplayAnimation("mothers_day_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/mothers_day_72x16.webp?v=full-greeting",
    ),
    ScenePreset(
        id="fathers-day",
        label="Happy Father's Day",
        description="A gold trophy and DAD badge give way to a Father's Day greeting.",
        scene=DisplayScene.from_text(
            "Happy Father's Day",
            "HAPPY FATHER'S DAY",
            "FOR DAD",
            "#FFC654",
            "Give Dad a call.",
            front_animation=DisplayAnimation("fathers_day_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/fathers_day_72x16.webp?v=full-greeting",
    ),
    ScenePreset(
        id="july-4th",
        label="Fourth of July",
        description="Fireworks reveal a full-height 4TH OF JULY in red, white, and blue.",
        scene=DisplayScene.from_text(
            "Fourth of July",
            "4TH OF JULY",
            "JULY FOURTH",
            "#5499FF",
            "Enjoy the fireworks.",
            front_animation=DisplayAnimation("july_4th_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/july_4th_72x16.webp?v=tricolor-lettering",
    ),
    ScenePreset(
        id="halloween",
        label="Happy Halloween",
        description="Bats swoop past a flickering jack-o'-lantern beside HALLOWEEN.",
        scene=DisplayScene.from_text(
            "Happy Halloween",
            "HALLOWEEN",
            "SPOOKY SEASON",
            "#FF8B2B",
            "Keep the good candy.",
            front_animation=DisplayAnimation("halloween_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/halloween_72x16.webp?v=distinct-holidays",
    ),
    ScenePreset(
        id="thanksgiving",
        label="Happy Thanksgiving",
        description="A turkey trots past and leaves a warm slice of pie beside GIVE THANKS.",
        scene=DisplayScene.from_text(
            "Happy Thanksgiving",
            "GIVE THANKS",
            "GIVE THANKS",
            "#FFC654",
            "Save room for pie.",
            front_animation=DisplayAnimation("thanksgiving_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/thanksgiving_72x16.webp?v=distinct-holidays",
    ),
    ScenePreset(
        id="christmas",
        label="Merry Christmas",
        description="Santa dashes past, leaving a Christmas greeting in twinkling lights.",
        scene=DisplayScene.from_text(
            "Merry Christmas",
            "MERRY CHRISTMAS",
            "HOLIDAY MODE",
            "#FF3D47",
            "Enjoy the holiday.",
            front_animation=DisplayAnimation("christmas_72x16.anim", stock=False),
        ),
        front_preview="/static/animations/christmas_72x16.webp",
    ),
)


class DashboardController:
    """Thread-safe local state around one device client."""

    def __init__(
        self,
        client: DeviceClient,
        *,
        device_mode: str = "fake",
    ) -> None:
        self._client = client
        self._device_mode = device_mode
        self._dynamic_enabled = False
        self._active_preset: str | None = None
        self._last_status: DeviceSnapshot | None = None
        self._state_lock = Lock()
        self._command_lock = Lock()
        self._status_lock = Lock()
        self._screen_lock = Lock()

    def state(self) -> dict[str, object]:
        with self._state_lock:
            return self._state_unlocked()

    def activate(self, preset_id: str) -> tuple[dict[str, object], DeviceSnapshot]:
        preset = next((item for item in SCENE_PRESETS if item.id == preset_id), None)
        if preset is None:
            raise KeyError(preset_id)
        return self._apply_scene(preset.scene, preset.id)

    def device_status(self) -> DeviceSnapshot:
        with self._status_lock:
            snapshot = self._client.snapshot()
            with self._state_lock:
                self._last_status = snapshot
            return snapshot

    def front_screen_frame(self) -> DisplayFrame:
        with self._screen_lock:
            return self._client.front_screen_frame()

    def preview_snapshot(self) -> DisplayFrame | None:
        """Skip background reads if a command or another screen read is in flight."""
        if self._command_lock.locked() or not self._screen_lock.acquire(blocking=False):
            return None
        try:
            return self._client.front_screen_frame()
        finally:
            self._screen_lock.release()

    def stream_front_screen_frames(self) -> AsyncIterator[DisplayFrame]:
        return self._client.stream_front_screen_frames()

    def activate_ticker(self, config: TickerConfig) -> tuple[dict[str, object], DeviceSnapshot]:
        """Render and deploy one user-configured ticker."""
        return self._apply_scene(build_ticker_scene(config), "custom-ticker")

    def _apply_scene(
        self, scene: DisplayScene, preset_id: str
    ) -> tuple[dict[str, object], DeviceSnapshot]:
        with self._command_lock:
            self._client.show_scene(scene)
            with self._state_lock:
                self._active_preset = preset_id
                # A successful command confirms connectivity. Reuse prior health readings.
                snapshot = self._last_status or DeviceSnapshot(connected=True)
                return self._state_unlocked(), replace(snapshot, connected=True)

    def capture_device_logs(self) -> DeviceLog:
        with self._command_lock:
            return self._client.capture_logs()

    def set_dynamic(self, enabled: bool) -> dict[str, object]:
        with self._state_lock:
            self._dynamic_enabled = enabled
            return self._state_unlocked()

    def close(self) -> None:
        self._client.close()

    def _state_unlocked(self) -> dict[str, object]:
        return {
            "dynamic_enabled": self._dynamic_enabled,
            "active_preset": self._active_preset,
            "device_mode": self._device_mode,
            "presets": [
                {
                    "id": preset.id,
                    "label": preset.label,
                    "description": preset.description,
                    "front": {
                        "text": preset.scene.front.text,
                        "color": preset.scene.front.color,
                    },
                    "back": {
                        "text": preset.scene.back.text,
                        "color": preset.scene.back.color,
                    },
                    "rear_cue": preset.scene.rear_cue,
                    "front_style": preset.scene.front_style.value,
                    "front_animated": preset.scene.front_animation is not None,
                    "front_preview": preset.front_preview,
                }
                for preset in SCENE_PRESETS
            ],
        }
