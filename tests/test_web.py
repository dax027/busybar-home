import asyncio
from collections.abc import AsyncIterator
from io import BytesIO
from unittest.mock import AsyncMock, Mock

from fastapi.testclient import TestClient
from PIL import Image

from busybar_home.client import DisplayOwnershipError
from busybar_home.clients.fake import FakeDeviceClient
from busybar_home.models import DeviceLog, DisplayFrame, DisplayScene
from busybar_home.web import _relay_front_frames, create_web_app


def test_dashboard_page_and_state_load_without_hardware() -> None:
    fake = FakeDeviceClient()

    with TestClient(create_web_app(client=fake)) as client:
        page = client.get("/")
        javascript = client.get("/static/app.js")
        logs_page = client.get("/logs")
        state = client.get("/api/dashboard")

    assert page.status_code == 200
    assert "Set the signal" in page.text
    assert 'width="360"' in page.text
    assert 'height="80"' in page.text
    assert "20260825-dashboard-order" in page.text
    assert "/static/app.js?v=responsive-scene-selection" in page.text
    assert page.text.index('id="device-stage"') < page.text.index('id="scene-grid"')
    assert page.text.index('id="scene-grid"') < page.text.index('id="ticker-form"')
    assert page.text.index('id="ticker-form"') < page.text.index('id="device-status"')
    assert javascript.status_code == 200
    assert 'addEventListener("mouseenter", () => setPreview' not in javascript.text
    assert 'addEventListener("focus", () => setPreview' not in javascript.text
    assert logs_page.status_code == 200
    assert "Device" in logs_page.text
    assert state.status_code == 200
    assert state.json()["device_mode"] == "fake"


def test_scene_activation_uses_injected_fake() -> None:
    fake = FakeDeviceClient()

    with TestClient(create_web_app(client=fake)) as client:
        response = client.post("/api/presets/available/activate")

    assert response.status_code == 200
    assert response.json()["state"]["active_preset"] == "available"
    assert fake.scenes[0].front.text == "FREE"


def test_christmas_scene_offers_animated_tile_and_native_device_asset() -> None:
    fake = FakeDeviceClient()

    with TestClient(create_web_app(client=fake)) as client:
        activated = client.post("/api/presets/christmas/activate")
        assert activated.status_code == 200
        preset = next(
            item for item in activated.json()["state"]["presets"] if item["id"] == "christmas"
        )
        preview = client.get(preset["front_preview"])

    assert fake.scenes[0].front.text == "MERRY CHRISTMAS"
    animation = fake.scenes[0].front_animation
    assert animation is not None and not animation.stock and animation.loop
    from busybar_home.clients.official import ANIMATION_ASSET_DIR

    assert (ANIMATION_ASSET_DIR / animation.path).read_bytes().startswith(b"bicycle0")
    assert preview.status_code == 200
    with Image.open(BytesIO(preview.content)) as image:
        assert image.size == (72, 16)
        assert image.n_frames > 24
        image.seek(image.n_frames - 1)
        colors = set(image.convert("RGB").get_flattened_data())
        assert {(255, 61, 71), (74, 240, 126), (255, 251, 239), (19, 105, 63)} <= colors


