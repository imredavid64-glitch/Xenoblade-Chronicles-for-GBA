/* Extension save area: fan-out to each subsystem.  Each xs_* lives in its owner's file. */
#include "save.h"

void xsave_pack(u8 *x)
{
    for (int i = 0; i < SAVE_XBLOB; i++) x[i] = 0;
    xs_party(x + XS_PARTY_OFF, XS_PACK);
    xs_world(x + XS_WORLD_OFF, XS_PACK);
    xs_prog(x + XS_PROG_OFF, XS_PACK);
}

void xsave_unpack(const u8 *x)
{
    xs_party((u8 *)x + XS_PARTY_OFF, XS_UNPACK);
    xs_world((u8 *)x + XS_WORLD_OFF, XS_UNPACK);
    xs_prog((u8 *)x + XS_PROG_OFF, XS_UNPACK);
}

void xsave_reset(int mode)
{
    xs_party(0, mode);
    xs_world(0, mode);
    xs_prog(0, mode);
}
