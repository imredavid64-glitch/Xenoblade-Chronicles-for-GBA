/* Headless mGBA runner (libmgba).  Needs no display, so it works on a locked desktop / CI.
 *
 *   headless <rom> <outdir> "<plan>"
 *
 * plan = entries separated by ';', frame numbers (60 fps):
 *   F:SHOT:name          save <outdir>/name.ppm   (240x160)
 *   F:KEY:NAME[:frames]  press key NAME for N frames (default 4)
 *   F:WAV:name:frames    record audio for N frames to <outdir>/name.wav (32768 Hz stereo s16)
 *   F:END                stop (otherwise stops after the last entry + 1 frame)
 * keys: A B SELECT START RIGHT LEFT UP DOWN R L
 * Also prints a per-event line so callers can see what ran.
 */
#include <mgba/core/core.h>
#include <mgba/core/blip_buf.h>
#include <mgba/core/config.h>
#include <mgba-util/vfs.h>
#include <mgba/gba/interface.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define W 240
#define H 160

typedef struct { int frame; char act[8]; char name[64]; int arg; } Ev;
static Ev ev[2048];
static int nev;

static int keybit(const char *n)
{
    static const char *names[] = {"A","B","SELECT","START","RIGHT","LEFT","UP","DOWN","R","L"};
    int bits = 0;
    char buf[64]; strncpy(buf, n, 63); buf[63] = 0;      /* "A+R" holds several keys at once */
    for (char *t = strtok(buf, "+"); t; t = strtok(NULL, "+"))
        for (int i = 0; i < 10; i++) if (!strcmp(names[i], t)) bits |= 1 << i;
    return bits;
}

static void parse(char *plan)
{
    for (char *s = strtok(plan, ";"); s; s = strtok(NULL, ";")) {
        Ev e; memset(&e, 0, sizeof e);
        char a[64] = "", b[64] = "", c[64] = "";
        int n = sscanf(s, "%d:%63[^:]:%63[^:]:%63[^:]", &e.frame, a, b, c);
        if (n < 2) continue;
        strncpy(e.act, a, 7);
        strncpy(e.name, b, 63);
        e.arg = c[0] ? atoi(c) : 0;
        ev[nev++] = e;
    }
}

static void write_ppm(const char *path, const uint32_t *px)
{
    FILE *f = fopen(path, "wb");
    if (!f) return;
    fprintf(f, "P6\n%d %d\n255\n", W, H);
    for (int i = 0; i < W * H; i++) {
        uint32_t p = px[i];           /* little-endian XBGR8: R is the low byte */
        fputc(p & 0xFF, f); fputc((p >> 8) & 0xFF, f); fputc((p >> 16) & 0xFF, f);
    }
    fclose(f);
}

static void wav_header(FILE *f, uint32_t bytes)
{
    uint32_t rate = 32768, br = rate * 4, riff = 36 + bytes, fmt = 16, sub = bytes;
    uint16_t pcm = 1, ch = 2, ba = 4, bits = 16;
    fwrite("RIFF", 1, 4, f); fwrite(&riff, 4, 1, f); fwrite("WAVEfmt ", 1, 8, f);
    fwrite(&fmt, 4, 1, f); fwrite(&pcm, 2, 1, f); fwrite(&ch, 2, 1, f);
    fwrite(&rate, 4, 1, f); fwrite(&br, 4, 1, f); fwrite(&ba, 2, 1, f); fwrite(&bits, 2, 1, f);
    fwrite("data", 1, 4, f); fwrite(&sub, 4, 1, f);
}

