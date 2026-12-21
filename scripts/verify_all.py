"""Verify every episode's bug reproduction outputs match the figures shown on screen."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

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


def verify_02_goto_fail() -> None:
    """Verify Episode 02 (Apple goto fail, CVE-2014-1266)."""
    ep_dir = ROOT / "02-apple-goto-fail"
    cc = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    assert cc, "No C compiler (cc/clang/gcc) found on PATH"

    with tempfile.TemporaryDirectory() as tmp:
        buggy = Path(tmp) / "goto_fail"
        fixed = Path(tmp) / "goto_fixed"
        run_cmd([cc, "goto_fail.c", "-o", str(buggy)], ep_dir)
        run_cmd([cc, "-DFIXED", "goto_fail.c", "-o", str(fixed)], ep_dir)

        bug_out = run_cmd([str(buggy)], ep_dir)
        for expected in [
            "build: Security-55471 (two goto fail)",
            "server    signature 0x38E8BDFB -> err = 0  ACCEPTED  (signature checked: no)",
            "attacker  signature 0x00000000 -> err = 0  ACCEPTED  (signature checked: no)",
        ]:
            assert expected in bug_out, f"Missing {expected!r} in buggy output:\n{bug_out}"
        assert "REJECTED" not in bug_out

        fix_out = run_cmd([str(fixed)], ep_dir)
        for expected in [
            "build: FIXED (one goto fail)",
            "server    signature 0x38E8BDFB -> err = 0  ACCEPTED  (signature checked: yes)",
            "sslRawVerify returned -9809",
            "attacker  signature 0x00000000 -> err = -9809  REJECTED  (signature checked: yes)",
        ]:
            assert expected in fix_out, f"Missing {expected!r} in fixed output:\n{fix_out}"

    print("[PASS] 02-apple-goto-fail (goto_fail.c buggy + -DFIXED)")


def verify_03_zune() -> None:
    """Verify Episode 03 (Zune 30 freeze, December 31, 2008)."""
    ep_dir = ROOT / "03-zune-leap-year"
    cc = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    assert cc, "No C compiler (cc/clang/gcc) found on PATH"

    with tempfile.TemporaryDirectory() as tmp:
        buggy = Path(tmp) / "zune_clock"
        fixed = Path(tmp) / "zune_fixed"
        run_cmd([cc, "zune_clock.c", "-o", str(buggy)], ep_dir)
        run_cmd([cc, "-DFIXED", "zune_clock.c", "-o", str(fixed)], ep_dir)

        bug_out = run_cmd([str(buggy)], ep_dir)
        for expected in [
            "build: original loop",
            "day 10592: Dec 30, 2008   (28 passes)",
            "day 10593: STILL IN THE LOOP after 100000000 passes: year = 2008, days = 366",
            "day 10594: Jan 1, 2009   (29 passes)",
        ]:
            assert expected in bug_out, f"Missing {expected!r} in buggy output:\n{bug_out}"

        every_leap = run_cmd([str(buggy), "366", "367", "12054", "12055"], ep_dir)
        for expected in [
            "day 366: STILL IN THE LOOP after 100000000 passes: year = 1980, days = 366",
            "day 367: Jan 1, 1981   (1 pass)",
            "day 12054: STILL IN THE LOOP after 100000000 passes: year = 2012, days = 366",
            "day 12055: Jan 1, 2013   (33 passes)",
        ]:
            assert expected in every_leap, f"Missing {expected!r} in leap-day output:\n{every_leap}"

        fix_out = run_cmd([str(fixed), "10592", "10593", "10594", "12054"], ep_dir)
        for expected in [
            "build: FIXED (else break)",
            "day 10592: Dec 30, 2008   (28 passes)",
            "day 10593: Dec 31, 2008   (29 passes)",
            "day 10594: Jan 1, 2009   (29 passes)",
            "day 12054: Dec 31, 2012   (33 passes)",
        ]:
            assert expected in fix_out, f"Missing {expected!r} in fixed output:\n{fix_out}"
        assert "STILL IN THE LOOP" not in fix_out

    print("[PASS] 03-zune-leap-year (zune_clock.c original loop + -DFIXED)")


def main() -> None:
    checks = [verify_01_patriot, verify_02_goto_fail, verify_03_zune]
    for check in checks:
        check()
    print(f"\nAll {len(checks)} episode verification suite(s) passed.")


if __name__ == "__main__":
    main()
