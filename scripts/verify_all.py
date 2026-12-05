"""Verify every episode's bug reproduction outputs match the figures shown on screen."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def run_cmd(args: list[str], cwd: Path) -> str:
    """Execute a command, assert exit code 0, and return stdout."""
    proc = subprocess.run(
        args,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(
            f"Command {args} failed with exit code {proc.returncode}:\n{proc.stderr}"
        )
    return proc.stdout


def verify_01_patriot() -> None:
    """Verify Episode 01 (Patriot Missile Defense, Dhahran 1991)."""
    ep_dir = ROOT / "01-patriot-dhahran"

    clock_out = run_cmd([sys.executable, "patriot_clock.py"], ep_dir)
    for expected in [
        "0.0000000954 s",
        "0.0034",
        "0.0275",
        "0.0687",
        "0.1648",
        "0.2472",
        "0.3433",
        "687 m",
        "3600000 ticks",
    ]:
        assert expected in clock_out, f"Missing {expected!r} in patriot_clock.py output:\n{clock_out}"

    clock_8h = run_cmd([sys.executable, "patriot_clock.py", "--hours", "8"], ep_dir)
    for expected in ["288000 ticks", "0.0275 s", "55 m shift"]:
        assert expected in clock_8h, f"Missing {expected!r} in --hours 8 output:\n{clock_8h}"

    clock_20h = run_cmd([sys.executable, "patriot_clock.py", "--hours", "20"], ep_dir)
    assert "CAN NO LONGER TRACK SCUD" in clock_20h

    twist_out = run_cmd([sys.executable, "twist.py"], ep_dir)
    for expected in ["0.999999046 s", "1.3433 s", "1.0 s"]:
        assert expected in twist_out, f"Missing {expected!r} in twist.py output:\n{twist_out}"

    print("[PASS] 01-patriot-dhahran (patriot_clock.py, --hours 8/20, twist.py)")


def main() -> None:
    checks = [verify_01_patriot]
    for check in checks:
        check()
    print(f"\nAll {len(checks)} episode verification suite(s) passed.")


if __name__ == "__main__":
    main()
