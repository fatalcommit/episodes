# Episode 04: Ariane 5, flight 501 (June 4, 1996)

The first Ariane 5 broke up 39 seconds after its main engine was told to light. A number about the rocket's sideways speed did not fit into 16 bits. The backup navigation computer shut down, the active one followed 0.05 seconds later, and the flight computer read its diagnostic data as flight data.

The number belonged to a program that had no job after liftoff.

## Run the Reproduction

Python 3, no dependencies:

```bash
# 1. As flown
python3 ariane_501.py

# 2. The same program on Ariane 4's slower climb
python3 ariane_501.py --rocket 4

# 3. A limit on the number, like the four that were protected
python3 ariane_501.py --fix protect

# 4. The program stops at liftoff (recommendation R1)
python3 ariane_501.py --fix switch-off
```

### Expected Output

```text
Ariane 5, fix: none
  -3.00 s  alignment program starts, timer 50 s
   7.00 s  liftoff, alignment has no job left: still running
  36.70 s  backup: 32,787 does not fit in 16 bits (int too big to convert): OFF
  36.75 s  active: 32,787 does not fit in 16 bits (int too big to convert): OFF
  36.75 s  active sends its error code: b'ER'
  36.75 s  flight computer reads b'ER' as an angle: 97.5 degrees off course
           nozzles to the stop, to correct a turn that never happened
           the timer had 10.2 s left
```

> **Reconstruction note:** this is a model, not the flight code, which was written in Ada. The 16-bit limit, the times, the 50 second timer, the growth rate five times that of Ariane 4, the two identical computers, the shutdown on any error and the misread diagnostic data come from the report. The curve of the number, its scale (set so that it passes the limit at 36.7 s), the exact liftoff time (7 s, from "approx. 30 seconds after lift-off") and the error code `b"ER"` are ours.

## Primary Source

- **Ariane 501 Inquiry Board, "ARIANE 5 Flight 501 Failure" (Paris, July 19, 1996):** https://esamultimedia.esa.int/docs/esa-x-1819eng.pdf
  - Chain of events, 64-bit to 16-bit conversion, 50 second timer: section 2.1, pages 3 and 4
  - Seven variables, four protected, shutdown on any exception: section 2.2, page 5
  - Why the program ran after liftoff: section 2.2, pages 5 and 6
  - Times, 0.05 seconds, diagnostic information read as flight data: section 3.1 e to i, page 11
  - Five times faster than Ariane 4: section 3.1, page 12
  - Switch the function off after liftoff: section 4, R1, page 13
