/* Freestanding runtime: libc helpers the compiler may call, RNG, and the ARM EABI
 * integer-divide entry points (we link without libgcc).  The division routines must not
 * use '/' or '%' themselves.  Prefer shifts or bios_div() in hot code. */
#include "gba.h"

static u32 g_rand_state = 0x2545F491u;

void *memcpy(void *d, const void *s, size_t n)
{
    u8 *dp = (u8 *)d;
    const u8 *sp = (const u8 *)s;
    if ((((u32)dp | (u32)sp) & 3) == 0) {
        u32 *dw = (u32 *)dp;
        const u32 *sw = (const u32 *)sp;
        while (n >= 4) { *dw++ = *sw++; n -= 4; }
        dp = (u8 *)dw; sp = (const u8 *)sw;
    }
    while (n--) *dp++ = *sp++;
    return d;
}

void *memset(void *d, int c, size_t n)
{
    u8 *p = (u8 *)d;
    u32 v = (u8)c; v |= v << 8; v |= v << 16;
    if (((u32)p & 3) == 0) {
        u32 *w = (u32 *)p;
        while (n >= 4) { *w++ = v; n -= 4; }
        p = (u8 *)w;
    }
    while (n--) *p++ = (u8)c;
    return d;
}

void *memmove(void *d, const void *s, size_t n)
{
    u8 *dp = (u8 *)d;
    const u8 *sp = (const u8 *)s;
    if (dp < sp) { while (n--) *dp++ = *sp++; }
    else { dp += n; sp += n; while (n--) *--dp = *--sp; }
    return d;
}

int memcmp(const void *a, const void *b, size_t n)
{
    const u8 *x = (const u8 *)a, *y = (const u8 *)b;
    while (n--) { if (*x != *y) return *x - *y; x++; y++; }
    return 0;
}

size_t strlen(const char *s)
{
    size_t n = 0;
    while (s[n]) n++;
    return n;
}

/* xorshift32 */
int rand(void)
{
    u32 x = g_rand_state;
    x ^= x << 13; x ^= x >> 17; x ^= x << 5;
    g_rand_state = x;
    return (int)(x >> 8) & 0x7FFFFF;
}

void srand(unsigned seed) { g_rand_state = seed ? seed : 1; }

int rand_range(int n)
{
    if (n <= 1) return 0;
    return (int)(((u32)(rand() & 0xFFFF) * (u32)n) >> 16);
}

typedef unsigned long long u64;

static u32 udivmod(u32 n, u32 d, u32 *rem)
{
    u32 q = 0, r = 0;
    if (d == 0) { *rem = n; return 0; }
    for (int i = 31; i >= 0; i--) {
        r = (r << 1) | ((n >> i) & 1u);
        if (r >= d) { r -= d; q |= 1u << i; }
    }
    *rem = r;
    return q;
}

u32 __aeabi_uidiv(u32 n, u32 d) { u32 r; return udivmod(n, d, &r); }

u64 __aeabi_uidivmod(u32 n, u32 d)
{
    u32 r; u32 q = udivmod(n, d, &r);
    return (u64)q | ((u64)r << 32);
}

s32 __aeabi_idiv(s32 n, s32 d)
{
    u32 r;
    u32 un = n < 0 ? 0u - (u32)n : (u32)n;
    u32 ud = d < 0 ? 0u - (u32)d : (u32)d;
    u32 q = udivmod(un, ud, &r);
    return ((n < 0) != (d < 0)) ? (s32)(0u - q) : (s32)q;
}

u64 __aeabi_idivmod(s32 n, s32 d)
{
    u32 r;
    u32 un = n < 0 ? 0u - (u32)n : (u32)n;
    u32 ud = d < 0 ? 0u - (u32)d : (u32)d;
    u32 q = udivmod(un, ud, &r);
    s32 sq = ((n < 0) != (d < 0)) ? (s32)(0u - q) : (s32)q;
    s32 sr = (n < 0) ? (s32)(0u - r) : (s32)r;
    return (u64)(u32)sq | ((u64)(u32)sr << 32);
}
