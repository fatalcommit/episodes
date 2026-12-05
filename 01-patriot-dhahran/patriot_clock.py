"""Episode 01 — Patriot Missile Defense (Dhahran, 25 Feb 1991).

Faithful 24-bit fixed-point reconstruction based on GAO/IMTEC-92-26 (1992)
and Robert Skeel, "Roundoff Error and the Patriot Missile" (SIAM News, 1992).

Run as shown in the episode:
    python3 patriot_clock.py
    python3 patriot_clock.py --hours 8
    python3 patriot_clock.py --hours 20
"""

import argparse

HOURS = 100
TENTH = int(0.1 * 2**23) / 2**23  # 0.1, chopped to 24-bit fixed-point register
SCUD_SPEED_MPS = 2000  # ~1,676 m/s + radar geometry (~687 m at 0.3433 s per GAO)


def compute_drift(hours: float) -> tuple[int, float, int]:
    """Return (ticks, clock_drift_seconds, approximate_gate_shift_meters)."""
    ticks = int(round(hours * 60 * 60 * 10))
    error_per_tick = 0.1 - TENTH
    drift = ticks * error_per_tick
    shift_meters = round(drift * SCUD_SPEED_MPS)
    return ticks, drift, shift_meters


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reproduce the Patriot 24-bit fixed-point clock drift (Dhahran, 1991)."
    )
    parser.add_argument(
        "--hours",
        type=float,
        default=None,
        help="Continuous uptime in hours (default: run full episode table + HOURS=100).",
    )
    args = parser.parse_args()

    error_per_tick = 0.1 - TENTH

    if args.hours is not None:
        ticks, drift, shift_m = compute_drift(args.hours)
        status = "CAN NO LONGER TRACK SCUD (>= 20 h)" if args.hours >= 20 else "MARGINAL / DEGRADED"
        if args.hours < 8:
            status = "WITHIN DESIGNED OPERATING WINDOW"
        print(f"uptime        : {args.hours:g} h ({ticks} ticks)")
        print(f"error / tick  : {error_per_tick:.10f} s")
        print(f"clock drift   : {drift:.4f} s")
        print(f"range gate    : {shift_m} m shift")
        print(f"status        : {status}")
        return

    print(f"0.1 (24-bit chopped) : {TENTH:.20f}")
    print(f"error per 0.1s tick  : {error_per_tick:.10f} s\n")

    print(f"{'Hours':>6}  {'Ticks':>9}  {'Drift (s)':>10}  {'Gate Shift':>11}")
    print("-" * 42)
    for h in [1, 8, 20, 48, 72, 100]:
        ticks, drift, shift_m = compute_drift(h)
        print(f"{h:>5}h  {ticks:>9}  {drift:>10.4f}  {shift_m:>9} m")

    ticks, drift, shift_m = compute_drift(HOURS)
    print(f"\nHOURS = {HOURS} -> {ticks} ticks -> {drift:.4f} s drift -> {shift_m} m range-gate shift")


if __name__ == "__main__":
    main()
