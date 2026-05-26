import argparse
import sys
from typing import Optional, Sequence, Tuple


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """Parse CLI arguments using argparse."""
    parser = argparse.ArgumentParser(
        description="Type clipboard content on a target PC via CH9329 HID bridge"
    )
    parser.add_argument("--port", "-p", help="Serial port (e.g., COM3)")
    parser.add_argument(
        "--baud", "-b", type=int, default=9600, help="Baud rate (default: 9600)"
    )
    parser.add_argument(
        "--delay",
        "-d",
        type=int,
        default=0,
        help="Per-character delay in ms (default: 0 = as fast as possible)",
    )
    parser.add_argument(
        "--click", nargs=2, type=int, metavar=("X", "Y"), help="Mouse click position"
    )
    parser.add_argument(
        "--screen", "-s", help="Screen resolution WxH (required with --click)"
    )
    parser.add_argument(
        "--list", "-l", action="store_true", help="List available serial ports"
    )
    return parser.parse_args(argv)


def list_ports() -> None:
    """List available serial ports."""
    try:
        import serial.tools.list_ports

        ports = serial.tools.list_ports.comports()
        if not ports:
            print("No serial ports found.")
            return
        for p in sorted(ports, key=lambda x: x.device):
            print(f"  {p.device} - {p.description}")
    except ImportError:
        print("pyserial not installed. Run: uv add pyserial")


def main() -> None:
    """CLI entry point: parse args, validate, then type clipboard content."""
    args = parse_args()

    if args.list:
        list_ports()
        return

    if not args.port:
        print(
            "Error: --port is required (use --list to discover ports)", file=sys.stderr
        )
        sys.exit(1)

    if args.click and not args.screen:
        print("Error: --screen is required when using --click", file=sys.stderr)
        sys.exit(1)

    if args.delay < 0:
        print("Error: --delay must be >= 0", file=sys.stderr)
        sys.exit(1)

    screen_w: Optional[int] = None
    screen_h: Optional[int] = None
    if args.screen:
        try:
            parts = args.screen.lower().split("x")
            if len(parts) != 2:
                raise ValueError
            screen_w, screen_h = int(parts[0]), int(parts[1])
        except (ValueError, IndexError):
            print(
                "Error: --screen must be in WxH format (e.g., 1920x1080)",
                file=sys.stderr,
            )
            sys.exit(1)

    # Read clipboard
    import pyperclip

    text = pyperclip.paste()
    if not text:
        print("Clipboard is empty.")
        return

    # Delegate to typing engine (imported here to avoid circular imports)
    from uart_keyboard.stop import STOP_HELP, TypingStopped, wait_interruptible
    from uart_keyboard.typer import ClipboardTyper

    def _stop_message(reason: str, chars_typed: int) -> str:
        if reason == "escape":
            trigger = "Esc pressed"
        else:
            trigger = "mouse moved to top-left corner"
        if chars_typed:
            return f"Stopped ({trigger}) after {chars_typed} character(s)."
        return f"Stopped ({trigger}) before typing started."

    try:
        with ClipboardTyper(
            port=args.port, baudrate=args.baud, delay_ms=args.delay
        ) as typer:
            if args.click and screen_w is not None and screen_h is not None:
                x, y = args.click
                print(f"Clicking at ({x}, {y}) on {screen_w}x{screen_h} screen...")
                typer.mouse_click(x, y, screen_w, screen_h)

            print("Starting in 2 seconds — focus the target window now...")
            print(STOP_HELP)
            wait_interruptible(2)

            print(f"Typing {len(text)} characters...")
            typer.type_text(text)
    except TypingStopped as e:
        print(_stop_message(e.reason, e.chars_typed))
        return
    except Exception as e:
        error_msg = str(e)
        if "could not open port" in error_msg:
            error_msg = (
                f"Could not open port '{args.port}'. "
                "Check that the device is connected and the port is correct."
            )
        print(f"Error: {error_msg}", file=sys.stderr)
        sys.exit(1)

    print("Done.")
