# Hardware QA Guide: CH9329 Clipboard Typer

## Prerequisites

- CH9329 module connected to TARGET PC (via USB)
- USB-to-TTL module connected to CONTROL PC (via USB)
- Wired: USB-to-TTL TX → CH9329 RX, USB-to-TTL RX → CH9329 TX, GND → GND
- CH9329 at default 9600 baud (CFG0=HIGH, CFG1=HIGH = Mode 0 / Protocol Mode)
- Python 3.12+ with `uv` installed on CONTROL PC

## Quick Test

```bash
# 1. See available COM ports
uv run python -m uart_keyboard --list

# 2. Set clipboard content and type it (replace COM3 with your port)
# Copy some text to clipboard first (Ctrl+C anywhere)
uv run python -m uart_keyboard --port COM3

# 3. With mouse click to focus a text editor on target PC
uv run python -m uart_keyboard --port COM3 --click 500 500 --screen 1920x1080

# 4. Custom delay (slower typing, more reliable)
uv run python -m uart_keyboard --port COM3 --delay 20
```

## Testing Scenarios

### Scenario 1: Basic ASCII Text
1. Type "Hello World! This is a test 123." on control PC
2. Copy to clipboard
3. Focus a text editor on TARGET PC
4. Run: `uv run python -m uart_keyboard --port COM3`
5. **Expected**: Text appears on target PC character by character

### Scenario 2: Multi-line Text
1. Copy multi-line text (e.g., a paragraph with line breaks)
2. Run: `uv run python -m uart_keyboard --port COM3`
3. **Expected**: Each line break registers as Enter key on target PC

### Scenario 3: Special Characters
1. Copy text with symbols: `!@#$%^&*()_+-=[]{}|;':",./<>?~`
2. Run: `uv run python -m uart_keyboard --port COM3`
3. **Expected**: All symbols typed correctly (Shift + key combinations)

### Scenario 4: Mouse Click to Focus
1. Open Notepad on target PC, but don't focus it
2. Run: `uv run python -m uart_keyboard --port COM3 --click 200 200 --screen 1920x1080`
3. **Expected**: Mouse clicks at (200,200) to focus, then types

### Scenario 5: Non-ASCII Characters
1. Copy text containing emoji or CJK: `Hello 😊 World 你好`
2. Run: `uv run python -m uart_keyboard --port COM3`
3. **Expected**: Warning about skipped characters, ASCII part still typed

### Scenario 6: Empty Clipboard
1. Clear clipboard
2. Run: `uv run python -m uart_keyboard --port COM3`
3. **Expected**: "Clipboard is empty." message, no typing

### Scenario 7: Port Error
1. Run with wrong port: `uv run python -m uart_keyboard --port COM99`
2. **Expected**: Clean error message about port not accessible

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Nothing typed | Wrong COM port | Run `--list` to find correct port |
| Garbage characters | Baud rate mismatch | Check CH9329 CFG pins, use `--baud` |
| Mouse click wrong position | Wrong screen resolution | Use correct `--screen WxH` |
| Some characters not typed | Non-ASCII in clipboard | Check warning output |
| Connection timeout | USB-to-TTL not connected | Check wiring and drivers |
| CH9329 not detected on target | Power inadequate | Check USB power to CH9329 |
