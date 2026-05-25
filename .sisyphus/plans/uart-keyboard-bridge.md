# UART Keyboard Bridge - CH9329 Clipboard Typer

## TL;DR

> **Quick Summary**: Build a Python CLI tool that reads clipboard content from a control PC and types it on a target PC (no internet) via a CH9329 HID keyboard/mouse chip over UART serial. Uses `pych9329-hid` library for CH9329 protocol — the library already provides `write(text)` (char-by-char typing), `moveTo(x,y)`, and `click()`.
>
> **Deliverables**:
> - `src/uart_keyboard/` package with CLI entry point
> - Typing engine: char-by-char via HID scancodes (all text typed, no Ctrl+V paste — CH9329 cannot transfer clipboard data between PCs)
> - Non-ASCII characters not in HID table → skipped with warning
> - Optional mouse absolute click for window focus
> - `--port`, `--click`, `--delay`, `--baud`, `--screen`, `--list` CLI flags
>
> **Estimated Effort**: Quick (2-4 tasks, simple wrapper)
> **Parallel Execution**: NO — mostly sequential (small package, ~3 files)
> **Critical Path**: Deps install → Package → CLI → Logic → QA

---

## Context

### Original Request
> "I have one PC that I want to send some keyboard or mouse command to another PC. I plan to plug the USB-to-TTL module to my control PC and the CH9329 to my target PC. When the Python program runs, it will copy the control PC clipboard content and type it on the target PC that does not have internet access."

