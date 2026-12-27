/* GBA hardware definitions.  Freestanding: no libc, no libgcc (see runtime.c). */
#ifndef GBA_H
#define GBA_H

#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

typedef uint8_t  u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef int8_t   s8;
typedef int16_t  s16;
typedef int32_t  s32;

#define ARRAY_LEN(a)   ((int)(sizeof(a) / sizeof((a)[0])))
#define ALIGN4         __attribute__((aligned(4)))
/* Hot code / data that must not pay cartridge wait-states. Loaded from ROM by crt0. */
#define IWRAM_CODE     __attribute__((section(".iwram"), target("arm"), noinline))
#define IWRAM_DATA     __attribute__((section(".iwram_data")))
#define EWRAM_BSS      __attribute__((section(".ewram_bss")))

#define REG8(a)   (*(volatile u8 *)(a))
#define REG16(a)  (*(volatile u16 *)(a))
#define REG32(a)  (*(volatile u32 *)(a))

/* ---------------------------------------------------------------- display */
#define REG_DISPCNT   REG16(0x04000000)
#define REG_DISPSTAT  REG16(0x04000004)
#define REG_VCOUNT    REG16(0x04000006)
#define REG_BGCNT(n)  REG16(0x04000008 + (n) * 2)
#define REG_BGHOFS(n) REG16(0x04000010 + (n) * 4)
#define REG_BGVOFS(n) REG16(0x04000012 + (n) * 4)
#define REG_WIN0H     REG16(0x04000040)
#define REG_WIN1H     REG16(0x04000042)
#define REG_WIN0V     REG16(0x04000044)
#define REG_WIN1V     REG16(0x04000046)
#define REG_WININ     REG16(0x04000048)
#define REG_WINOUT    REG16(0x0400004A)
#define REG_MOSAIC    REG16(0x0400004C)
#define REG_BLDCNT    REG16(0x04000050)
#define REG_BLDALPHA  REG16(0x04000052)
#define REG_BLDY      REG16(0x04000054)

#define DCNT_MODE0    0x0000
#define DCNT_MODE1    0x0001
#define DCNT_MODE2    0x0002
#define DCNT_OBJ_1D   0x0040
#define DCNT_BLANK    0x0080
#define DCNT_BG0      0x0100
#define DCNT_BG1      0x0200
#define DCNT_BG2      0x0400
#define DCNT_BG3      0x0800
#define DCNT_OBJ      0x1000
#define DCNT_WIN0     0x2000
#define DCNT_WIN1     0x4000
#define DCNT_OBJWIN   0x8000

#define DSTAT_VBL_IRQ 0x0008

/* BGCNT: priority | charblock<<2 | mosaic<<6 | 8bpp<<7 | screenblock<<8 | size<<14 */
#define BG_PRIO(p)    (p)
#define BG_CBB(n)     ((n) << 2)
#define BG_MOSAIC     0x0040
#define BG_8BPP       0x0080
#define BG_SBB(n)     ((n) << 8)
#define BG_32x32      0x0000
#define BG_64x32      0x4000
#define BG_32x64      0x8000
#define BG_64x64      0xC000

/* blend */
#define BLD_BG0 0x0001
#define BLD_BG1 0x0002
#define BLD_BG2 0x0004
#define BLD_BG3 0x0008
#define BLD_OBJ 0x0010
#define BLD_BD  0x0020
#define BLD_ALL 0x003F
#define BLD_ALPHA  0x0040
#define BLD_WHITE  0x0080
#define BLD_BLACK  0x00C0
#define BLD_TOP(x)    (x)
#define BLD_BOT(x)    ((x) << 8)

#define SCREEN_W 240
#define SCREEN_H 160

/* ----------------------------------------------------------------- memory */
#define MEM_PAL_BG   ((volatile u16 *)0x05000000)
#define MEM_PAL_OBJ  ((volatile u16 *)0x05000200)
#define MEM_VRAM     ((volatile u16 *)0x06000000)
#define MEM_VRAM_OBJ ((volatile u16 *)0x06010000)
#define MEM_OAM      ((volatile u16 *)0x07000000)
#define CHARBLOCK(n)   ((volatile u16 *)(0x06000000 + (n) * 0x4000))
#define SCREENBLOCK(n) ((volatile u16 *)(0x06000000 + (n) * 0x0800))
/* One 4bpp tile = 32 bytes. OBJ tile n lives at OBJ_TILE(n). */
#define OBJ_TILE(n)    ((volatile u16 *)(0x06010000 + (n) * 32))
#define SRAM           ((volatile u8 *)0x0E000000)

#define RGB15(r, g, b) ((u16)((r) | ((g) << 5) | ((b) << 10)))
#define RGB8(r, g, b)  RGB15((r) >> 3, (g) >> 3, (b) >> 3)

/* tilemap entry: tile | hflip<<10 | vflip<<11 | pal<<12 */
#define TE(tile, pal)        ((u16)((tile) | ((pal) << 12)))
#define TE_HFLIP 0x0400
#define TE_VFLIP 0x0800

/* ------------------------------------------------------------------- OAM */
typedef struct { u16 a0, a1, a2, pad; } ALIGN4 ObjAttr;
#define OBJ_Y(y)        ((y) & 0xFF)
#define OBJ_HIDE        0x0200
#define OBJ_AFFINE      0x0100
#define OBJ_DBL         0x0200
#define OBJ_ALPHA_MODE  0x0400
#define OBJ_WINDOW_MODE 0x0800
#define OBJ_MOSAIC      0x1000
#define OBJ_8BPP        0x2000
#define OBJ_SQUARE      0x0000
#define OBJ_WIDE        0x4000
#define OBJ_TALL        0x8000
#define OBJ_X(x)        ((x) & 0x1FF)
#define OBJ_HFLIP       0x1000
#define OBJ_VFLIP       0x2000
#define OBJ_SIZE(n)     ((n) << 14)
#define OBJ_TILE_ID(t)  ((t) & 0x3FF)
#define OBJ_PRIO(p)     ((p) << 10)
#define OBJ_PAL(p)      ((p) << 12)

