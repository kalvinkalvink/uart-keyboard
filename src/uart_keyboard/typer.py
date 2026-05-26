"""Typing engine wrapping pych9329-hid HIDController for clipboard text injection."""

import sys
import time
from typing import Optional

from pych9329_hid import HIDController, SerialTransport

# Check for unmappable characters before typing
from pych9329_hid.keymap import to_hid_code

from uart_keyboard.stop import TypingStopped, stop_reason


class ClipboardTyper:
    """Types clipboard content on a target PC via CH9329 HID bridge.

    Wraps pych9329-hid's HIDController with clipboard-specific logic:
    - Reads text and types it via HID scancodes
    - Supports mouse click for window focus
    - Warns about non-ASCII characters that can't be typed
    """

    def __init__(self, port: str, baudrate: int = 9600, delay_ms: int = 0):
        """Initialize serial transport and HID controller.

        Args:
            port: Serial port name (e.g., "COM3")
            baudrate: Baud rate (default: 9600)
            delay_ms: Per-character delay in milliseconds (default: 0 = as fast as possible)
        """
        self.transport = SerialTransport(port=port, baudrate=baudrate)
        self.controller = HIDController(self.transport)
        # dwelling_time is in seconds, convert from ms
        self.controller.dwelling_time = delay_ms / 1000.0
        # keypress_hold_time: pause between keyDown and keyUp inside press().
        # Default is 0.05 (50ms), but CH9329 only needs ~10ms. Lower = faster typing.
        self.controller.keypress_hold_time = 0.01  # 10ms
        self._skipped_chars: list[str] = []

    def type_text(self, text: str) -> int:
        """Type text character by character via HID scancodes.

        Checks host stop triggers (Esc, top-left mouse corner) between
        characters. Characters outside the HID scancode table (e.g., emoji,
        CJK) are skipped.

        Args:
            text: The text to type

        Returns:
            Number of characters successfully typed

        Raises:
            TypingStopped: If the user cancelled via Esc or the panic corner
        """
        self._skipped_chars.clear()

        skipped: list[str] = []
        for ch in text:
            _mod, code = to_hid_code(ch)
            if code is None:
                skipped.append(repr(ch))

        if skipped:
            print(
                f"Warning: {len(skipped)} character(s) cannot be typed via HID scancodes and will be skipped:",
                file=sys.stderr,
            )
            print(f"  Skipped: {', '.join(skipped[:10])}", file=sys.stderr)
            if len(skipped) > 10:
                print(f"  ... and {len(skipped) - 10} more", file=sys.stderr)

        typed = 0
        for ch in text:
            reason = stop_reason()
            if reason:
                raise TypingStopped(reason, typed)

            _mod, code = to_hid_code(ch)
            if code is None:
                continue

            self.controller.press(ch)
            typed += 1

        return typed

    def mouse_click(self, x: int, y: int, screen_w: int, screen_h: int) -> None:
        """Move mouse to absolute position and click.

        Recreates the HIDController with the correct screen dimensions
        so that coordinate scaling is accurate.

        Args:
            x: Target X coordinate (screen pixels)
            y: Target Y coordinate (screen pixels)
            screen_w: Screen width in pixels
            screen_h: Screen height in pixels
        """
        # Preserve current dwelling time before recreating the controller
        old_dwelling = self.controller.dwelling_time

        # Recreate controller with correct screen dimensions for coordinate mapping
        self.controller = HIDController(
            self.transport,
            screen_width=screen_w,
            screen_height=screen_h,
        )
        self.controller.dwelling_time = old_dwelling

        self.controller.moveTo(x, y)
        time.sleep(0.3)  # wait for cursor to arrive
        self.controller.click()
        time.sleep(0.2)  # wait for click to register

    def close(self) -> None:
        """Release all keys and close the serial transport."""
        try:
            self.controller.releaseAllKey()
        except Exception:
            pass  # best-effort cleanup
        try:
            self.transport.close()
        except Exception:
            pass

    def __enter__(self) -> "ClipboardTyper":
        return self

    def __exit__(
        self,
        exc_type: Optional[type],
        exc_val: Optional[Exception],
        exc_tb: Optional[object],
    ) -> None:
        self.close()
