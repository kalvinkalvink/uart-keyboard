# uart-keyboard

Types clipboard content from your PC to a target machine through a CH9329 HID bridge over serial UART. Useful for injecting text when the target has no network or direct input access.

## Hardware Setup

Connect a USB-to-TTL adapter to a CH9329 module:

| USB-to-TTL | CH9329 |
|------------|--------|
| TX         | RX     |
| RX         | TX     |
| GND        | GND    |

Leave VCC disconnected if the CH9329 module is powered separately (e.g., via its USB port). The CH9329 must be in protocol mode (mode 0), which is the default.

## Prerequisites

- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/) package manager

## Installation

```bash
uv sync
```

Or if you already have a lockfile:

```bash
uv lock
uv sync
```

## Cancelling

While the tool is waiting or typing, you can stop at any time on the PC running this script:

- Press **Esc**
- Move the mouse to the **top-left corner** of the screen (within 10 pixels of the origin)

These checks run on your host machine, not on the remote target.

## Usage

```bash
# List available COM ports to find your device
uv run python -m uart_keyboard --list

# Type clipboard content over COM3
uv run python -m uart_keyboard --port COM3

# Click to focus a window first, then type
uv run python -m uart_keyboard --port COM3 --click 960 540 --screen 1920x1080

# Slower typing speed
uv run python -m uart_keyboard --port COM3 --delay 5

# Custom baud rate
uv run python -m uart_keyboard --port COM3 --baud 115200
```

## CLI Flags

| Flag | Short | Description | Default |
|------|-------|-------------|---------|
| `--port` | `-p` | Serial port (e.g., COM3) | required |
| `--baud` | `-b` | Baud rate | 9600 |
| `--delay` | `-d` | Per-character delay in ms | 10 |
| `--click X Y` | | Mouse click position (requires --screen) | - |
| `--screen WxH` | `-s` | Target screen resolution | - |
| `--list` | `-l` | List available serial ports | false |

## Examples

**Basic text injection:**
```bash
# Copy text to clipboard, then send it
# (copy your text manually, then run)
uv run python -m uart_keyboard --port COM3
```

**Click and type:**
```bash
# Click the Notepad window at (960, 540) on a 1920x1080 screen, then type
uv run python -m uart_keyboard --port COM3 --click 960 540 --screen 1920x1080
```

**Faster typing (shorter per-character delay):**
```bash
uv run python -m uart_keyboard --port COM3 --delay 2
```

## Troubleshooting

- **No port found:** Run `--list` with the USB-to-TTL adapter connected. Check Windows Device Manager for the COM port number.
- **No output on target:** Verify the wiring. CH9329 TX must connect to USB-to-TTL RX and vice versa. Check that both devices share a common ground.
- **Garbled characters:** Make sure baud rates match on both sides. The default is 9600. The CH9329 must be in protocol mode (mode 0).
- **Emoji or CJK characters not typed:** Characters outside the HID scancode table (emoji, CJK, some symbols) cannot be typed. They are detected and reported with a warning before typing begins.
- **Mouse click does nothing:** The `--click` flag requires `--screen` to scale coordinates correctly. Provide the target's actual screen resolution.