def test_new_year_scene_offers_countdown_fireworks_and_greeting() -> None:
    fake = FakeDeviceClient()

    with TestClient(create_web_app(client=fake)) as client:
        activated = client.post("/api/presets/new-year/activate")
        assert activated.status_code == 200
        preset = next(
            item for item in activated.json()["state"]["presets"] if item["id"] == "new-year"
        )
        preview = client.get(preset["front_preview"])

    scene = fake.scenes[0]
    assert scene.front.text == "HAPPY NEW YEAR"
    assert scene.front_animation is not None and not scene.front_animation.stock
    from busybar_home.clients.official import ANIMATION_ASSET_DIR

    assert (ANIMATION_ASSET_DIR / scene.front_animation.path).read_bytes().startswith(b"bicycle0")
    assert preview.status_code == 200
    with Image.open(BytesIO(preview.content)) as image:
        assert image.size == (72, 16)
        assert image.info["loop"] == 0
        samples = {}
        elapsed = 0
        for index in range(image.n_frames):
            image.seek(index)
            frame = image.convert("RGB")
            end = elapsed + image.info["duration"]
            for moment in (500, 1500, 2500, 3500, 5000, 7000):
                if elapsed <= moment < end:
                    samples[moment] = frame
            elapsed = end

    digits = {samples[moment].crop((31, 1, 41, 15)).tobytes() for moment in (500, 1500, 2500)}
    assert len(digits) == 3
    assert any(
        red > 120 and blue > 75 and green < 120
        for red, green, blue in (samples[3500].get_flattened_data())
    )
    greeting_colors = {(255, 248, 224), (255, 194, 76)}
    wordmarks = [
        [
            pixel in greeting_colors
            for pixel in samples[moment].crop((12, 0, 59, 15)).get_flattened_data()
        ]
        for moment in (5000, 7000)
    ]
    assert sum(wordmarks[0]) > 150
    assert wordmarks[0] == wordmarks[1]


def test_holiday_tiles_follow_calendar_order_and_serve_matching_assets() -> None:
    from busybar_home.clients.official import ANIMATION_ASSET_DIR

    holidays = {
        "new-year": "new_year",
        "valentines-day": "valentines",
        "st-patricks-day": "st_patricks",
        "easter": "easter",
        "mothers-day": "mothers_day",
        "fathers-day": "fathers_day",
        "july-4th": "july_4th",
        "halloween": "halloween",
        "thanksgiving": "thanksgiving",
        "christmas": "christmas",
    }
    fake = FakeDeviceClient()
    updated_greetings = {
        "mothers-day": "HAPPY MOTHER'S DAY",
        "fathers-day": "HAPPY FATHER'S DAY",
        "july-4th": "4TH OF JULY",
    }
    with TestClient(create_web_app(client=fake)) as client:
        presets = client.get("/api/dashboard").json()["presets"]
        assert [preset["id"] for preset in presets[-len(holidays) :]] == list(holidays)

        for preset_id, asset in holidays.items():
            activated = client.post(f"/api/presets/{preset_id}/activate")
            assert activated.status_code == 200
            if preset_id in updated_greetings:
                assert fake.scenes[-1].front.text == updated_greetings[preset_id]
            animation = fake.scenes[-1].front_animation
            assert animation is not None and animation.loop and not animation.stock
            assert animation.path == f"{asset}_72x16.anim"
            assert (ANIMATION_ASSET_DIR / animation.path).read_bytes().startswith(b"bicycle0")
            preset = next(item for item in presets if item["id"] == preset_id)
            preview_url = preset["front_preview"]
            assert preview_url.split("?", 1)[0] == f"/static/animations/{asset}_72x16.webp"
            preview = client.get(preview_url)
            assert preview.status_code == 200
            with Image.open(BytesIO(preview.content)) as image:
                assert image.size == (72, 16) and image.n_frames > 1 and image.info["loop"] == 0
                if preset_id == "july-4th":
                    image.seek(image.n_frames - 1)
                    frame = image.convert("RGB")
                    assert frame.getpixel((6, 1)) == (255, 64, 74)
                    assert frame.getpixel((29, 1)) == (255, 255, 255)
                    assert frame.getpixel((46, 1)) == (84, 153, 255)


def test_ticker_preview_is_generated_without_device_command() -> None:
    fake = FakeDeviceClient()
    request = {
        "message": "Back in ten",
        "font_color": "#FFFFFF",
        "background_color": "#111111",
        "speed": 48,
        "effect": "letter_flash",
    }

    with TestClient(create_web_app(client=fake)) as client:
        response = client.post("/api/ticker/preview", json=request)

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/webp"
    assert response.content.startswith(b"RIFF")
    assert fake.scenes == []


