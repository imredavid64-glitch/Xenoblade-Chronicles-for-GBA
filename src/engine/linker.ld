/* Linker script.
 *   ROM   0x08000000  code, rodata, all compressed assets (up to 32 MB)
 *   IWRAM 0x03000000  32 KB, fast 32-bit bus: hot code (.iwram) + hot data (.iwram_data); stack at the top
 *   EWRAM 0x02000000  256 KB, 16-bit bus: .data / .bss / big buffers
 */
OUTPUT_FORMAT("elf32-littlearm")
ENTRY(_start)

MEMORY
{
    ROM   (rx)  : ORIGIN = 0x08000000, LENGTH = 32M
    EWRAM (rwx) : ORIGIN = 0x02000000, LENGTH = 256K
    IWRAM (rwx) : ORIGIN = 0x03000000, LENGTH = 32K - 0x600   /* keep BIOS-reserved top + stacks free */
}

SECTIONS
{
    .text : {
        KEEP(*(.header))
        *(.text .text.*)
        *(.glue_7t) *(.glue_7)
        *(.rodata .rodata.*)
        . = ALIGN(4);
    } > ROM

    .iwram : {
        __iwram_start = .;
        *(.iwram .iwram.*)
        *(.iwram_data .iwram_data.*)
        . = ALIGN(4);
        __iwram_end = .;
    } > IWRAM AT> ROM
    __iwram_lma = LOADADDR(.iwram);

    .iwram_bss (NOLOAD) : {
        __iwbss_start = .;
        *(.iwram_bss .iwram_bss.*)
        . = ALIGN(4);
        __iwbss_end = .;
    } > IWRAM

    .data : {
        __data_start = .;
        *(.data .data.*)
        . = ALIGN(4);
        __data_end = .;
    } > EWRAM AT> ROM
    __data_lma = LOADADDR(.data);

    .bss (NOLOAD) : {
        __bss_start = .;
        *(.bss .bss.*)
        *(.ewram_bss .ewram_bss.*)
        *(COMMON)
        . = ALIGN(4);
        __bss_end = .;
    } > EWRAM

    /DISCARD/ : { *(.ARM.exidx*) *(.ARM.attributes) *(.comment) *(.note*) *(.eh_frame*) }
}
