/* SRAM save slots (1024 bytes each, CRC protected).  All SRAM access runs from IWRAM (8-bit bus, shares the cart bus). */
#ifndef SAVE_H
#define SAVE_H
#include "gba.h"
#include "story_ids.h"

#define SAVE_BLOB 320
/* Extension area, split by owner so independent systems never share bytes:
 *   x[  0.. 95] party / battle   (xs_party)
 *   x[ 96..319] world / quests / time / colony / exploration (xs_world)
 *   x[320..447] progression: affinity, skill trees, art levels, gem crafting (xs_prog) */
#define SAVE_XBLOB 448
#define XS_PARTY_OFF  0
#define XS_PARTY_LEN  96
#define XS_WORLD_OFF  96
#define XS_WORLD_LEN  224
#define XS_PROG_OFF   320
#define XS_PROG_LEN   128

enum { CP_TITLE, CP_INTRO, CP_LAB, CP_SQUARE, CP_ATTACK, CP_MONADO, CP_BATTLE, CP_AFTERMATH, CP_ROAM };

typedef struct {
    u8  checkpoint;
    u8  map, tx, ty, dir;       /* world position (CP_ROAM) */
    u32 visited;                /* bit per map: landmark discovered */
    u32 flags;                  /* story flags */
    u32 gold, xp;
    u8  q[QMAX];                /* quest state | progress << 2 (story_pack) */
    u8  blob[SAVE_BLOB];        /* inventory / equipment / gems / skills / training (inv_pack) */
    u8  x[SAVE_XBLOB];          /* extension area (xsave_pack) */
} SaveData;

#define SAVE_SLOTS 3

/* xsave.c: each subsystem implements xs_<name>(u8 *region, int mode) in its own file.
 * mode XS_RESET new game, XS_NGP new game+ (keep progression), XS_PACK write region, XS_UNPACK read region. */
enum { XS_RESET, XS_NGP, XS_PACK, XS_UNPACK };
void xs_party(u8 *x, int mode);   /* XS_PARTY_LEN bytes - owned by the party/battle code */
void xs_world(u8 *x, int mode);   /* XS_WORLD_LEN bytes - owned by the world/story code */
void xs_prog(u8 *x, int mode);    /* XS_PROG_LEN  bytes - owned by the progression code */
void xsave_pack(u8 *x);
void xsave_unpack(const u8 *x);
void xsave_reset(int mode);       /* XS_RESET or XS_NGP */

bool save_available(void);                      /* SRAM chip present and writable */
bool save_load(int slot, SaveData *d);          /* false: empty / corrupt / old version */
bool save_store(int slot, const SaveData *d);
void save_erase(int slot);

#endif
