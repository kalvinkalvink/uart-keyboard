"""Host-side stop triggers (Escape key, top-left mouse corner)."""

import ctypes
import sys
import time
VK_ESCAPE = 0x1B
CORNER_THRESHOLD_PX = 10

STOP_HELP = (
    "Press Esc or move the mouse to the top-left corner to cancel."
)


class TypingStopped(Exception):
    """Typing was cancelled by a host-side stop trigger."""

    def __init__(self, reason: str, chars_typed: int) -> None:
        self.reason = reason
        self.chars_typed = chars_typed
        super().__init__(reason)


class _POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


def stop_reason() -> str | None:
    """Return ``'escape'``, ``'corner'``, or ``None`` if typing should continue."""
    if sys.platform != "win32":
        return None

    user32 = ctypes.windll.user32
    if user32.GetAsyncKeyState(VK_ESCAPE) & 0x8000:
        return "escape"

    pt = _POINT()
    if user32.GetCursorPos(ctypes.byref(pt)):
        if pt.x <= CORNER_THRESHOLD_PX and pt.y <= CORNER_THRESHOLD_PX:
            return "corner"
    return None


def wait_interruptible(seconds: float) -> None:
    """Sleep up to *seconds*, raising :class:`TypingStopped` if a stop trigger fires."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        reason = stop_reason()
        if reason:
            raise TypingStopped(reason, 0)
        time.sleep(0.05)
