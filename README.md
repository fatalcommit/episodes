# Fatal Commit — Software Disasters, Reproduced in Runnable Code

[![Verify All Bug Reproductions](https://github.com/fatalcommit/episodes/actions/workflows/verify.yml/badge.svg)](https://github.com/fatalcommit/episodes/actions/workflows/verify.yml)

Every episode on [**Fatal Commit**](https://github.com/fatalcommit) pairs documentary storytelling with a real, runnable reproduction of the bug shown on screen.

- **Zero dependencies:** Every reproduction runs out of the box with standard toolchains (Python 3 stdlib, `cc`/`gcc`, `rustc`, etc.).
- **Primary sources only:** Every number, timestamp, and quote links back to official accident reports, court records, CVEs, or original papers.
- **Verified in CI:** GitHub Actions executes every episode's reproduction on every push to guarantee the numbers on screen match the code.

## Episode Index

| # | Incident | Bug Class | Language | Run Command | Primary Source |
|---|---|---|---|---|---|
| 01 | [Patriot Missile Defense, Dhahran (1991)](./01-patriot-dhahran/) | 24-bit fixed-point chopping & partial fix | Python 3 | `python3 01-patriot-dhahran/patriot_clock.py` | [GAO/IMTEC-92-26](https://www.gao.gov/products/imtec-92-26) |
| 02 | [Apple "goto fail", CVE-2014-1266 (2014)](./02-apple-goto-fail/) | Control flow: duplicated `goto` skips signature check | C | `cc 02-apple-goto-fail/goto_fail.c -o goto_fail && ./goto_fail` | [Apple iOS 7.0.6 security content](https://support.apple.com/103608) |
| 03 | [Zune 30 freeze, December 31, 2008](./03-zune-leap-year/) | Infinite loop: leap-year boundary (day 366) never decrements | C | `cc 03-zune-leap-year/zune_clock.c -o zune_clock && ./zune_clock` | [Microsoft Zune advisory + FAQ (Dec 31, 2008)](https://learn.microsoft.com/en-us/archive/blogs/mthree/advisory-30gb-zune-issues-noted-today-related-to-time-and-the-leap-year) |

## Verify All Episodes Locally

```bash
python3 scripts/verify_all.py
```
