/*
 * goto_fail.c -- Fatal Commit, Episode 02: Apple "goto fail" (CVE-2014-1266)
 *
 * RECONSTRUCTION. The control flow of verify_server_key_exchange() follows
 * Apple's SSLVerifySignedServerKeyExchange() line for line
 * (Security-55471, libsecurity_ssl/lib/sslKeyExchange.c, lines 623-650).
 * The hash (FNV-1a) and the "signature" (digest XOR a server key) are toy
 * stand-ins so the file runs anywhere with a C compiler. They are NOT crypto.
 *
 *   cc goto_fail.c -o goto_fail && ./goto_fail                  # Apple, Feb 2014
 *   cc -DFIXED goto_fail.c -o goto_fixed && ./goto_fixed       # iOS 7.0.6 / OS X 10.9.2
 */
#include <stdio.h>
#include <stdint.h>

typedef int OSStatus;
#define errSSLCrypto (-9809)          /* SecureTransport.h: crypto error */

static uint32_t h;                    /* toy hash state */
static int verify_calls;              /* how often the signature was checked */

static OSStatus hash_init(void)   { h = 2166136261u; return 0; }
static OSStatus hash_update(const char *s)
{
    while (*s) { h ^= (uint8_t)*s++; h *= 16777619u; }
    return 0;
}
static OSStatus hash_final(uint32_t *out) { *out = h; return 0; }

/* toy signature: only the holder of SERVER_KEY can produce digest ^ SERVER_KEY */
static const uint32_t SERVER_KEY = 0x5EC0DE42u;
static OSStatus raw_verify(uint32_t digest, uint32_t signature)
{
    verify_calls++;
    return ((signature ^ SERVER_KEY) == digest) ? 0 : errSSLCrypto;
}

static OSStatus verify_server_key_exchange(const char *clientRandom,
                                           const char *serverRandom,
                                           const char *signedParams,
                                           uint32_t signature)
{
    OSStatus err;
    uint32_t digest = 0;

    if ((err = hash_init()) != 0)
        goto fail;
    if ((err = hash_update(clientRandom)) != 0)
        goto fail;
    if ((err = hash_update(serverRandom)) != 0)
        goto fail;
    if ((err = hash_update(signedParams)) != 0)
        goto fail;
#ifndef FIXED
        goto fail;                    /* the extra line: line 631 in Apple's file */
#endif
    if ((err = hash_final(&digest)) != 0)
        goto fail;

    err = raw_verify(digest, signature);
    if (err) {
        printf("  sslRawVerify returned %d\n", (int)err);
        goto fail;
    }

fail:
    return err;
}

static uint32_t sign(const char *cr, const char *sr, const char *params)
{
    uint32_t d;
    hash_init(); hash_update(cr); hash_update(sr); hash_update(params);
    hash_final(&d);
    return d ^ SERVER_KEY;
}

static void handshake(const char *who, const char *params, uint32_t signature)
{
    const char *cr = "client-random", *sr = "server-random";
    int before = verify_calls;
    OSStatus err = verify_server_key_exchange(cr, sr, params, signature);
    printf("%-9s signature 0x%08X -> err = %d  %s  (signature checked: %s)\n",
           who, (unsigned)signature, (int)err,
           err == 0 ? "ACCEPTED" : "REJECTED",
           verify_calls > before ? "yes" : "no");
}

int main(void)
{
#ifdef FIXED
    puts("build: FIXED (one goto fail)");
#else
    puts("build: Security-55471 (two goto fail)");
#endif
    const char *real = "DH params from the real server";
    const char *fake = "DH params from the attacker";
    handshake("server",   real, sign("client-random", "server-random", real));
    handshake("attacker", fake, 0x00000000u);
    return 0;
}