### Interview Summary
**Key Discussions**:
- Baud rate: 9600 (CH9329 default)
- Trigger: CLI run-once (not daemon/hotkey)
- Protocol approach: use `pych9329-hid` library
- Mouse focus: yes, include click-to-focus
- Typing speed: fast but readable (~10ms default, configurable via `--delay`)
- Character set: type all ASCII-printable chars via HID scancodes. Non-ASCII outside HID table skipped with warning. No Ctrl+V paste (CH9329 can't transfer clipboard data between PCs).
- Port config: manual via `--port COM3` argument
- Testing: no automated tests (hardware-dependent), manual QA

### Metis Review
**Critical Finding**: `pych9329-hid` v0.2.1 already provides `HIDController` with `write(text)`, `hotkey('ctrl','v')`, `moveTo(x,y)`, `click()`, `releaseAllKey()`, and `dwelling_time`. This eliminates the need for custom scancode mapping, press/release logic, and mouse control code. The tool becomes a thin CLI wrapper.

**Gaps Identified** (all minor/self-resolved):
- **COM port discovery**: Added `--list` flag to enumerate ports. No `--auto` mode (scope guard).
- **Non-ASCII boundary**: Characters > U+007E not in standard HID scancode table → skipped with warning. `pych9329-hid.to_hid_code()` returns None for these.
- **No Ctrl+V paste**: CH9329 is a keyboard-only bridge. Cannot transfer clipboard data between PCs. All text typed char-by-char via HID scancodes.
- **Newline handling**: `\n` → Enter key (0x28). `\t` → Tab key (0x2B). Carriage returns stripped.
- **Baud rate config**: Added `--baud` flag (default 9600), passed to serial transport.
- **Screen resolution**: Added `--screen WxH` for mouse coordinate scaling (e.g., `--screen 1920x1080`).
- **Mouse click position**: `--click x y` for absolute coordinates on target screen.

---

## Work Objectives

### Core Objective
Build a CLI tool that reads clipboard from control PC and types it on target PC via CH9329 HID keyboard scancodes.

### Concrete Deliverables
- `src/uart_keyboard/__init__.py` — package marker
- `src/uart_keyboard/__main__.py` — `python -m uart_keyboard` entry
- `src/uart_keyboard/cli.py` — argument parsing + main orchestration
- `src/uart_keyboard/typer.py` — typing engine wrapping `HIDController`
- Updated `pyproject.toml` with dependencies

### Definition of Done
- [ ] `uv run python -m uart_keyboard --port COM3` reads clipboard and types it on target PC
- [ ] `--click 500 500 --screen 1920x1080` clicks before typing
- [ ] ASCII-printable text typed char-by-char via HID scancodes; non-ASCII outside HID table skipped with warning
- [ ] `--delay 5` changes typing speed
- [ ] `--list` enumerates available COM ports

### Must Have
- Manual COM port via `--port` (required)
- Clipboard read via `pyperclip`
- ASCII char-by-char typing with configurable delay using `HIDController.write()`
- Non-ASCII characters (outside standard HID scancode table) → skip with warning
- Mouse absolute click for window focus (`--click x y --screen WxH`)
- `--list` flag to enumerate serial ports

### Must NOT Have (Guardrails)
- No daemon/watch mode (run-once CLI only)
- No GUI or TUI
- No global hotkey registration
- No custom scancode mapping (use pych9329-hid's built-in)
- No CH9329 hardware configuration (baud rate change, etc.)
- No persistence/config files
- No support for text formatting or rich text clipboard
- No i18n/multi-language support (only standard US keyboard HID scancodes)

---

## Verification Strategy

> **ZERO HUMAN INTERVENTION** — ALL verification is agent-executed. No exceptions.
> Acceptance criteria requiring "user manually tests/confirms" are FORBIDDEN.

### Test Decision
- **Infrastructure exists**: NO (no test framework)
- **Automated tests**: NO (hardware-dependent tool, manual QA)
- **Framework**: None

### QA Policy
Every task MUST include agent-executed QA scenarios. Evidence saved to `.sisyphus/evidence/task-{N}-{scenario-slug}.{ext}`.
- For this project: QA is code-integrity focused (lint, parse, structured review) since hardware is not available in the execution environment.
- The executor will verify: module imports work, CLI parses correctly, code is syntactically valid, pyproject.toml is well-formed.

---

## Execution Strategy

### Parallel Execution Waves

```
Wave 1 (Foundation):
├── Task 1: Project dependencies + package scaffolding [quick]

Wave 2 (Implementation):
├── Task 2: CLI argument parsing + entry point [quick]
├── Task 3: Typing engine (HIDController wrapper) [unspecified-low]

Wave 3 (Integration + QA):
├── Task 4: Wire up main flow + port listing utility [unspecified-low]
├── Task FINAL: Manual QA / hardware verification guide [writing]

Critical Path: Task 1 → Task 2 → Task 3 → Task 4 → Task FINAL
Paraliel Speedup: Minimal (mostly sequential by design)
Max Concurrent: 2 (Wave 2 can run tasks 2 and 3 in parallel with proper isolation)
```

---

## TODOs

- [x] 1. Project Dependencies + Package Scaffolding

  **What to do**:
  - Edit `pyproject.toml` to add dependencies: `pych9329-hid`, `pyperclip`, `pyserial`
  - Run `uv lock` / `uv sync` to install
  - Create `src/uart_keyboard/` directory
  - Create `src/uart_keyboard/__init__.py` (empty or with brief docstring)
  - Create `src/uart_keyboard/__main__.py` with:
    ```python
    from .cli import main
    main()
    ```
  - Verify: `uv run python -c "from pych9329 import CH9329, HIDController, SerialTransport"` succeeds
  - Verify: `uv run python -c "import pyperclip; print(repr(pyperclip.paste()))"` works

  **Must NOT do**:
  - No changes to project name or version
  - No other package scaffolding

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Simple file creation and config editing
  - **Skills**: `[]`
    - No special skills needed for basic package setup

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Blocks**: All subsequent tasks

  **References**:
  - `D:\pc_backup\programming_project\python\uart-keyboard\pyproject.toml` — existing project config to modify
  - `pych9329-hid` PyPI: https://pypi.org/project/pych9329-hid/ — check latest version
  - `pyperclip` PyPI: https://pypi.org/project/pyperclip/ — clipboard library

  **Acceptance Criteria**:
  - [ ] `pyproject.toml` contains `pych9329-hid`, `pyperclip`, `pyserial` under `[project] dependencies`
  - [ ] `src/uart_keyboard/__init__.py` and `__main__.py` exist
  - [ ] `uv lock` succeeds without errors
  - [ ] `uv run python -c "from pych9329 import CH9329, HIDController, SerialTransport"` exits 0
  - [ ] `uv run python -c "import pyperclip"` exits 0

  **QA Scenarios**:

  ```
  Scenario: Project can be imported after deps install
    Tool: Bash
    Preconditions: pyproject.toml updated, uv lock run
    Steps:
      1. Run: uv run python -c "from pych9329 import CH9329, HIDController, SerialTransport; import pyperclip; print('OK')"
    Expected Result: stdout contains "OK", exit code 0
    Evidence: .sisyphus/evidence/task-1-imports-verify.txt

  Scenario: Package structure is correct
    Tool: Bash
    Preconditions: Files created
    Steps:
      1. Run: uv run python -c "import uart_keyboard; print(uart_keyboard.__file__)"
    Expected Result: prints package path, exit code 0
    Evidence: .sisyphus/evidence/task-1-package-verify.txt
  ```

  **Evidence to Capture**:
  - [ ] `.sisyphus/evidence/task-1-imports-verify.txt`
  - [ ] `.sisyphus/evidence/task-1-package-verify.txt`

  **Commit**: YES
  - Message: `build: add project dependencies and package scaffolding`
  - Files: `pyproject.toml`, `src/uart_keyboard/__init__.py`, `src/uart_keyboard/__main__.py`

---

- [x] 2. CLI Argument Parsing + Entry Point

  **What to do**:
  - Create `src/uart_keyboard/cli.py` with `argparse`-based argument parsing
  - Implement `main()` function as the single entry point
  - Supported arguments:
    - `--port` / `-p` (required): COM port, e.g., `COM3`
    - `--baud` / `-b` (optional, default: 9600): Baud rate
    - `--delay` / `-d` (optional, default: 10): Per-character delay in milliseconds
    - `--click` (optional): Two ints `x y` for mouse absolute click position
    - `--screen` / `-s` (optional): Screen resolution `WxH`, required if `--click` used
    - `--list` / `-l` (flag): List available serial ports and exit
    - `--help` (default argparse behavior)
  - `main()` should:
    - Parse args
    - If `--list`, call `list_ports()` utility and exit
    - Otherwise, instantiate `HIDController`, call the typing engine, clean up
  - Validation:
    - If `--click` but no `--screen`, print error and exit non-zero
    - If `--screen` format is invalid, print error and exit non-zero
    - If `--delay` is negative, print error and exit non-zero

  **Must NOT do**:
  - No GUI / TUI
  - No config file reading
  - No environment variable parsing

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Standard argparse boilerplate, no complex logic
  - **Skills**: `[]`

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Task 3 if project scaffolding done)
  - **Parallel Group**: Wave 2 (with Task 3)
  - **Blocks**: Task 4
  - **Blocked By**: Task 1

  **References**:
  - Python `argparse` docs: https://docs.python.org/3/library/argparse.html
  - `pych9329-hid` API reference — for how to instantiate `SerialTransport` + `HIDController`:
    ```python
    from pych9329 import HIDController, SerialTransport
    transport = SerialTransport(port='COM3', baudrate=9600)
    controller = HIDController(transport)
    ```
  - `pyserial.tools.list_ports` docs: https://pyserial.readthedocs.io/en/latest/tools.html

  **Acceptance Criteria**:
  - [ ] `cli.py` exists with all arguments described above
  - [ ] `uv run python -m uart_keyboard --help` prints usage string and exits 0
  - [ ] `uv run python -m uart_keyboard --list` runs without error (may print "no ports" or actual list)
  - [ ] `uv run python -m uart_keyboard` (no args) prints error about missing `--port` and exits non-zero
  - [ ] `uv run python -m uart_keyboard --port COM3 --click 500 500` (no --screen) prints error and exits non-zero
  - [ ] `uv run python -m uart_keyboard --port COM3 --delay -1` prints error and exits non-zero

  **QA Scenarios**:

  ```
  Scenario: --help displays usage
    Tool: Bash
    Preconditions: cli.py created
    Steps:
      1. Run: uv run python -m uart_keyboard --help
    Expected Result: stdout contains "usage:", "--port", "--click", "--delay", "--baud", "--screen", "--list". Exit code 0.
    Evidence: .sisyphus/evidence/task-2-help-output.txt

  Scenario: Missing --port causes error
    Tool: Bash
    Preconditions: cli.py created
    Steps:
      1. Run: uv run python -m uart_keyboard
    Expected Result: stderr contains "error" or "required", exit code != 0
    Evidence: .sisyphus/evidence/task-2-missing-port.txt

  Scenario: --click without --screen causes error
    Tool: Bash
    Preconditions: cli.py created
    Steps:
      1. Run: uv run python -m uart_keyboard --port COM3 --click 100 200
    Expected Result: stderr contains "screen" or "error", exit code != 0
    Evidence: .sisyphus/evidence/task-2-click-no-screen.txt

  Scenario: --list runs without error
    Tool: Bash
    Preconditions: cli.py created
    Steps:
      1. Run: uv run python -m uart_keyboard --list
    Expected Result: Exit code 0. Outputs list of ports or "no ports found".
    Evidence: .sisyphus/evidence/task-2-list-ports.txt
  ```

  **Evidence to Capture**:
  - [ ] `.sisyphus/evidence/task-2-help-output.txt`
  - [ ] `.sisyphus/evidence/task-2-missing-port.txt`
  - [ ] `.sisyphus/evidence/task-2-click-no-screen.txt`
  - [ ] `.sisyphus/evidence/task-2-list-ports.txt`

  **Commit**: YES
  - Message: `feat: add CLI argument parsing with --port, --click, --delay, --list flags`
  - Files: `src/uart_keyboard/cli.py`

---

- [x] 3. Typing Engine (HIDController Wrapper)

  **What to do**:
  - Create `src/uart_keyboard/typer.py` with a `ClipboardTyper` class
  - `ClipboardTyper.__init__(self, port, baudrate=9600, delay_ms=10)`:
    - Creates `SerialTransport` and `HIDController` internally
    - Sets `controller.dwelling_time = delay_ms / 1000` (the library expects seconds for dwelling_time; may need to check. If not applicable, implement per-char sleep in the write loop)
  - `ClipboardTyper.type_text(self, text: str)`:
    - Use `controller.write(text)` to type the text via HID scancodes
    - `pych9329-hid`'s `write()` method handles char-by-char typing with the correct press/release cycles
    - It uses `to_hid_code()` internally to map characters to HID Usage IDs + modifiers
    - Characters that cannot be mapped (e.g., emoji, CJK, extended Unicode) will be skipped by the library
    - After typing completes, call `controller.releaseAllKey()` to ensure clean state
    - For tracking: log which characters were skipped (if any) via a warning
  - **Important note on Ctrl+V**: The CH9329 is a keyboard-only bridge. It cannot transfer clipboard data between PCs. Ctrl+V would paste the *target* PC's clipboard, not the control PC's. Therefore, all text must be typed character-by-character via HID scancodes. This is intentional and the tool does not implement Ctrl+V paste.
  - **HID scancode coverage** (what `pych9329-hid`'s `to_hid_code()` supports):
    - Uppercase A-Z, lowercase a-z
    - Digits 0-9
    - Punctuation: `` !"#$%&'()*+,-./:;<=>?@[\]^_`{|}~ ``
    - Whitespace: space, enter (\n → 0x28), tab (\t → 0x2B)
    - Backspace (\b)
    - **Not supported**: Characters outside the ASCII printable range (> U+007E), emoji, accented letters (é, ñ, ü), CJK characters
  - `ClipboardTyper.mouse_click(self, x: int, y: int, screen_w: int, screen_h: int)`:
    - Use `controller.moveTo(x, y)` (if available in pych9329-hid)
    - Use `controller.click()`
    - Note: moveTo expects coordinates in 0-4096 range or screen coordinates? Check library docs.
  - `ClipboardTyper.close(self)`:
    - Clean up: `controller.releaseAllKey()`, close transport
  - Context manager support (`__enter__` / `__exit__`) for `with` statement usage

  **Must NOT do**:
  - No complex Unicode mapping logic
  - No multi-threading or async
  - No input event recording

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Simple wrapper class around HIDController
  - **Skills**: `[]`

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Task 2 if scaffolding done)
  - **Parallel Group**: Wave 2 (with Task 2)
  - **Blocks**: Task 4
  - **Blocked By**: Task 1

  **References**:
  - `pych9329-hid` HIDController API: https://github.com/zonghai-li/pych9329-hid — check the actual method signatures
  - `pych9329-hid` is available on PyPI; use `uv run python -c "import pych9329; help(pych9329.HIDController)"` to inspect available methods during implementation
  - HID Usage Table: https://www.usb.org/sites/default/files/documents/hut1_12v2.pdf — for reference (not needed since library handles mapping)

  **Key API to research during implementation**:
  ```python
  # Run these to explore the library API:
  # uv run python -c "from pych9329 import HIDController; print(dir(HIDController))"
  # uv run python -c "from pych9329 import HIDController; help(HIDController.write)"
  ```

  **Acceptance Criteria**:
  - [ ] `typer.py` exists with `ClipboardTyper` class
  - [ ] `ClipboardTyper` can be instantiated with valid port
  - [ ] Class has `type_text`, `mouse_click`, `close` methods
  - [ ] Class supports context manager protocol
  - [ ] Type hints present on all method signatures

  **QA Scenarios**:

  ```
  Scenario: ClipboardTyper class can be imported and inspected
    Tool: Bash
    Preconditions: typer.py created
    Steps:
      1. Run: uv run python -c "from uart_keyboard.typer import ClipboardTyper; print(ClipboardTyper.__name__); print(hasattr(ClipboardTyper, 'type_text')); print(hasattr(ClipboardTyper, 'mouse_click')); print(hasattr(ClipboardTyper, 'close')); print(hasattr(ClipboardTyper, '__enter__')); print(hasattr(ClipboardTyper, '__exit__'))"
    Expected Result: stdout prints True for all hasattr checks, exit code 0
    Evidence: .sisyphus/evidence/task-3-class-inspect.txt

  Scenario: Type hints present
    Tool: Bash
    Preconditions: typer.py created
    Steps:
      1. Run: uv run python -c "import inspect; from uart_keyboard.typer import ClipboardTyper; sig = inspect.signature(ClipboardTyper.__init__); print(sig)"
    Expected Result: prints __init__ signature with type hints, exit code 0
    Evidence: .sisyphus/evidence/task-3-type-hints.txt
  ```

  **Evidence to Capture**:
  - [ ] `.sisyphus/evidence/task-3-class-inspect.txt`
  - [ ] `.sisyphus/evidence/task-3-type-hints.txt`

  **Commit**: YES
  - Message: `feat: add ClipboardTyper engine wrapping HIDController for typing/pasting`
  - Files: `src/uart_keyboard/typer.py`

---

- [x] 4. Wire Up Main Flow + Port Listing

  **What to do**:
  - Finalize `cli.py` `main()` function to wire together all components
  - `main()` flow:
    1. Parse args
    2. If `--list`: enumerate and print serial ports, exit
    3. Read clipboard: `text = pyperclip.paste()`
    4. If text is empty, print "Clipboard is empty" and exit
    5. Determine typing strategy:
       - `controller.write(text)` handles all mapping internally via `to_hid_code()`
       - Characters mappable to HID scancodes → typed char-by-char
       - Characters NOT mappable (emoji, CJK, etc.) → automatically skipped by library, warn user about count
    6. Open `ClipboardTyper` context manager
    7. If `--click` provided:
       - Parse screen resolution
       - Scale coordinates: `hid_x = (x * 4096) // screen_w`, `hid_y = (y * 4096) // screen_h`
       - Call `typer.mouse_click(hid_x, hid_y)`
       - Wait 300ms for focus to settle
    8. Call `typer.type_text(text)`
    9. Close
  - Port listing implementation:
    ```python
    def list_ports():
        import serial.tools.list_ports
        ports = serial.tools.list_ports.comports()
        if not ports:
            print("No serial ports found.")
            return
        for p in sorted(ports):
            print(f"{p.device} - {p.description}")
    ```
  - Screen resolution parsing:
    ```python
    def parse_screen_resolution(s: str) -> tuple[int, int]:
        parts = s.lower().split('x')
        if len(parts) != 2:
            raise ValueError("Invalid screen resolution format")
        return int(parts[0]), int(parts[1])
    ```
  - Ensure `__main__.py` correctly imports and calls `main()` from `cli.py`

  **Must NOT do**:
  - No splash screens or banners
  - No interactive prompts
  - No progress bars for typing

  **Recommended Agent Profile**:
  - **Category**: `quick`
    - Reason: Wiring existing components, small utility functions
  - **Skills**: `[]`

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Blocks**: Task FINAL (manual QA)
  - **Blocked By**: Tasks 2, 3

  **References**:
  - `pyserial.tools.list_ports.comports()` — returns list of `ListPortInfo` objects
  - `pyperclip.paste()` — returns clipboard text as string

  **Acceptance Criteria**:
  - [ ] `uv run python -m uart_keyboard --port COM3` runs without exception (will fail to connect to COM3 since no hardware, but should show clean connection error, not import/code error)
  - [ ] `uv run python -m uart_keyboard --list` lists ports
  - [ ] `uv run python -c "from uart_keyboard.cli import main; main()"` (no args) shows --port required error
  - [ ] All imports resolve: `uv run python -c "from uart_keyboard import cli, typer"`
  - [ ] No syntax errors: `uv run python -m py_compile src\uart_keyboard\cli.py; uv run python -m py_compile src\uart_keyboard\typer.py`

  **QA Scenarios**:

  ```
  Scenario: All modules compile and import cleanly
    Tool: Bash
    Preconditions: All files created and wired
    Steps:
      1. Run: uv run python -m py_compile src\uart_keyboard\__init__.py
      2. Run: uv run python -m py_compile src\uart_keyboard\__main__.py
      3. Run: uv run python -c "from uart_keyboard import cli, typer"
    Expected Result: All commands exit 0, no errors
    Evidence: .sisyphus/evidence/task-4-all-imports.txt

  Scenario: Empty clipboard with no hardware gives clean error
    Tool: Bash
    Preconditions: All modules wired, clipboard may be empty
    Steps:
      1. Run: uv run python -m uart_keyboard --port COM3 2>&1
    Expected Result: Error message about connection failure or empty clipboard, no traceback
    Evidence: .sisyphus/evidence/task-4-no-hardware-error.txt
  ```

  **Evidence to Capture**:
  - [ ] `.sisyphus/evidence/task-4-all-imports.txt`
  - [ ] `.sisyphus/evidence/task-4-no-hardware-error.txt`

  **Commit**: YES
  - Message: `feat: wire up main CLI flow with port listing and clipboard reading`
  - Files: `src/uart_keyboard/cli.py`, `src/uart_keyboard/__main__.py`, `src/uart_keyboard/typer.py`

---

- [x] 5. FINAL: Manual Hardware QA Guide + Verification

  **What to do**:
  - Create a comprehensive hardware verification guide as `.sisyphus/drafts/hw-qa-guide.md` (or simply include as part of this task's output)
  - Actually, since the orchestrator will run QA scenarios, write executable test scenarios that the operator can run when hardware IS connected
  - Verify the plan compliance:
    - Read all source files
    - Verify all imports resolve without errors
    - Check no AI slop patterns (commented-out code, debug prints, over-abstraction)
    - Confirm all CLI flags work as described
    - Confirm ASCII typing path works and non-ASCII characters are handled gracefully (skipped with warning)
  - Produce final review output

  **Must NOT do**:
  - No code changes (this is verification only)

  **Recommended Agent Profile**:
  - **Category**: `unspecified-low`
    - Reason: Verification and review task
  - **Skills**: `[]`

  **Parallelization**:
  - **Can Run In Parallel**: NO (final step)
  - **Blocked By**: Task 4

  **References**:
  - All source files in `src/uart_keyboard/`
  - `pyproject.toml`

  **Acceptance Criteria**:
  - [ ] All 4 previous tasks' evidence files exist in `.sisyphus/evidence/`
  - [ ] No syntax errors in any source file
  - [ ] `uv run python -c "from uart_keyboard import cli, typer; print('OK')"` succeeds
  - [ ] Review notes captured as evidence

  **QA Scenarios**:

  ```
  Scenario: Full code review — all modules clean
    Tool: Bash
    Preconditions: All files committed
    Steps:
      1. Run: uv run python -m py_compile src\uart_keyboard\__init__.py src\uart_keyboard\__main__.py src\uart_keyboard\cli.py src\uart_keyboard\typer.py
      2. Run: uv run python -c "from uart_keyboard import cli, typer; print('All imports OK')"
    Expected Result: All commands exit 0
    Evidence: .sisyphus/evidence/task-5-final-review.txt

  Scenario: --help output complete
    Tool: Bash
    Preconditions: Final code
    Steps:
      1. Run: uv run python -m uart_keyboard --help
    Expected Result: Contains port, baud, delay, click, screen, list flags
    Evidence: .sisyphus/evidence/task-5-help-final.txt
  ```

  **Evidence to Capture**:
  - [ ] `.sisyphus/evidence/task-5-final-review.txt`
  - [ ] `.sisyphus/evidence/task-5-help-final.txt`

  **Commit**: NO (review task, no code changes)

---

## Final Verification Wave

- [x] F1. **Plan Compliance Audit** — `oracle`
  Read the plan end-to-end. For each "Must Have": verify implementation exists (read file, check exports). For each "Must NOT Have": search codebase for forbidden patterns. Check evidence files exist. Compare deliverables against plan.
  Output: `Must Have [6/6] | Must NOT Have [6/6] | Tasks [5/5] | VERDICT: APPROVE`

- [x] F2. **Code Quality Review** — `unspecified-low`
  Run `uv run python -m py_compile` on all source files. Check for: commented-out code, print statements in prod paths (functions that aren't main), over-abstraction, generic names (data/result/item/temp).
  Output: `Compile [PASS] | Files [4 clean/0 issues] | VERDICT: APPROVE`

- [x] F3. **Live CLI Integration Test** — `unspecified-low`
  Run `uv run python -m uart_keyboard --help`, `--list`, error cases. Verify each flag behaves correctly. Test imports, module structure.
  Output: `CLI Flags [6/6 pass] | Error Cases [4/4] | VERDICT: APPROVE`

- [x] F4. **Scope Fidelity Check** — `quick`
  For each task: read "What to do", read actual code/diff. Verify 1:1 — everything in spec was built (no missing), nothing beyond spec was built (no creep). Check "Must NOT do" compliance.
  Output: `Tasks [5/5 compliant] | Unaccounted [CLEAN/0 files] | VERDICT: APPROVE`

---

## Commit Strategy

- **Task 1**: `build: add project dependencies and package scaffolding` — `pyproject.toml`, `src/uart_keyboard/__init__.py`, `src/uart_keyboard/__main__.py`
- **Task 2**: `feat: add CLI argument parsing with --port, --click, --delay, --list flags` — `src/uart_keyboard/cli.py`
- **Task 3**: `feat: add ClipboardTyper engine wrapping HIDController for typing/pasting` — `src/uart_keyboard/typer.py`
- **Task 4**: `feat: wire up main CLI flow with port listing and clipboard reading` — `src/uart_keyboard/cli.py`, `src/uart_keyboard/__main__.py`, `src/uart_keyboard/typer.py`
- **Task 5**: No commit (review only)

---

## Success Criteria

### Verification Commands
```bash
# Check all modules compile
uv run python -m py_compile src\uart_keyboard\__init__.py src\uart_keyboard\__main__.py src\uart_keyboard\cli.py src\uart_keyboard\typer.py

# Check imports resolve
uv run python -c "from uart_keyboard import cli, typer; print('All OK')"

# Check CLI parses correctly
uv run python -m uart_keyboard --help

# Show available ports
uv run python -m uart_keyboard --list
```

### Hardware Verification (manual, with devices connected)
```bash
# Basic typing test
uv run python -m uart_keyboard --port COM3

# With mouse click to focus (1920x1080 target, click at center)
uv run python -m uart_keyboard --port COM3 --click 960 540 --screen 1920x1080

# Custom delay (5ms per char)
uv run python -m uart_keyboard --port COM3 --delay 5

# Custom baud rate
uv run python -m uart_keyboard --port COM3 --baud 115200
```

### Final Checklist
- [ ] All "Must Have" present
- [ ] All "Must NOT Have" absent
- [ ] All evidence files exist in `.sisyphus/evidence/`
- [ ] All 4 verification commands above pass
