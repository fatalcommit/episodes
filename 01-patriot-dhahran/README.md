# Episode 01 — Patriot Missile Defense Failure (Dhahran, 1991)

▶ **Watch the episode:** https://www.youtube.com/watch?v=tW4s3J-WGwc

On **February 25, 1991**, during the Gulf War, Alpha Battery's Patriot missile defense system at Dhahran Air Base, Saudi Arabia, had been running continuously for **over 100 hours** without a reboot. At around 20:40 local time, an incoming Iraqi Scud missile struck a warehouse used as a barracks in Al Khobar, killing **28 soldiers** and wounding **99**.

The radar saw the Scud—but the weapons control computer shifted its predicted search window (**range gate**) by **687 meters** due to an accumulated **0.3433-second** clock drift, concluded the initial detection was false noise, and never launched an interceptor.

## Run the Reproductions

Zero external dependencies (Python 3 standard library only):

```bash
# 1. Reproduce the 24-bit fixed-point chopping error and 1–100 h drift table
python3 patriot_clock.py

# 2. Try different uptimes (as mentioned at the end of the episode)
python3 patriot_clock.py --hours 8
python3 patriot_clock.py --hours 20

# 3. Reproduce the half-fix twist (why fixing only some call sites broke error cancellation)
python3 twist.py
```

### Expected Output (`patriot_clock.py`)

```text
0.1 (24-bit chopped) : 0.09999990463256835938
error per 0.1s tick  : 0.0000000954 s

 Hours      Ticks   Drift (s)   Gate Shift
------------------------------------------
     1h      36000      0.0034          7 m
     8h     288000      0.0275         55 m
    20h     720000      0.0687        137 m
    48h    1728000      0.1648        330 m
    72h    2592000      0.2472        494 m
   100h    3600000      0.3433        687 m

HOURS = 100 -> 3600000 ticks -> 0.3433 s drift -> 687 m range-gate shift
```

> **Note on GAO Appendix II (8-hour row):** GAO Appendix II (p. 15) gives `.0275` s and `55` m for 8 hours, matching the code (`288,000 × 0.0000000954 ≈ 0.0275`). Skeel (SIAM News, p. 11) gives the same 0.0275.

## Why the Half-Fix Made It Worse

If every call site had used the same chopped `TENTH` value, subtracting two timestamps (`old_time(now) - old_time(last)`) would have cancelled almost all of the drift (`0.999999046 s`). Instead, an earlier update introduced a more accurate conversion in some places while leaving others on the 24-bit constant (`new_time(now) - old_time(last) = 1.3433 s`), injecting the entire `0.3433 s` accumulated error into the range-gate calculation.

## Primary Sources

- **U.S. General Accounting Office (GAO):** *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia*, `GAO/IMTEC-92-26` (February 4, 1992) — pp. 1 and 9 (Dhahran, 28 killed, over 100 hours of uptime), p. 5 (24-bit registers, tenths-of-a-second clock), p. 7 (Feb 11 Israeli data), p. 9 (Feb 16 update, Feb 21 message, Feb 26 arrival), Appendix II p. 15 (drift and range-gate table: 0.3433 s, 687 m). Page numbers are the report's printed numbers (the PDF is a scan).
  - Product page: https://www.gao.gov/products/imtec-92-26
  - Official PDF: https://www.gao.gov/assets/imtec-92-26.pdf
- **Robert Skeel:** *"Roundoff Error and the Patriot Missile"*, *SIAM News*, Vol. 25, No. 4, p. 11 (July 1992) — partial fix across ~6 call sites preventing error cancellation.
  - Article PDF: https://www-users.cse.umn.edu/~arnold/disasters/Patriot-dharan-skeel-siam.pdf
  - Summary page (Prof. Douglas Arnold, University of Minnesota): https://www-users.cse.umn.edu/~arnold/disasters/patriot.html
