# Draft: UART Keyboard Bridge (CH9329 Clipboard Typer)

## Requirements (confirmed)
- **Hardware**: USB-to-TTL module (control PC) ↔ CH9329 module (target PC)
- **Flow**: Control PC clipboard → Python → serial (USB-to-TTL) → CH9329 → HID keyboard input → Target PC
- **Package manager**: uv
- **Python**: 3.12
- **Target PC**: No internet access, receives keyboard input via CH9329 USB HID

## Technical Research

### CH9329 Protocol
- Default serial communication mode 0 (protocol transmission mode) — supports full keyboard + mouse
- Frame format: `[0x57, 0xAB] [addr: 0x00] [cmd] [data_len] [data...] [checksum: sum_low_byte]`
- Keyboard command: `0x02`
- Keyboard data (8 bytes): [modifier][reserved(0x00)][keycode1..keycode6]
- Modifier bitmask: L_Ctrl=0x01, L_Shift=0x02, L_Alt=0x04, L_Win=0x08, R_Ctrl=0x10, R_Shift=0x20, R_Alt=0x40, R_Win=0x80
- Key release: all zeros (0x00 x8)
- HID Usage Table for scancode mapping needed (e.g., 'a'=0x04, 'b'=0x05, ...)

### Existing Libraries
- `pych9329-hid` (PyPI) — high-level CH9329 Python wrapper
- `pyperclip` — cross-platform clipboard access (Windows: no extra deps needed)
- `pyserial` — serial port communication

## Decisions Made (from interview)

| Question | Decision |
|----------|----------|
| Baud rate | 9600 (default) |
| Trigger mode | Run once CLI |
| Protocol approach | Use `pych9329-hid` library |
| Mouse focus | Yes — include click-to-focus before typing |
| Typing speed | Fast but readable (~10ms delay, configurable) |
| Character set | Full Unicode via paste fallback: type ASCII char-by-char, use Ctrl+V for non-ASCII text |
| Port config | Manual COM port via CLI argument (`--port`) |

## Technical Architecture (Planned)

### Dependencies (via uv)
- `pych9329-hid` — CH9329 protocol implementation (keyboard + mouse absolute)
- `pyperclip` — clipboard read (no extra deps on Windows)
- `pyserial` — serial transport for pych9329-hid
- `typer` or `argparse` — CLI interface

### Program Flow
1. Parse CLI args: `--port COM3 [--click x y] [--delay 10]`
2. Read clipboard content via `pyperclip.paste()`
3. Open serial port to CH9329
4. If `--click` specified: move mouse to (x, y) and click to focus target window
5. Determine strategy:
   - **All ASCII**: type character-by-character using HID scancodes
   - **Contains non-ASCII**: send Ctrl+V to paste directly
6. Release all keys
7. Close serial port

### CH9329 Keyboard Frame
- Header: `0x57 0xAB`
- Address: `0x00`
- Command: `0x02` (keyboard general data)
- Data length: `0x08`
- Key data (8 bytes): `[modifier, 0x00, key1, key2, key3, key4, key5, key6]`
- Checksum: sum of all preceding bytes, low byte only

### CH9329 Mouse Absolute Frame
- Header: `0x57 0xAB`
- Address: `0x00`
- Command: `0x04` (mouse absolute data)
- Data length: `0x07`
- Mouse data (7 bytes): `[buttons, 0x00, x_low, x_high, y_low, y_high, wheel]`
- X/Y range: 0-4096 (scaled from screen resolution)
- Checksum: sum low byte

### HID Scancode Mapping
Need to map characters (or their ASCII values) to HID Usage IDs:
- `a`-`z` → `0x04`-`0x1D` (without Shift), `A`-`Z` → same + modifier Shift
- `0`-`9` → `0x27`-`0x30` (top row, not keypad)
- Special chars like `!@#$%^&*()` → Shift + corresponding key scancode
- Enter → `0x28`, Tab → `0x2B`, Space → `0x2C`, Backspace → `0x2A`

## Open Questions
- [x] Protocol approach: use pych9329-hid library
- [x] Trigger mode: CLI (run once)
- [x] Mouse focus: yes
- [x] Baud rate: 9600
- [x] Typing speed: fast but readable
- [x] Character set: hybrid (ASCII type + non-ASCII paste fallback)
- [x] Port config: manual (`--port`)
- [ ] Test strategy: need to ask user
