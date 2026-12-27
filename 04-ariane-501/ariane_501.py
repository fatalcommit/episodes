#!/usr/bin/env python3
"""Ariane 5, flight 501 (June 4, 1996): a small model of the failure. Python 3, no dependencies.

    python3 ariane_501.py                    as flown
    python3 ariane_501.py --rocket 4         the same program on Ariane 4's slower climb
    python3 ariane_501.py --fix protect      a limit on the number, like the four protected ones
    python3 ariane_501.py --fix switch-off   the program stops at liftoff (the Board's first recommendation)

RECONSTRUCTION, not the flight code, which was written in Ada.
From the Inquiry Board's report: the 16-bit limit, the times, the 50 s timer, the build-up of horizontal velocity
five times faster than on Ariane 4, two identical computers failing one after the other, the shutdown on any error,
and the diagnostic data being read as flight data.
Ours: the curve of the number, its scale (set so that it passes the limit at 36.7 s), and the error code b"ER".
"""
import argparse

LIFTOFF = 7.0          # seconds after H0, the command to light the main engine
TIMER_START = -3.0     # the alignment program starts here ...
TIMER = 50.0           # ... and runs for this long, liftoff or not
LAG = 0.05             # the active computer reaches the same point this much later
GROWTH = {4: 37.17 / 5, 5: 37.17}


def horizontal_bias(t, rocket):
    """The number that grew with the rocket's sideways speed."""
    return GROWTH[rocket] * max(0.0, t - LIFTOFF) ** 2


def store(number, protect=False):
    """Put a big floating point number into 16 bits."""
    if protect:
        number = min(number, 32767)
    return int(number).to_bytes(2, "big", signed=True)


def read_as_angle(two_bytes):
    """The flight computer: whatever arrives is a direction. 16 bits cover -180 to 180 degrees."""
    return int.from_bytes(two_bytes, "big", signed=True) * 180 / 32768


def fly(rocket, fix):
    print(f"Ariane {rocket}, fix: {fix or 'none'}")
    print(f"{TIMER_START:7.2f} s  alignment program starts, timer {TIMER:.0f} s")
    end = LIFTOFF if fix == "switch-off" else TIMER_START + TIMER
    print(f"{LIFTOFF:7.2f} s  liftoff, alignment has no job left: {'switched off' if fix == 'switch-off' else 'still running'}")

    off, peak = [], 0.0
    for tick in range(int(round((end - TIMER_START) / LAG)) + 1):
        now = TIMER_START + tick * LAG
        for name, t in (("backup", now), ("active", now - LAG)):
            if name in off:
                continue
            number = horizontal_bias(t, rocket)
            try:
                store(number, protect=fix == "protect")
                peak = max(peak, number)
            except OverflowError as error:
                off.append(name)
                print(f"{now:7.2f} s  {name}: {number:,.0f} does not fit in 16 bits ({error}): OFF")
        if len(off) == 2:
            message = b"ER"
            print(f"{now:7.2f} s  active sends its error code: {message}")
            print(f"{now:7.2f} s  flight computer reads {message} as an angle: {read_as_angle(message):.1f} degrees off course")
            print("           nozzles to the stop, to correct a turn that never happened")
            print(f"           the timer had {end - now:.1f} s left")
            return
    print(f"{end:7.2f} s  alignment program ends, largest number {peak:,.0f}, both computers running")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Ariane 5 flight 501, a small model of the failure")
    p.add_argument("--rocket", type=int, choices=(4, 5), default=5)
    p.add_argument("--fix", choices=("protect", "switch-off"))
    a = p.parse_args()
    fly(a.rocket, a.fix)