int main(int argc, char **argv)
{
    if (argc < 4) { fprintf(stderr, "usage: headless rom outdir plan\n"); return 2; }
    const char *rom = argv[1], *outdir = argv[2];
    char *plan = strdup(argv[3]);
    parse(plan);

    struct mCore *core = mCoreFind(rom);
    if (!core) { fprintf(stderr, "no core for %s\n", rom); return 1; }
    core->init(core);
    mCoreInitConfig(core, NULL);
    core->setAudioBufferSize(core, 2048);
    static uint32_t video[W * H];
    core->setVideoBuffer(core, video, W);
    if (!mCoreLoadFile(core, rom)) { fprintf(stderr, "cannot load rom\n"); return 1; }
    if (getenv("XB_SAVE")) mCoreAutoloadSave(core);
    core->reset(core);

    blip_t *bl = core->getAudioChannel(core, 0), *br = core->getAudioChannel(core, 1);
    blip_set_rates(bl, core->frequency(core), 32768);
    blip_set_rates(br, core->frequency(core), 32768);

    /* env XB_TRACE=N : single-step the first N instructions, printing pc/cpsr/sp */
    const char *tr = getenv("XB_TRACE");
    if (tr) {
        int n = atoi(tr);
        for (int i = 0; i < n; i++) {
            int32_t pc = 0, sp = 0, cpsr = 0, r0 = 0;
            core->readRegister(core, "pc", &pc); core->readRegister(core, "sp", &sp);
            core->readRegister(core, "cpsr", &cpsr); core->readRegister(core, "r0", &r0);
            printf("T%5d pc=%08x cpsr=%08x sp=%08x r0=%08x\n", i, pc, cpsr, sp, r0);
            core->step(core);
        }
    }

    int last = 0;
    for (int i = 0; i < nev; i++) {
        int end = ev[i].frame + (strcmp(ev[i].act, "WAV") == 0 ? ev[i].arg : 0) + 2;
        if (end > last) last = end;
    }

    int keyhold = 0, keyuntil = -1;
    FILE *wav = NULL; int wav_until = -1; uint32_t wav_bytes = 0;
    char path[512];
    static int16_t abuf[4096 * 2];

    for (int frame = 0; frame <= last; frame++) {
        for (int i = 0; i < nev; i++) {
            if (ev[i].frame != frame) continue;
            if (!strcmp(ev[i].act, "KEY")) {
                keyhold = keybit(ev[i].name);
                keyuntil = frame + (ev[i].arg ? ev[i].arg : 4);
                printf("[%5d] key %s\n", frame, ev[i].name);
            } else if (!strcmp(ev[i].act, "DUMP")) {
                /* F:DUMP:name  -> regs + 64 bytes at VRAM 0x06004000 + first map entries */
                printf("[%5d] dump %s\n", frame, ev[i].name);
                printf(" DISPCNT=%04x", core->busRead16(core, 0x04000000));
                for (int k = 0; k < 4; k++)
                    printf(" BG%dCNT=%04x(%d,%d)", k, core->busRead16(core, 0x04000008 + 2*k),
                           core->busRead16(core, 0x04000010 + 4*k), core->busRead16(core, 0x04000012 + 4*k));
                printf("\n tile@cbb1:");
                for (int k = 0; k < 32; k++) printf(" %02x", core->busRead8(core, 0x06004000 + k));
                printf("\n tile@cbb1+tile1:");
                for (int k = 0; k < 16; k++) printf(" %02x", core->busRead8(core, 0x06004040 + k));
                for (int sb = 24; sb < 27; sb++) {
                    printf("\n sbb%d:", sb);
                    for (int k = 0; k < 40; k++) printf(" %03x", core->busRead16(core, 0x06000000 + sb*0x800 + 2*k + 3*64));
                }
                printf("\n");
                const char *xa = getenv("XB_ADDR");   /* optional: dump 32 bytes at this hex address */
                if (xa) {
                    uint32_t ad = (uint32_t) strtoul(xa, NULL, 16);
                    printf(" mem@%08x:", ad);
                    for (int k = 0; k < 32; k++) printf(" %02x", core->busRead8(core, ad + k));
                    printf("\n");
                }
            } else if (!strcmp(ev[i].act, "WAV")) {
                snprintf(path, sizeof path, "%s/%s.wav", outdir, ev[i].name);
                wav = fopen(path, "wb");
                if (wav) { wav_header(wav, 0); wav_until = frame + ev[i].arg; wav_bytes = 0; }
                printf("[%5d] wav start %s\n", frame, ev[i].name);
            }
        }
        if (frame >= keyuntil) keyhold = 0;
        core->setKeys(core, keyhold);
        core->runFrame(core);

        int n = blip_samples_avail(bl);
        if (n > 4096) n = 4096;
        if (n > 0) {
            blip_read_samples(bl, abuf, n, 1);
            blip_read_samples(br, abuf + 1, n, 1);
            if (wav && frame < wav_until) { fwrite(abuf, 4, n, wav); wav_bytes += n * 4; }
        }
        if (wav && frame + 1 >= wav_until) {
            fseek(wav, 0, SEEK_SET); wav_header(wav, wav_bytes); fclose(wav); wav = NULL;
            printf("[%5d] wav done (%u bytes)\n", frame, wav_bytes);
        }
        for (int i = 0; i < nev; i++) {
            if (ev[i].frame == frame && !strcmp(ev[i].act, "SHOT")) {
                snprintf(path, sizeof path, "%s/%s.ppm", outdir, ev[i].name);
                write_ppm(path, video);
                printf("[%5d] shot %s\n", frame, ev[i].name);
            }
        }
    }
    if (wav) { fseek(wav, 0, SEEK_SET); wav_header(wav, wav_bytes); fclose(wav); }
    {
        int32_t pc = 0, cpsr = 0, sp = 0;
        core->readRegister(core, "pc", &pc); core->readRegister(core, "cpsr", &cpsr);
        core->readRegister(core, "sp", &sp);
        printf("final pc=%08x cpsr=%08x sp=%08x\n", pc, cpsr, sp);
    }
    core->deinit(core);
    return 0;
}
