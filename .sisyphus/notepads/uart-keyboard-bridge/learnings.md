# Learnings

## F2 Code Quality Review (2026-05-25)
- All 4 source files pass py_compile with zero errors
- File lengths: __init__.py (6), __main__.py (3), cli.py (118), typer.py (114) — all well under 300-line limit
- No TODO/FIXME/HACK/XXX comments found
- No debug print statements
- No generic variable names (data/result/item/temp) used as identifiers
- No AI slop patterns detected (no over-verbose comments, no placeholder code)
- Clean architecture: cli.py handles arg parsing and orchestration, typer.py handles HID logic
- LSP shows 3 Pyright import resolution errors for .venv packages, but these are tooling-only issues — runtime imports verified working

## F3 Live CLI Integration Test (2026-05-25)
- All 6 CLI integration tests pass with expected exit codes
- --help shows all 6 flags plus --help
- --list discovers real serial ports (COM3, COM4) on current machine
- Error paths all produce meaningful messages to stderr with exit code 1
- Module imports resolve correctly at runtime
