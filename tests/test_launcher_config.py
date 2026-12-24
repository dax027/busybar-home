"""Exercise launcher address selection without starting a server or SDK client."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")


@pytest.mark.skipif(POWERSHELL is None, reason="PowerShell is not installed")
@pytest.mark.parametrize("override", [None, "", "198.51.100.10", "192.0.2.10"])
def test_launcher_address_preserves_explicit_override_and_safety_settings(override):
    environ = os.environ.copy()
    environ.pop("BUSYBAR_DEVICE_ADDRESS", None)
    environ["BUSYBAR_CLIENT"] = "fake"
    environ["BUSYBAR_ALLOW_HARDWARE"] = "false"
    environ["BUSYBAR_ACCESS_TOKEN"] = "offline-test-token"
    if override is not None:
        environ["BUSYBAR_DEVICE_ADDRESS"] = override

    result = subprocess.run(
        [
            POWERSHELL,
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            ". ./scripts/configure-device-address.ps1; "
            "@{address=$env:BUSYBAR_DEVICE_ADDRESS;client=$env:BUSYBAR_CLIENT;"
            "hardware=$env:BUSYBAR_ALLOW_HARDWARE;token=$env:BUSYBAR_ACCESS_TOKEN} "
            "| ConvertTo-Json -Compress",
        ],
        cwd=ROOT,
        env=environ,
        check=True,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert json.loads(result.stdout) == {
        "address": override or "10.0.4.20",
        "client": "fake",
        "hardware": "false",
        "token": "offline-test-token",
    }