def test_ticker_deploy_uses_injected_fake_with_in_memory_animation() -> None:
    fake = FakeDeviceClient()
    request = {
        "message": "Build complete",
        "font_color": "#42FF88",
        "background_color": "#000000",
        "speed": 72,
        "effect": "clean",
    }

    with TestClient(create_web_app(client=fake)) as client:
        response = client.post("/api/ticker/deploy", json=request)

    assert response.status_code == 200
    assert response.json()["state"]["active_preset"] == "custom-ticker"
    assert len(fake.scenes) == 1
    animation = fake.scenes[0].front_animation
    assert animation is not None
    assert animation.path == "custom_ticker.anim"
    assert animation.stock is False
    assert animation.payload is not None
    assert animation.payload.startswith(b"bicycle0")


def test_ticker_rejects_invalid_color_without_device_command() -> None:
    fake = FakeDeviceClient()

    with TestClient(create_web_app(client=fake)) as client:
        response = client.post(
            "/api/ticker/deploy",
            json={
                "message": "Hello",
                "font_color": "red",
                "background_color": "#000000",
                "speed": 32,
                "effect": "clean",
            },
        )

    assert response.status_code == 422
    assert fake.scenes == []


def test_device_status_uses_injected_fake() -> None:
    fake = FakeDeviceClient(battery_percent=61, power_state="discharging")

    with TestClient(create_web_app(client=fake)) as client:
        status = client.get("/api/device/status")

    assert status.status_code == 200
    assert status.json()["battery_percent"] == 61
    assert status.json()["power_state"] == "discharging"


def test_front_screen_preview_uses_injected_fake_and_returns_png() -> None:
    fake = FakeDeviceClient()

    with TestClient(create_web_app(client=fake)) as client:
        response = client.get("/api/device/screen/front")

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.headers["cache-control"] == "no-store"
    assert response.content.startswith(b"\x89PNG\r\n\x1a\n")
    assert fake.screen_capture_count == 1


def test_front_screen_stream_uses_injected_fake_and_returns_raw_rgb() -> None:
    fake = FakeDeviceClient()

    with (
        TestClient(create_web_app(client=fake)) as client,
        client.websocket_connect("/ws/device/screen/front") as websocket,
    ):
        frame = websocket.receive_bytes()

    assert frame == bytes((17, 17, 17)) * (72 * 16)
    assert fake.screen_capture_count == 1


def test_front_screen_stream_skips_frames_when_browser_send_is_blocked() -> None:
    async def exercise() -> None:
        sending = asyncio.Event()
        frames_queued = asyncio.Event()
        sent = []

        async def source() -> AsyncIterator[DisplayFrame]:
            yield DisplayFrame(72, 16, bytes([1]) * 3456)
            await sending.wait()
            for color in (2, 3, 4):
                yield DisplayFrame(72, 16, bytes([color]) * 3456)
            frames_queued.set()

        async def send(frame: bytes) -> None:
            sent.append(frame[0])
            sending.set()
            await frames_queued.wait()

        socket = AsyncMock()
        socket.receive.side_effect = asyncio.Event().wait
        socket.send_bytes.side_effect = send
        await asyncio.wait_for(_relay_front_frames(socket, source()), timeout=2)
        assert sent == [1, 4]

    asyncio.run(exercise())


def test_front_screen_stream_closes_device_stream_on_browser_disconnect() -> None:
    async def exercise() -> None:
        started = asyncio.Event()
        closed = asyncio.Event()

        async def source() -> AsyncIterator[DisplayFrame]:
            try:
                started.set()
                await asyncio.Event().wait()
                yield DisplayFrame(72, 16, bytes(3456))
            finally:
                closed.set()

        async def disconnect() -> dict[str, str]:
            await started.wait()
            return {"type": "websocket.disconnect"}

        socket = AsyncMock()
        socket.receive.side_effect = disconnect
        await asyncio.wait_for(_relay_front_frames(socket, source()), timeout=2)
        assert closed.is_set()
        socket.send_bytes.assert_not_awaited()

    asyncio.run(exercise())


