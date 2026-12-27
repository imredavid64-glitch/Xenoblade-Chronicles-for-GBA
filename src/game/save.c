#include "save.h"

#define SAVE_MAGIC 0x564D3131u     /* 'VM11' */
#define SAVE_VER   0x3500u
#define SLOT_BYTES 1024
#define Q_OFF      32
#define BLOB_OFF   256
#define X_OFF      (BLOB_OFF + SAVE_BLOB)
_Static_assert(Q_OFF + QMAX <= BLOB_OFF, "quest table overflows save slot");
_Static_assert(X_OFF + SAVE_XBLOB <= SLOT_BYTES, "save slot too small");

IWRAM_CODE static void sram_rd(int off, u8 *dst, int n)
{
    volatile u8 *p = SRAM + off;
    for (int i = 0; i < n; i++) dst[i] = p[i];
}

IWRAM_CODE static void sram_wr(int off, const u8 *src, int n)
{
    volatile u8 *p = SRAM + off;
    for (int i = 0; i < n; i++) p[i] = src[i];
}

IWRAM_CODE static bool sram_probe(void)
{
    volatile u8 *p = SRAM + 0x7FFF;
    u8 old = *p;
    *p = 0x5A; u8 a = *p;
    *p = 0xA5; u8 b = *p;
    *p = old;
    return a == 0x5A && b == 0xA5;
}

bool save_available(void)
{
    static s8 s_ok = -1;
    if (s_ok < 0) s_ok = sram_probe();
    return s_ok > 0;
}

static u16 crc16(const u8 *d, int n)
{
    u16 c = 0x1D0F;
    while (n--) c = (u16)(((c << 3) | (c >> 13)) + *d++ + 1);
    return c;
}

static void put32(u8 *p, u32 v) { p[0] = (u8)v; p[1] = (u8)(v >> 8); p[2] = (u8)(v >> 16); p[3] = (u8)(v >> 24); }
static u32  get32(const u8 *p) { return p[0] | ((u32)p[1] << 8) | ((u32)p[2] << 16) | ((u32)p[3] << 24); }

/* layout: 0 magic, 4 ver, 6 crc, 8 checkpoint, 9 map, 10 tx, 11 ty, 12 dir, 16 visited, 20 flags, 24 gold, 28 xp,
 * 32 quests (QMAX), 256 inventory blob, 576 extension area */
bool save_store(int slot, const SaveData *d)
{
    if (slot < 0 || slot >= SAVE_SLOTS || !save_available()) return false;
    u8 raw[SLOT_BYTES];
    for (int i = 0; i < SLOT_BYTES; i++) raw[i] = 0;
    put32(raw, SAVE_MAGIC);
    raw[4] = (u8)SAVE_VER; raw[5] = (u8)(SAVE_VER >> 8);
    raw[8] = d->checkpoint; raw[9] = d->map; raw[10] = d->tx; raw[11] = d->ty; raw[12] = d->dir;
    put32(raw + 16, d->visited);
    put32(raw + 20, d->flags);
    put32(raw + 24, d->gold);
    put32(raw + 28, d->xp);
    for (int i = 0; i < QMAX; i++) raw[Q_OFF + i] = d->q[i];
    for (int i = 0; i < SAVE_BLOB; i++) raw[BLOB_OFF + i] = d->blob[i];
    for (int i = 0; i < SAVE_XBLOB; i++) raw[X_OFF + i] = d->x[i];
    u16 c = crc16(raw, SLOT_BYTES);          /* crc field is still zero here */
    raw[6] = (u8)c; raw[7] = (u8)(c >> 8);
    sram_wr(slot * SLOT_BYTES, raw, SLOT_BYTES);
    return true;
}

bool save_load(int slot, SaveData *d)
{
    if (slot < 0 || slot >= SAVE_SLOTS || !save_available()) return false;
    u8 raw[SLOT_BYTES];
    sram_rd(slot * SLOT_BYTES, raw, SLOT_BYTES);
    if (get32(raw) != SAVE_MAGIC || (raw[4] | (raw[5] << 8)) != (int)SAVE_VER) return false;
    u16 want = (u16)(raw[6] | (raw[7] << 8));
    raw[6] = raw[7] = 0;
    if (crc16(raw, SLOT_BYTES) != want) return false;
    d->checkpoint = raw[8]; d->map = raw[9]; d->tx = raw[10]; d->ty = raw[11]; d->dir = raw[12];
    d->visited = get32(raw + 16);
    d->flags = get32(raw + 20);
    d->gold = get32(raw + 24);
    d->xp = get32(raw + 28);
    for (int i = 0; i < QMAX; i++) d->q[i] = raw[Q_OFF + i];
    for (int i = 0; i < SAVE_BLOB; i++) d->blob[i] = raw[BLOB_OFF + i];
    for (int i = 0; i < SAVE_XBLOB; i++) d->x[i] = raw[X_OFF + i];
    return true;
}

void save_erase(int slot)
{
    if (slot < 0 || slot >= SAVE_SLOTS || !save_available()) return;
    u8 z[SLOT_BYTES];
    for (int i = 0; i < SLOT_BYTES; i++) z[i] = 0;
    sram_wr(slot * SLOT_BYTES, z, SLOT_BYTES);
}
