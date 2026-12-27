/* Audio test ROM main - plays each track and SFX in sequence for headless verification.
 * Built via: make rom TARGET=audio_test BUILD=build_audio SRC_DIRS="src/engine src/gen tools/audio/testmain"
 */

#include "gba.h"
#include "audio.h"
#include "audio_ids.h"

extern volatile u32 g_vblank_count;
extern u16 g_keys, g_keys_prev;

/* Force immediate music play at startup for testing */
static void test_audio_start(void) {
    REG_SOUNDCNT_X = 0x80;
    REG_SOUNDCNT_L = 0x0000;
    REG_SOUNDCNT_H = 0x70F7;
    music_play(MUS_TITLE);
}

int main(void)
{
    audio_init();
    test_audio_start(); /* Force init and play */

    /* Sequence: play each track for ~3 seconds (180 frames at 60fps), then stop, then play SFX */
    struct { int track; int frames; } seq[] = {
        { MUS_TITLE,   180 },
        { MUS_INTRO,   180 },
        { MUS_COLONY9, 180 },
        { MUS_TENSION, 180 },
        { MUS_BATTLE,  180 },
        { MUS_VICTORY, 180 },
        { MUS_QUIET,   180 },
        { MUS_VISION,  180 },
        { MUS_ENDING,  180 },
        { MUS_NONE,     60 }, /* silence */
    };

    int seq_idx = 0;
    int frame = 0;

    while (1) {
        if (frame == 0) {
            music_play(seq[seq_idx].track);
        }
        if (frame >= seq[seq_idx].frames) {
            frame = 0;
            seq_idx = (seq_idx + 1) % (sizeof(seq) / sizeof(seq[0]));
            continue;
        }

        /* Play SFX at specific frames for testing */
        if (frame == 10) sfx_play(SFX_CURSOR);
        else if (frame == 20) sfx_play(SFX_SELECT);
        else if (frame == 30) sfx_play(SFX_CANCEL);
        else if (frame == 40) sfx_play(SFX_BLIP);
        else if (frame == 50) sfx_play(SFX_STEP);
        else if (frame == 60) sfx_play(SFX_DOOR);
        else if (frame == 70) sfx_play(SFX_SLASH);
        else if (frame == 80) sfx_play(SFX_HIT);
        else if (frame == 90) sfx_play(SFX_CRIT);
        else if (frame == 100) sfx_play(SFX_GUARD);
        else if (frame == 110) sfx_play(SFX_MISS);
        else if (frame == 120) sfx_play(SFX_ENEMY_ATK);
        else if (frame == 130) sfx_play(SFX_ART);
        else if (frame == 140) sfx_play(SFX_MONADO);
        else if (frame == 150) sfx_play(SFX_VISION);
        else if (frame == 160) sfx_play(SFX_HEAL);
        else if (frame == 170) sfx_play(SFX_LEVELUP);
        else if (frame == 175) sfx_play(SFX_ALARM);
        else if (frame == 177) sfx_play(SFX_EXPLODE);
        else if (frame == 179) sfx_play(SFX_FLASH);

        frame++;

        /* Wait for VBlank - the IRQ handler calls audio_vblank() */
        while (g_vblank_count == (u32)frame) { /* spin until next vblank */ }
    }

    return 0;
}
