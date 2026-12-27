/* Direct Sound driver: streams 4-bit IMA-ADPCM music (FIFO A) and mixes short 8-bit PCM
 * effects (FIFO B).  Timer0 paces both FIFOs at 13379 Hz = exactly 224 samples per frame.
 *
 * Every VBlank (IWRAM, the same trick the stock m4a engine uses):
 *   1. restart DMA1/DMA2 on the buffer that was decoded last frame, and restart Timer0,
 *   2. decode the next 224 samples into the other buffer.
 * Direct Sound samples are SIGNED 8-bit; silence is 0.
 * ADPCM block (116 bytes): s16 predictor, u8 step index, u8 pad, 112 bytes = 224 nibbles.
 */
#include "audio.h"
#include "audio_ids.h"
#include "audio_data.h"

#define TIMER_RELOAD (65536 - 1254)       /* 16777216 / 1254 = 13379 Hz */
#define FRAME_SAMPLES 224
#define BLOCK_BYTES  (4 + FRAME_SAMPLES / 2)
#define NVOICE 3

static s8 g_buf_a[2][FRAME_SAMPLES] ALIGN4 EWRAM_BSS;
static s8 g_buf_b[2][FRAME_SAMPLES] ALIGN4 EWRAM_BSS;

static struct {
    int  cur_track, fade_frames, fade_step, fade_fp, volume;
    const AudioMusic *track;
    u32  block;
    bool finished;
    u8   ready;                 /* buffer that starts playing at the next VBlank */
} g_music;

static int g_master_music = 256, g_master_sfx = 256;   /* options-screen levels, 0..256 */

typedef struct { const AudioSfx *sfx; u32 pos; } Voice;
static Voice g_voice[NVOICE];
static u8 g_sfx_ready;

IWRAM_DATA static const s8 index_table[8] = { -1, -1, -1, -1, 2, 4, 6, 8 };
IWRAM_DATA static const u16 step_table[89] = {
    7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45,
    50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253,
    279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166,
    1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428,
    4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289,
    16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767
};

#define ADPCM_STEP(nib) do {                                            \
        int st = step_table[idx];                                       \
        int df = st >> 3;                                               \
        if ((nib) & 4) df += st;                                        \
        if ((nib) & 2) df += st >> 1;                                   \
        if ((nib) & 1) df += st >> 2;                                   \
        if ((nib) & 8) pred -= df; else pred += df;                     \
        if (pred > 32767) pred = 32767; else if (pred < -32768) pred = -32768; \
        idx += index_table[(nib) & 7];                                  \
        if (idx < 0) idx = 0; else if (idx > 88) idx = 88;              \
    } while (0)

IWRAM_CODE static void decode_block(const u8 *blk, s8 *out, int volume)
{
    int pred = (s16)(blk[0] | (blk[1] << 8));
    int idx = blk[2];
    if (idx > 88) idx = 88;
    const u8 *src = blk + 4;
    for (int i = 0; i < FRAME_SAMPLES; i += 2) {
        u32 b = *src++;
        ADPCM_STEP(b & 15);
        /* Rounding instead of floor to eliminate negative DC bias from truncation */
        out[i] = (s8)(((pred * volume) + 32768) >> 16);
        ADPCM_STEP(b >> 4);
        out[i + 1] = (s8)(((pred * volume) + 32768) >> 16);
    }
}

IWRAM_CODE static void fill_zero(s8 *out)
{
    u32 *w = (u32 *)out;
    for (int i = 0; i < FRAME_SAMPLES / 4; i++) w[i] = 0;
}

/* Music: produce the block that plays next into 'out'; handles loop / end of track. */
IWRAM_CODE static void music_fill(s8 *out)
{
    const AudioMusic *t = g_music.track;
    if (!t || g_music.finished) { fill_zero(out); return; }
    decode_block(t->data + g_music.block * BLOCK_BYTES, out, (g_music.volume * g_master_music) >> 8);
    if (++g_music.block >= t->blocks) {
        if (t->loop_end > t->loop_start) g_music.block = t->loop_start;
        else { g_music.finished = true; g_music.cur_track = MUS_NONE; g_music.track = 0; }
    }
}

/* Effects: sum the active voices into 'out'. */
IWRAM_CODE static void sfx_fill(s8 *out)
{
    static s16 mix[FRAME_SAMPLES] EWRAM_BSS;
    bool any = false;
    for (int v = 0; v < NVOICE; v++) {
        Voice *vo = &g_voice[v];
        if (!vo->sfx) continue;
        u32 remain = vo->sfx->samples - vo->pos;
        int n = remain > FRAME_SAMPLES ? FRAME_SAMPLES : (int)remain;
        const s8 *src = (const s8 *)vo->sfx->data + vo->pos;
        if (!any) { for (int i = 0; i < FRAME_SAMPLES; i++) mix[i] = 0; any = true; }
        for (int i = 0; i < n; i++) mix[i] += src[i];
        vo->pos += (u32)n;
        if (vo->pos >= vo->sfx->samples) vo->sfx = 0;
    }
    if (!any) { fill_zero(out); return; }
    for (int i = 0; i < FRAME_SAMPLES; i++) {
        int m = (mix[i] * g_master_sfx) >> 8;
        out[i] = (s8)(m > 127 ? 127 : m < -128 ? -128 : m);
    }
}

static volatile bool s_audio_ready;   /* VBlank IRQ is enabled before audio_init() runs */

