/* VBlank interrupt + input.  The IRQ handler lives in IWRAM (ARM) so it never
 * waits on the cartridge bus.  Audio streaming is driven from here, which keeps
 * the DMA sound buffers frame-locked no matter how long game logic takes. */
#include "gba.h"
#include "audio.h"

volatile u32 g_vblank_count;
u16 g_keys, g_keys_prev;

/* Optional hook so tests can inject input without a controller. */
#ifdef AUTOTEST
extern u16 autotest_keys(u32 frame);
#else
static u16 autotest_keys(u32 frame) { (void)frame; return 0; }
#endif

IWRAM_CODE static void irq_handler(void)
{
    u16 flags = REG_IF & REG_IE;

    if (flags & IRQ_VBLANK) {
        g_vblank_count++;
        audio_vblank();
    }

    REG_IF = flags;                 /* acknowledge in hardware */
    IRQ_BIOSFLAG |= flags;          /* ...and for the BIOS IntrWait */
}

void irq_init(void)
{
    REG_IME = 0;
    IRQ_VECTOR = (u32)irq_handler;
    REG_DISPSTAT |= DSTAT_VBL_IRQ;
    REG_IE |= IRQ_VBLANK;
    REG_IME = 1;
}

void gfx_wait_vblank(void)
{
    bios_vblank_wait();
}

void input_poll(void)
{
    g_keys_prev = g_keys;
    g_keys = (u16)(~REG_KEYINPUT & 0x03FF);
    g_keys |= autotest_keys(g_vblank_count);
}
