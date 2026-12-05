# Episode 01 — Patriot Missile Defense Failure (Dhahran, 1991)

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

> **Note on GAO Appendix II (8-hour row):** In the printed GAO report (`Appendix II, p. 11`), the 8-hour row prints `.0025` seconds in the inaccuracy column—a famous typographical error for `.0275` seconds (`288,000 × 0.0000000954 ≈ 0.0275`). The adjacent range-gate column (`55 m`) was computed from the true `0.0275 s` value.

## Why the Half-Fix Made It Worse

If every call site had used the same chopped `TENTH` value, subtracting two timestamps (`old_time(now) - old_time(last)`) would have cancelled almost all of the drift (`0.999999046 s`). Instead, an earlier update introduced a more accurate conversion in some places while leaving others on the 24-bit constant (`new_time(now) - old_time(last) = 1.3433 s`), injecting the entire `0.3433 s` accumulated error into the range-gate calculation.

## Primary Sources

- **U.S. General Accounting Office (GAO):** *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia*, `GAO/IMTEC-92-26` (February 4, 1992) — pp. 3–4 (Dhahran casualties & 100-hour uptime), pp. 6–9 (Feb 11 Israeli data, Feb 16 fix release, Feb 21 vague warning, Feb 26 arrival), Appendix II pp. 10–11 (0.3433 s drift & 687 m shift table).
  - Product page: https://www.gao.gov/products/imtec-92-26
  - Official PDF: https://www.gao.gov/assets/imtec-92-26.pdf
- **Robert Skeel:** *"Roundoff Error and the Patriot Missile"*, *SIAM News*, Vol. 25, No. 4, p. 11 (July 1992) — partial fix across ~6 call sites preventing error cancellation.
  - Archive copy (Prof. Douglas Arnold, University of Minnesota): https://www-users.cse.umn.edu/~arnold/disasters/patriot.html