IWRAM_CODE void audio_vblank(void)
{
    if (!s_audio_ready) return;
    /* 1. restart the streams on the buffers filled last frame */
    u32 pa = (u32)g_buf_a[g_music.ready], pb = (u32)g_buf_b[g_sfx_ready];
    REG_TMCNT_H(0) = 0;
    REG_DMA_CNT(1) = 0; REG_DMA_CNT(2) = 0;
    REG_DMA_SAD(1) = pa; REG_DMA_SAD(2) = pb;
    REG_DMA_DAD(1) = (u32)&REG_FIFO_A; REG_DMA_DAD(2) = (u32)&REG_FIFO_B;
    REG_DMA_CNT(1) = DMA_ENABLE | DMA_32 | DMA_DST_FIX | DMA_SOUND | DMA_REPEAT | 4;
    REG_DMA_CNT(2) = DMA_ENABLE | DMA_32 | DMA_DST_FIX | DMA_SOUND | DMA_REPEAT | 4;
    REG_TMCNT_L(0) = (u16)TIMER_RELOAD;
    REG_TMCNT_H(0) = TM_ENABLE;

    /* 2. decode the next frame into the idle buffers */
    if (g_music.fade_frames > 0) {
        g_music.fade_frames--;
        g_music.fade_fp -= g_music.fade_step;
        g_music.volume = g_music.fade_fp > 0 ? g_music.fade_fp >> 8 : 0;
        if (g_music.fade_frames == 0) {
            g_music.finished = true; g_music.cur_track = MUS_NONE; g_music.track = 0; g_music.volume = 256;
        }
    }
    u8 na = g_music.ready ^ 1, nb = g_sfx_ready ^ 1;
    music_fill(g_buf_a[na]);
    sfx_fill(g_buf_b[nb]);
    g_music.ready = na;
    g_sfx_ready = nb;
}

void audio_init(void)
{
    g_music.cur_track = MUS_NONE; g_music.track = 0; g_music.finished = true;
    g_music.volume = 256; g_music.fade_frames = 0; g_music.block = 0; g_music.ready = 0;
    g_sfx_ready = 0;
    for (int v = 0; v < NVOICE; v++) g_voice[v].sfx = 0;
    for (int b = 0; b < 2; b++) { fill_zero(g_buf_a[b]); fill_zero(g_buf_b[b]); }

    REG_SOUNDCNT_X = 0x0080;                 /* master enable */
    REG_SOUNDCNT_L = 0;
    /* A and B -> both speakers, Timer0, 100% volume; reset both FIFOs once */
    REG_SOUNDCNT_H = 0x330E | 0x8800;
    REG_SOUNDCNT_H = 0x330E;
    REG_DMA_DAD(1) = (u32)&REG_FIFO_A;
    REG_DMA_DAD(2) = (u32)&REG_FIFO_B;
    s_audio_ready = true;
}

/* The IRQ may fire between any two instructions; keep multi-field updates atomic. */
static u16 irq_off(void) { u16 m = REG_IME; REG_IME = 0; return m; }
static void irq_on(u16 m) { REG_IME = m; }

void music_play(int id)
{
    if (id == MUS_NONE) { music_stop(); return; }
    if (id < 0 || id >= MUS_COUNT) return;
    if (g_music.cur_track == id && !g_music.finished) return;
    const AudioMusic *t = &g_audio_music[id];
    if (!t->data || !t->blocks) return;

    u16 m = irq_off();
    g_music.cur_track = id; g_music.track = t; g_music.block = 0;
    g_music.volume = 256; g_music.fade_frames = 0; g_music.finished = false;
    music_fill(g_buf_a[g_music.ready]);      /* first block starts at the next VBlank */
    irq_on(m);
}

void music_stop(void)
{
    u16 m = irq_off();
    g_music.cur_track = MUS_NONE; g_music.track = 0; g_music.finished = true;
    g_music.fade_frames = 0; g_music.volume = 256;
    fill_zero(g_buf_a[g_music.ready]);
    irq_on(m);
}

void music_fade(int frames)
{
    if (frames <= 0) { music_stop(); return; }
    if (g_music.finished) return;
    g_music.fade_step = bios_div(g_music.volume << 8, frames);
    g_music.fade_fp = g_music.volume << 8; g_music.fade_frames = frames;
}

void music_volume(int v)
{
    if (v < 0) v = 0;
    if (v > 256) v = 256;
    g_music.volume = v;
}

static int clamp256(int v) { return v < 0 ? 0 : v > 256 ? 256 : v; }
void audio_master(int music, int sfx) { g_master_music = clamp256(music); g_master_sfx = clamp256(sfx); }

int  music_current(void)  { return g_music.cur_track; }
bool music_finished(void) { return g_music.finished; }

void sfx_play(int id)
{
    if (id <= SFX_NONE || id >= SFX_COUNT) return;
    const AudioSfx *s = &g_audio_sfx[id];
    if (!s->data || !s->samples) return;
    u16 m = irq_off();
    int slot = -1, oldest = 0;
    u32 best = 0;
    for (int v = 0; v < NVOICE; v++) {
        if (!g_voice[v].sfx) { slot = v; break; }
        if (g_voice[v].pos >= best) { best = g_voice[v].pos; oldest = v; }
    }
    if (slot < 0) slot = oldest;
    g_voice[slot].sfx = s; g_voice[slot].pos = 0;
    irq_on(m);
}