/* Sprite shape/size combinations (a0 shape | a1 size) */
enum {
    SPR_8x8,   SPR_16x16, SPR_32x32, SPR_64x64,
    SPR_16x8,  SPR_32x8,  SPR_32x16, SPR_64x32,
    SPR_8x16,  SPR_8x32,  SPR_16x32, SPR_32x64
};

/* ------------------------------------------------------------------- DMA */
#define REG_DMA_SAD(n) REG32(0x040000B0 + (n) * 12)
#define REG_DMA_DAD(n) REG32(0x040000B4 + (n) * 12)
#define REG_DMA_CNT(n) REG32(0x040000B8 + (n) * 12)   /* count | ctrl<<16 */
#define DMA_ENABLE   0x80000000u
#define DMA_32       0x04000000u
#define DMA_SRC_FIX  0x01000000u
#define DMA_DST_FIX  0x00400000u
#define DMA_DST_RELOAD 0x00600000u
#define DMA_REPEAT   0x02000000u
#define DMA_VBLANK   0x10000000u
#define DMA_SOUND    0x30000000u

/* ---------------------------------------------------------------- sound */
#define REG_SOUNDCNT_L REG16(0x04000080)
#define REG_SOUNDCNT_H REG16(0x04000082)
#define REG_SOUNDCNT_X REG16(0x04000084)
#define REG_FIFO_A     REG32(0x040000A0)
#define REG_FIFO_B     REG32(0x040000A4)

/* ---------------------------------------------------------------- timers */
#define REG_TMCNT_L(n) REG16(0x04000100 + (n) * 4)
#define REG_TMCNT_H(n) REG16(0x04000102 + (n) * 4)
#define TM_ENABLE 0x0080
#define TM_IRQ    0x0040
#define TM_CASCADE 0x0004

/* ------------------------------------------------------------------ input */
#define REG_KEYINPUT REG16(0x04000130)
#define KEY_A      0x0001
#define KEY_B      0x0002
#define KEY_SELECT 0x0004
#define KEY_START  0x0008
#define KEY_RIGHT  0x0010
#define KEY_LEFT   0x0020
#define KEY_UP     0x0040
#define KEY_DOWN   0x0080
#define KEY_R      0x0100
#define KEY_L      0x0200
#define KEY_DPAD   (KEY_RIGHT | KEY_LEFT | KEY_UP | KEY_DOWN)

/* ------------------------------------------------------------- interrupts */
#define REG_IE     REG16(0x04000200)
#define REG_IF     REG16(0x04000202)
#define REG_WAITCNT REG16(0x04000204)
#define REG_IME    REG16(0x04000208)
#define IRQ_VBLANK 0x0001
#define IRQ_HBLANK 0x0002
#define IRQ_VCOUNT 0x0004
#define IRQ_TIMER0 0x0008
#define IRQ_TIMER1 0x0010
#define IRQ_TIMER2 0x0020
#define IRQ_TIMER3 0x0040
#define IRQ_DMA1   0x0200
#define IRQ_DMA2   0x0400
#define IRQ_DMA3   0x0800
#define IRQ_KEYPAD 0x1000
#define IRQ_VECTOR   (*(volatile u32 *)0x03007FFC)
#define IRQ_BIOSFLAG (*(volatile u16 *)0x03007FF8)

/* ----------------------------------------------------------------- BIOS */
void bios_vblank_wait(void);                         /* SWI 05 (needs IME + VBLANK in IE) */
void bios_lz77_wram(const void *src, void *dst);     /* SWI 11 */
void bios_lz77_vram(const void *src, void *dst);     /* SWI 12 (16-bit writes, VRAM-safe) */
void bios_cpuset32(const void *src, void *dst, u32 words);       /* SWI 0B copy words */
void bios_cpufill32(const u32 *valptr, void *dst, u32 words);    /* SWI 0B fill words */
s32  bios_div(s32 num, s32 den);                      /* SWI 06 */
s32  bios_mod(s32 num, s32 den);
u32  bios_sqrt(u32 v);                                /* SWI 08 */
void bios_soft_reset(void);

/* ----------------------------------------------------------- engine-wide */
extern volatile u32 g_vblank_count;   /* ++ in VBlank IRQ */
void irq_init(void);
void gfx_wait_vblank(void);

/* Per-frame latched input; refreshed by input_poll(). */
extern u16 g_keys, g_keys_prev;
#define KEY_DOWN_NOW(k)  (g_keys & (k))
#define KEY_PRESSED(k)   ((g_keys & (k)) && !(g_keys_prev & (k)))
#define KEY_RELEASED(k)  (!(g_keys & (k)) && (g_keys_prev & (k)))
void input_poll(void);

/* runtime.c */
void *memcpy(void *d, const void *s, size_t n);
void *memset(void *d, int c, size_t n);
void *memmove(void *d, const void *s, size_t n);
int   memcmp(const void *a, const void *b, size_t n);
size_t strlen(const char *s);
int   rand(void);
void  srand(unsigned seed);
int   rand_range(int n);          /* 0 .. n-1 */

#endif