def test_front_screen_stream_uses_snapshots_during_a_stall(monkeypatch) -> None:
    monkeypatch.setattr("busybar_home.web.FRONT_STREAM_STALL_SECONDS", 0.06)
    monkeypatch.setattr("busybar_home.web.FRONT_FRAME_COALESCE_SECONDS", 0)

    async def exercise() -> None:
        resume = asyncio.Event()
        sent = []

        def frame(color: int) -> DisplayFrame:
            return DisplayFrame(72, 16, bytes([color]) * 3456)

        async def source() -> AsyncIterator[DisplayFrame]:
            yield frame(1)
            await resume.wait()
            yield frame(3)

        async def send(rgb: bytes) -> None:
            sent.append(rgb[0])
            if rgb[0] == 2:
                resume.set()

        snapshot = Mock(return_value=frame(2))
        socket = AsyncMock()
        socket.receive.side_effect = asyncio.Event().wait
        socket.send_bytes.side_effect = send
        await asyncio.wait_for(_relay_front_frames(socket, source(), snapshot=snapshot), timeout=2)
        assert sent == [1, 2, 3]
        snapshot.assert_called_once_with()

    asyncio.run(exercise())


def test_device_log_capture_uses_injected_fake_only_when_requested() -> None:
    fake = FakeDeviceClient(log_content="device log\n")

    with TestClient(create_web_app(client=fake)) as client:
        assert fake.log_capture_count == 0
        response = client.post("/api/device/logs/capture")

    assert response.status_code == 200
    assert response.json() == {
        "path": "/ext/log.txt",
        "content": "device log\n",
        "size_bytes": 11,
        "truncated": False,
    }
    assert fake.log_capture_count == 1


class UnavailableStatusClient(FakeDeviceClient):
    def snapshot(self):
        raise RuntimeError("secret device detail")


def test_device_status_failure_is_sanitized() -> None:
    with TestClient(create_web_app(client=UnavailableStatusClient())) as client:
        status = client.get("/api/device/status")

    assert status.status_code == 502
    assert status.json()["detail"] == "Device status unavailable"
    assert "secret" not in status.text


class UnavailableLogsClient(FakeDeviceClient):
    def capture_logs(self) -> DeviceLog:
        raise RuntimeError("secret device detail")


def test_device_log_failure_is_sanitized() -> None:
    with TestClient(create_web_app(client=UnavailableLogsClient())) as client:
        response = client.post("/api/device/logs/capture")

    assert response.status_code == 502
    assert response.json()["detail"] == "Device log capture failed"
    assert "secret" not in response.text


class UnavailableScreenClient(FakeDeviceClient):
    def front_screen_frame(self):
        raise RuntimeError("secret device detail")


def test_front_screen_failure_is_sanitized() -> None:
    with TestClient(create_web_app(client=UnavailableScreenClient())) as client:
        response = client.get("/api/device/screen/front")

    assert response.status_code == 502
    assert response.json()["detail"] == "Device screen unavailable"
    assert "secret" not in response.text


def test_dynamic_toggle_does_not_send_device_command() -> None:
    fake = FakeDeviceClient()

    with TestClient(create_web_app(client=fake)) as client:
        response = client.put("/api/dynamic", json={"enabled": True})

    assert response.status_code == 200
    assert response.json()["dynamic_enabled"] is True
    assert fake.scenes == []


class OwnedDisplayClient(FakeDeviceClient):
    def show_scene(self, scene: DisplayScene) -> None:
        raise DisplayOwnershipError("owned")


def test_display_owner_conflict_returns_actionable_message() -> None:
    with TestClient(create_web_app(client=OwnedDisplayClient())) as client:
        response = client.post("/api/presets/focus/activate")

    assert response.status_code == 409
    assert "Close it" in response.json()["detail"]
