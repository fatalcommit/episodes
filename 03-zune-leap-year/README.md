# Episode 03 — The Zune 30 freeze (December 31, 2008)

▶ **Watch the episode:** https://www.youtube.com/watch?v=pPmchfuDbww

Early on **December 31, 2008**, Microsoft's 2006 model Zune 30GB players froze on the start-up screen. Microsoft's FAQ asked and answered it the same day: *"Why did this occur at precisely 12:01 a.m. on December 31, 2008? There is a bug in the internal clock driver causing the 30GB device to improperly handle the last day of a leap year."* Zune 80, 120 and the flash models were not affected. The players came back on their own the next day.

The clock counts days since January 1, 1980. To turn that count into a date, the driver subtracts one year at a time. In a leap year it only subtracts when more than 366 days are left. On the last day of a leap year exactly 366 are left: the loop keeps going (`days > 365`), but neither branch changes `days`. December 31, 2008 was the first such day the Zune 30 (launched November 14, 2006) ever saw.

## Run the Reproduction

Zero dependencies, any C compiler (`cc`, `clang` or `gcc`):

```bash
# 1. The loop as published from the Zune 30 clock driver
cc zune_clock.c -o zune_clock && ./zune_clock

# 2. One possible fix: stop on day 366 of a leap year
cc -DFIXED zune_clock.c -o zune_fixed && ./zune_fixed

# 3. Without the demo's pass limit: it never returns (Ctrl-C to stop)
./zune_clock --live 10593
```

### Expected Output

```text
build: original loop
day 10592: Dec 30, 2008   (28 passes)
day 10593: STILL IN THE LOOP after 100000000 passes: year = 2008, days = 366
day 10594: Jan 1, 2009   (29 passes)
```

```text
build: FIXED (else break)
day 10592: Dec 30, 2008   (28 passes)
day 10593: Dec 31, 2008   (29 passes)
day 10594: Jan 1, 2009   (29 passes)
```

The same loop hangs on the last day of every leap year: `./zune_clock 366` (Dec 31, 1980) and `./zune_clock 12054` (Dec 31, 2012) both stop at `days = 366`.

> **Reconstruction note:** the `while` loop is the one published on December 31, 2008 from the Zune 30 clock driver (see sources). The function wrapper, the leap-year test, the pass counter (a pass limit added so the demo returns), the month/day step and the fix are written for this repository. It is not the original driver file. Day numbering: January 1, 1980 = day 1.

## The Published Loop

```c
year = ORIGINYEAR; /* = 1980 */

while (days > 365)
{
    if (IsLeapYear(year))
    {
        if (days > 366)
        {
            days -= 366;
            year += 1;
        }
    }
    else
    {
        days -= 365;
        year += 1;
    }
}
```

## Primary Sources

- **Microsoft (Zune team statement + FAQ, quoted on a Microsoft blog, last updated 12/31/2008):** cause ("a bug in the internal clock driver related to the way the device handles a leap year"), "12:01 a.m. on December 31, 2008", reset "tomorrow (noon, GMT)", Zune 80/120/flash unaffected.
  - https://learn.microsoft.com/en-us/archive/blogs/mthree/advisory-30gb-zune-issues-noted-today-related-to-time-and-the-leap-year
- **Microsoft, launch press release (Sept 28, 2006):** available in the U.S. on Nov. 14, 2006, $249.99, 30GB.
  - https://news.microsoft.com/source/2006/09/28/microsoft-to-put-zune-experience-in-consumers-hands-on-nov-14/
- **The loop, as published:** Make (Phillip Torrone quoting "itsnotabigtruck", Dec 31, 2008); TechCrunch (Devin Coldewey, Dec 31, 2008); Ed Felten, CITP, "Debugging the Zune Blackout" (Jan 12, 2009).
  - https://makezine.com/2008/12/31/cause-of-zune-leapyear-problem-free/
  - https://techcrunch.com/2008/12/31/zune-bug-explained-in-detail/
  - https://blog.citp.princeton.edu/2009/01/12/debugging-zune-blackout/
- **Day numbering on this hardware:** Rockbox `firmware/drivers/rtc/rtc_mc13783.c` (MC13783 `DAY` register "0 to 32767"; Gigabeat S retail firmware reads day 0 as Dec 31, 1979, so Jan 1, 1980 = day 1).
  - https://github.com/rockbox/rockbox/blob/master/firmware/drivers/rtc/rtc_mc13783.c

Note: Ed Felten's post gives `days = 10592` for December 31, 2008, but with its own rule (`days = 1` on January 1, 1980) that day is 10593, which is also the value that hangs the loop.
