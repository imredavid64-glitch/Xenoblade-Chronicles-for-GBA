@ GBA crt0 + BIOS call stubs.  Header bytes 0x04..0xBF are filled in by tools/gbafix.py.

    .section .header, "ax"
    .arm
    .global _start
_start:
    b       _reset
    .fill   188, 1, 0

    .section .text, "ax"
    .arm
    .align  2
_reset:
    mov     r0, #0x04000000
    mov     r1, #0
    str     r1, [r0, #0x208]            @ IME off
    add     r2, r0, #0x200
    strh    r1, [r2]                    @ IE = 0

    mov     r0, #0x12                   @ IRQ mode stack
    msr     cpsr_c, r0
    ldr     sp, =0x03007FA0
    mov     r0, #0x13                   @ SVC mode stack
    msr     cpsr_c, r0
    ldr     sp, =0x03007FE0
    mov     r0, #0x1F                   @ System mode (runs the game)
    msr     cpsr_c, r0
    ldr     sp, =0x03007F00

    @ cartridge timing: ROM 3/1 waits, prefetch on, SRAM 8 cycles
    ldr     r0, =0x04000204
    ldr     r1, =0x4317
    strh    r1, [r0]

    @ copy .iwram (code + data) ROM -> IWRAM
    ldr     r0, =__iwram_lma
    ldr     r1, =__iwram_start
    ldr     r2, =__iwram_end
1:  cmp     r1, r2
    ldrcc   r3, [r0], #4
    strcc   r3, [r1], #4
    bcc     1b

    @ copy .data ROM -> EWRAM
    ldr     r0, =__data_lma
    ldr     r1, =__data_start
    ldr     r2, =__data_end
2:  cmp     r1, r2
    ldrcc   r3, [r0], #4
    strcc   r3, [r1], #4
    bcc     2b

    @ zero .bss and .iwram_bss
    mov     r3, #0
    ldr     r1, =__bss_start
    ldr     r2, =__bss_end
3:  cmp     r1, r2
    strcc   r3, [r1], #4
    bcc     3b
    ldr     r1, =__iwbss_start
    ldr     r2, =__iwbss_end
4:  cmp     r1, r2
    strcc   r3, [r1], #4
    bcc     4b

    ldr     r0, =main
    bx      r0
5:  b       5b
    .pool

@ ---- BIOS wrappers (ARM state, callable from Thumb via interworking) ----
    .global bios_vblank_wait
    .type   bios_vblank_wait, %function
bios_vblank_wait:
    mov     r0, #1                      @ discard old flags
    mov     r1, #1                      @ wait for VBlank
    swi     0x050000
    bx      lr

    .global bios_lz77_wram
    .type   bios_lz77_wram, %function
bios_lz77_wram:
    swi     0x110000
    bx      lr

    .global bios_lz77_vram
    .type   bios_lz77_vram, %function
bios_lz77_vram:
    swi     0x120000
    bx      lr

    .global bios_cpuset32
    .type   bios_cpuset32, %function
bios_cpuset32:                          @ r0 src, r1 dst, r2 words
    mov     r2, r2, lsl #11
    mov     r2, r2, lsr #11             @ count in bits 0-20
    orr     r2, r2, #0x04000000         @ 32-bit copy
    swi     0x0B0000
    bx      lr

    .global bios_cpufill32
    .type   bios_cpufill32, %function
bios_cpufill32:                         @ r0 &value, r1 dst, r2 words
    mov     r2, r2, lsl #11
    mov     r2, r2, lsr #11
    orr     r2, r2, #0x05000000         @ fill + 32-bit
    swi     0x0B0000
    bx      lr

    .global bios_div
    .type   bios_div, %function
bios_div:
    swi     0x060000
    bx      lr

    .global bios_mod
    .type   bios_mod, %function
bios_mod:
    swi     0x060000
    mov     r0, r1
    bx      lr

    .global bios_sqrt
    .type   bios_sqrt, %function
bios_sqrt:
    swi     0x080000
    bx      lr

    .global bios_soft_reset
    .type   bios_soft_reset, %function
bios_soft_reset:
    mov     r0, #0
    swi     0x000000
    bx      lr
