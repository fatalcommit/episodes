# Episode 02 — Apple "goto fail" (CVE-2014-1266, February 2014)

▶ **Watch the episode:** https://www.youtube.com/watch?v=6WFnnqWn6s4

On **February 21, 2014**, Apple shipped iOS 7.0.6 and iOS 6.1.6 with a one-sentence security note: *"Secure Transport failed to validate the authenticity of the connection."* OS X followed on **February 25** with 10.9.2.

The cause was one duplicated line in `SSLVerifySignedServerKeyExchange()`, the function that checks that the server really signed its key-exchange parameters during a TLS handshake (TLS 1.0–1.1 path). A second, unconditional `goto fail;` jumped over the signature check. Because the last hash update had just succeeded, `err` was still `0` at the `fail:` label, so the function reported success without verifying anything. A man-in-the-middle could present any key exchange, signed with any key or not signed at all.

## Run the Reproduction

Zero dependencies, any C compiler (`cc`, `clang` or `gcc`):

```bash
# 1. The code as it shipped (Security-55471, OS X 10.9 / iOS 7)
cc goto_fail.c -o goto_fail && ./goto_fail

# 2. The fix (Security-55471.14, OS X 10.9.2): one goto fail removed
cc -DFIXED goto_fail.c -o goto_fixed && ./goto_fixed

# 3. The warning that would have caught it (not part of -Wall)
cc -Wunreachable-code -c goto_fail.c
```

### Expected Output

```text
build: Security-55471 (two goto fail)
server    signature 0x38E8BDFB -> err = 0  ACCEPTED  (signature checked: no)
attacker  signature 0x00000000 -> err = 0  ACCEPTED  (signature checked: no)
```

```text
build: FIXED (one goto fail)
server    signature 0x38E8BDFB -> err = 0  ACCEPTED  (signature checked: yes)
  sslRawVerify returned -9809
attacker  signature 0x00000000 -> err = -9809  REJECTED  (signature checked: yes)
```

With Apple clang 17.0.0, `cc -Wall` prints nothing; `cc -Wunreachable-code` reports `code will never be executed` at the `hash_final` line.

> **Reconstruction note:** the control flow of `verify_server_key_exchange()` follows Apple's function line for line. The hash (FNV-1a) and the "signature" (digest XOR a server key) are toy stand-ins so the file runs anywhere. They are not cryptography.

## The Original Lines

`libsecurity_ssl/lib/sslKeyExchange.c`, tag `Security-55471`, lines 629–633 (the function starts at line 575, `sslRawVerify` is called at line 635, the `fail:` label is at line 647):

```c
    if ((err = SSLHashSHA1.update(&hashCtx, &signedParams)) != 0)
        goto fail;
        goto fail;
    if ((err = SSLHashSHA1.final(&hashCtx, &hashOut)) != 0)
        goto fail;
```

`Security-55179.13` (OS X 10.8.5) has a single `goto fail;` here; `Security-55471.14` (the fixed release) is identical to `Security-55471` except that line 631 is gone (`diff` shows one deleted line).

## Primary Sources

- **Apple, source code:** `Security-55471/libsecurity_ssl/lib/sslKeyExchange.c`, lines 575–650 (vulnerable function), lines 630–631 (the two `goto fail;`).
  - https://github.com/apple-oss-distributions/Security/blob/Security-55471/libsecurity_ssl/lib/sslKeyExchange.c#L575-L650
  - Fixed: https://github.com/apple-oss-distributions/Security/blob/Security-55471.14/libsecurity_ssl/lib/sslKeyExchange.c
  - Before (OS X 10.8.5): https://github.com/apple-oss-distributions/Security/blob/Security-55179.13/libsecurity_ssl/lib/sslKeyExchange.c
- **Apple, "About the security content of iOS 7.0.6"** — entry *Data Security*, CVE-2014-1266 (Impact and Description).
  - https://support.apple.com/103608
- **Apple, "About the security content of OS X Mavericks v10.9.2 and Security Update 2014-001"** — entry *Data Security*, CVE-2014-1266 (available for OS X Mavericks 10.9 and 10.9.1).
  - https://support.apple.com/103380
- **Apple security updates (2014)** — release dates: iOS 7.0.6, iOS 6.1.6 and Apple TV 6.0.2 on 21 Feb 2014.
  - https://support.apple.com/HT205762
- **NIST NVD, CVE-2014-1266** — description (affected: iOS 6.x before 6.1.6, 7.x before 7.0.6, Apple TV 6.x before 6.0.2, OS X 10.9.x before 10.9.2), published 2014-02-22, CVSS v2 5.8, CWE-295.
  - https://nvd.nist.gov/vuln/detail/CVE-2014-1266
- **Adam Langley, "Apple's SSL/TLS bug"**, ImperialViolet, 22 Feb 2014 — analysis, TLS 1.2 not affected, `-Wall` silent in GCC 4.8.2 / Clang 3.3, `-Wunreachable-code` not in `-Wall`, test server on port 1266.
  - https://www.imperialviolet.org/2014/02/22/applebug.html
