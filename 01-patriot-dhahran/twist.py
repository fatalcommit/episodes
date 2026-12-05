"""Episode 01 (Chapter 4 & 5) — Why the Partial Fix Made It Worse.

Faithful reconstruction of Robert Skeel's finding in SIAM News (July 1992):
converting time in some call sites with an improved conversion while leaving
others on the 24-bit chopped TENTH prevented the clock errors from cancelling.
"""

TENTH = int(0.1 * 2**23) / 2**23  # 0.1, chopped to 24 bits


def old_time(ticks: int) -> float:
    """Original chopped 24-bit conversion."""
    return ticks * TENTH


def new_time(ticks: int) -> float:
    """Improved conversion added to some, but not all, call sites."""
    return ticks * 0.1


def seconds(ticks: int) -> float:
    """Complete fix: one shared conversion everywhere."""
    return ticks / 10


def main() -> None:
    now = 100 * 60 * 60 * 10  # 100 hours in tenths of a second
    last = now - 10           # 1.0 second earlier

    old_old = old_time(now) - old_time(last)
    new_old = new_time(now) - old_time(last)
    fixed = seconds(now) - seconds(last)

    print("Elapsed time for a true 1.0 second interval after 100 hours:\n")
    print(f"  old_time(now) - old_time(last) = {old_old:.9f} s  [errors cancel]")
    print(f"  new_time(now) - old_time(last) = {new_old:.4f} s       [mixed -> +0.3433 s / 687 m shift]")
    print(f"  seconds(now)  - seconds(last)  = {fixed:.1f} s          [one shared conversion everywhere]")


if __name__ == "__main__":
    main()
