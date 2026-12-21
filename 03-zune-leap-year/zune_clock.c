/*
 * Fatal Commit 03: the Zune 30 freeze, December 31, 2008.
 *
 * RECONSTRUCTION. The while loop below is the year loop published on
 * December 31, 2008 (Make, TechCrunch, Ed Felten / CITP, Scott Hanselman),
 * from the clock driver of the Zune 30. Everything around it (function
 * name, signature, leap-year test, the pass counter, the month/day step)
 * is written here so the loop can run on its own. It is not the original
 * driver source.
 *
 * The clock counts days since January 1, 1980 (January 1, 1980 = day 1).
 * December 31, 2008 is day 10593.
 *
 *   cc zune_clock.c -o zune_clock && ./zune_clock
 *   cc -DFIXED zune_clock.c -o zune_fixed && ./zune_fixed
 *   ./zune_clock --live 10593      (no pass limit: it never returns; Ctrl-C)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define ORIGINYEAR 1980

static int IsLeapYear(int year)
{
    return (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
}

/* Returns 1 when the loop finished, 0 when it hit the pass limit. */
static int ConvertDays(unsigned days, unsigned long long limit,
                       int *out_year, unsigned *out_days,
                       unsigned long long *out_passes)
{
    int year;
    volatile unsigned long long passes = 0;

    year = ORIGINYEAR; /* = 1980 */

    while (days > 365)
    {
        if (++passes == limit) {        /* pass limit, added for this demo */
            *out_year = year; *out_days = days; *out_passes = passes;
            return 0;
        }
        if (limit == 0 && passes % 1000000000ULL == 0) {
            printf("  ... %llu passes, year = %d, days = %u\n",
                   (unsigned long long)passes, year, days);
            fflush(stdout);
        }

        if (IsLeapYear(year))
        {
            if (days > 366)
            {
                days -= 366;
                year += 1;
            }
#ifdef FIXED
            else
            {
                break;                  /* day 366 of a leap year: Dec 31 */
            }
#endif
        }
        else
        {
            days -= 365;
            year += 1;
        }
    }

    *out_year = year; *out_days = days; *out_passes = passes;
    return 1;
}

static void month_day(int year, unsigned yday, int *month, int *mday)
{
    static const int len[12] = {31,28,31,30,31,30,31,31,30,31,30,31};
    int m = 0;
    while (m < 12) {
        int n = len[m] + (m == 1 && IsLeapYear(year));
        if (yday <= (unsigned)n) break;
        yday -= n;
        m++;
    }
    *month = m + 1;
    *mday = (int)yday;
}

static void run(unsigned day, unsigned long long limit)
{
    static const char *mon[12] = {"Jan","Feb","Mar","Apr","May","Jun",
                                  "Jul","Aug","Sep","Oct","Nov","Dec"};
    int year, month, mday;
    unsigned rest;
    unsigned long long passes;

    printf("day %u: ", day);
    fflush(stdout);
    if (ConvertDays(day, limit, &year, &rest, &passes)) {
        month_day(year, rest, &month, &mday);
        printf("%s %d, %d   (%llu %s)\n", mon[month - 1], mday, year, passes,
               passes == 1 ? "pass" : "passes");
    } else {
        printf("STILL IN THE LOOP after %llu passes: year = %d, days = %u\n",
               passes, year, rest);
    }
}

int main(int argc, char **argv)
{
    unsigned long long limit = 100000000ULL;  /* 100 million passes */
    int i = 1, any = 0;

#ifdef FIXED
    printf("build: FIXED (else break)\n");
#else
    printf("build: original loop\n");
#endif
    if (argc > 1 && strcmp(argv[1], "--live") == 0) {
        limit = 0;                            /* no pass limit */
        i = 2;
    }
    for (; i < argc; i++) {
        run((unsigned)strtoul(argv[i], NULL, 10), limit);
        any = 1;
    }
    if (!any) {
        run(10592, limit);   /* Tue Dec 30, 2008 */
        run(10593, limit);   /* Wed Dec 31, 2008 */
        run(10594, limit);   /* Thu Jan  1, 2009 */
    }
    return 0;
}
