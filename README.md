# BUSY Bar Home

A local, visual control center for your [BUSY Bar](https://busy.app/). Choose polished front and
rear display scenes in seconds, check battery and firmware health, and capture device diagnostics
from one browser dashboard.

BUSY Bar Home is built with Python 3.12 and the official
[`busylib`](https://pypi.org/project/busylib/) SDK. Device access stays behind a mockable client and
an explicit hardware safety gate, so development and tests run safely without physical hardware.

## Requirements

- Python 3.12 or newer
- [`uv`](https://docs.astral.sh/uv/)

## Setup

```shell
uv sync
```

Optionally copy `.env.example` to `.env` for reference. This application reads environment
variables directly; it does not automatically load `.env` files.

## Run safely with the fake client

The default command performs no network I/O. It records the requested display message in
memory and prints a fake device snapshot:

```shell
uv run busybar-home "BUSY"
```

### Local visual dashboard

Start the dashboard on the local machine:

```shell
uv run busybar-home-web
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765). In official mode, the BUSY Bar image at
the top uses the device's current 72×16 front frame, so it matches the physical public-facing
display rather than merely assuming the selected scene is active. The private rear display is not
shown in the dashboard preview. Scene cards retain their designed previews. The default fake client
records selections in memory and performs no network I/O.

The main page also shows device name, battery level, power state, firmware, API version, and
uptime. Status is read once when the page loads and only again when **Refresh status** is selected.
The display preview subscribes to the firmware's live front-frame stream while the dashboard tab
is visible. During a pause in the stream, it uses read-only screen snapshots until frames resume.
It pauses when the tab is hidden and falls back to the selected scene preview if the device is
unavailable. It never writes to the display.

The **Custom ticker** editor generates an exact 72×16 animated preview before anything is sent to
the BUSY Bar. Enter up to 48 printable characters, choose letter and background colors, adjust the
scroll speed, and select Clean glide, Soft pulse, Letter flash, Color wave, or Positive / negative.
Only the **Deploy to BUSY Bar** button sends a display command. The device plays the resulting
native animation locally; the dashboard's repeated traffic is limited to the read-only live-screen
preview. Updated tickers reuse one managed asset after releasing the previous animation, avoiding
unbounded device-storage growth.

Open [http://127.0.0.1:8765/logs](http://127.0.0.1:8765/logs) for device diagnostics. Nothing is
captured automatically. Selecting **Capture device log** snapshots the BUSY Bar's in-memory log
buffer to its fixed default `/ext/log.txt`, downloads it through the official storage API, and
shows it locally. Repeated captures overwrite that same dump path; the app does not delete other
device files. Display is capped at the newest 512 KiB. Device-log capture requires BUSY Bar API
25.0.0 or newer. Raw diagnostics may contain internal device or network details; keep captures
local and do not commit or share them casually.

### Included scenes

| Scene | Public front display | Private rear cue |
| --- | --- | --- |
| Deep focus | Animated work checklist with large `BUSY` | `DEEP FOCUS` — One task. No inbox. |
| Focused | Autofocus brackets snapping a blurred wordmark into crisp `FOCUSED` | `FLOW STATE` — Hold the thread. |
| Concentrating | A flashing PET-scan brain firing into a scrolling `CONCENTRATING` | `DEEP WORK` — Working it through. |
| In a meeting | Animated live microphone with `ON A CALL` | `MEETING MODE` — Capture decisions. |
| Available | Mint-green neon `FREE` sign | `RESET WINDOW` — Clear quick replies. |
| I love my wife | Heartbeat-driven positive/negative `I ♥ MY WIFE` | `LUCKY HUSBAND` — Tell her. Show her. |
| Stepped away | Ticking analog clock with large `BRB` | `SHORT BREAK` — Pause. Reset. Return. |
| Low social battery | Native animated low-battery display | `SOCIAL BATTERY` — Quiet mode. Recharge. |
| Coding | Native animated coding display | `BUILD MODE` — Write. Run. Refine. |
| Gaming | Pixel controller powering into a shifting `GAMING` wordmark | `PLAYER ONE` — Relax. Play. Recharge. |
| Hacking | Animated pixel mask reveal that glitches into `HACKING` | `CYBER OPS` — Map. Probe. Learn. |
| Daydreaming | Animated sky with drifting clouds behind `DAYDREAMING` | `WANDER MODE` — Let ideas drift. |
| Happy New Year | A 3–2–1 countdown, colorful fireworks, and a gold-and-white greeting | `MIDNIGHT` — Happy New Year! |
| Valentine's Day | A love letter opens into a beating heart and `BE MINE` | `VALENTINE'S DAY` — Make someone feel loved. |
| St. Patrick's Day | A rainbow leads to a pot of gold and twin shamrocks | `FEELING LUCKY` — A little luck goes a long way. |
| Happy Easter | A chick hatches and hops beside `HAPPY EASTER` | `SPRING BREAK` — Save some chocolate for later. |
| Happy Mother's Day | A pastel bouquet blooms into `HAPPY MOTHER'S DAY` | `FOR MOM` — Give Mom a call. |
| Happy Father's Day | A gold trophy and `DAD` badge lead into `HAPPY FATHER'S DAY` | `FOR DAD` — Give Dad a call. |
| Fourth of July | Fireworks reveal a full-height `4TH OF JULY` in red, white, and blue | `JULY FOURTH` — Enjoy the fireworks. |
| Happy Halloween | Bats cross a flickering pumpkin and orange `HALLOWEEN` lettering | `SPOOKY SEASON` — Keep the good candy. |
| Happy Thanksgiving | A trotting turkey gives way to warm pie and `GIVE THANKS` | `GIVE THANKS` — Save room for pie. |
| Merry Christmas | Santa's sleigh followed by a twinkling red-and-green greeting between two trees | `HOLIDAY MODE` — Enjoy the holiday. |

The browser previews use the same frames shown on the BUSY Bar. Coding and Low social battery use
the corresponding stock BUSY Bar animations; Deep focus, Focused, Concentrating, In a meeting,
Available, I love my wife, Stepped away, Gaming, Hacking, and Daydreaming use custom device-native
animations generated by this project. Playback happens on the device, so the app does not simulate
animation with a continuous network-command loop.

The Coding and Low social battery browser previews are generated from the corresponding official
[BUSY Bar firmware animation assets](https://github.com/busy-app/busybar-firmware/tree/dev/assets/shared/animations),
which are licensed by BUSY under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

### Everyday real-device launcher

After explicitly authorizing physical-device control and completing `uv sync`, run:

```powershell
.\start-busybar-home.ps1
```

This launcher selects the official client, explicitly enables the hardware safety gate, and
defaults to the USB address `10.0.4.20`, selected by
`scripts/configure-device-address.ps1`. Both foreground and sign-in launchers use that helper.
An existing `BUSYBAR_DEVICE_ADDRESS` environment variable overrides it. Keep
[http://127.0.0.1:8765](http://127.0.0.1:8765) bookmarked for quick access. It does not install a
Windows startup task or expose the dashboard to other computers.

For an explicit address override (for example, Wi-Fi on a reachable network):

```powershell
$env:BUSYBAR_DEVICE_ADDRESS = "192.0.2.10" # Replace with your BUSY Bar's Wi-Fi IP.
.\start-busybar-home.ps1
```

The device address is separate from the dashboard's `127.0.0.1` bind address. The Python
commands still default to the fake client and the USB address. Restart an already-running dashboard
after changing its environment or the launcher address. The sign-in launcher intentionally
leaves an existing listener alone.

### Wi-Fi connectivity and charging

The PC must be able to reach the bar's Wi-Fi network. A bar connected to Wi-Fi is not necessarily
reachable from a PC on a different router, subnet, or guest network. If HTTP requests time out,
check the PC address and routing before changing credentials or reinstalling USB drivers.
Do not change router isolation, firewall rules, or Wi-Fi settings without reviewing the actual
network topology.

Wi-Fi API access may require the device access key. Supply it privately using the existing
`BUSYBAR_ACCESS_TOKEN` environment variable before launching; never put a real key in these
scripts, documentation, command transcripts, or source control. A `403` response is different
from a connection timeout. The launchers preserve an existing token.

USB charging and USB networking are separate observations. A Windows Code 10/43 network-device
error does not establish that charging has stopped. Verify charging on the device or through
its working official app connection. Bluetooth access alone does not prove USB power is present.

Official references:
[BUSY connectivity](https://busy.app/),
[SDK Wi-Fi authentication](https://github.com/busy-app/busylib-py#step-1--connect-over-usb).

If a scene reports that another BUSY app owns the display, close or release the BUSY app on the
other computer, phone, or tablet and try again. Those clients can hold a higher-priority display
session even though this dashboard and the device remain reachable.

### Start automatically with Windows

Install the per-user Windows startup shortcut once:

```powershell
.\install-startup.ps1
```

At future sign-ins, Windows starts the dashboard server in the background without opening a
browser. Open the bookmarked [http://127.0.0.1:8765](http://127.0.0.1:8765) when you are ready to
use it. The launcher checks the dashboard port first, so it does not start a duplicate server.
Keep the official BUSY app closed on other devices if it competes for display ownership.

To remove the startup shortcut:

```powershell
.\install-startup.ps1 -Remove
```

The foreground `start-busybar-home.ps1` launcher remains available for troubleshooting.

## Development commands

```shell
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run ruff format .
```

Run all non-mutating checks together:

```shell
uv run ruff check . && uv run ruff format --check . && uv run pytest
```

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `BUSYBAR_CLIENT` | `fake` | `fake` or `official` |
| `BUSYBAR_DEVICE_ADDRESS` | `10.0.4.20` | Device IP/address for the official client |
| `BUSYBAR_ACCESS_TOKEN` | empty | Optional device access key; never commit it |
| `BUSYBAR_ALLOW_HARDWARE` | `false` | Safety gate required for the official client |
| `BUSYBAR_DISPLAY_PRIORITY` | `100` | Display ownership priority from 1–100 |
| `BUSYBAR_WEB_HOST` | `127.0.0.1` | Local dashboard bind address |
| `BUSYBAR_WEB_PORT` | `8765` | Local dashboard port |

The fake client remains the default. Selecting `BUSYBAR_CLIENT=official` without also explicitly
setting `BUSYBAR_ALLOW_HARDWARE=true` fails before the SDK client is created. The everyday launcher
sets both values intentionally for real-device use.

Before changing physical-device behavior, verify the installed `busylib` API and device firmware
compatibility. Do not put real access tokens in `.env.example`, tests, logs, or source control.

## Structure

```text
src/busybar_home/
  client.py            # mockable DeviceClient protocol
  clients/fake.py      # in-memory test/development client
  clients/official.py  # isolated busylib adapter
  config.py            # environment-backed settings
  factory.py           # client selection and hardware safety gate
  models.py            # SDK-independent data models
  animation.py         # in-memory BUSY Bar and WebP animation encoders
  ticker.py            # bounded custom ticker renderer and effect presets
  service.py           # application use cases
  cli.py               # console entry point
  dashboard.py         # display presets and dashboard state
  web.py               # local HTTP API and dashboard server
  static/              # visual dashboard assets
tests/                  # hardware-free unit tests
```

## SDK notes

The adapter targets `busylib` 1.x. Scene rendering uses `display_draw(...)` with native text,
rectangle, and stock animation elements. Device health uses `name()`, `status_power()`,
`status_firmware()`, and `status_system()`. The live display preview uses
`AsyncBusyBar.stream_status_ws()` for firmware-pushed front frames; `screen("front")` provides a
snapshot fallback matching `/api/screen?display=0`. Manual diagnostics use `log_dump()`
followed by `storage_read()`. The adapter
clears the existing Canvas layer before applying a scene and uses configurable display priority so
the dashboard can take ownership cleanly. BUSY Bar firmware and SDK contracts can change. Keep
SDK-specific types and method calls inside `clients/official.py`; application code should depend
only on `DeviceClient`.
