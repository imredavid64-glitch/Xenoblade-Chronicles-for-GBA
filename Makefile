# Xenoblade GBA - build.  Works from Git Bash with GNU make.
#   make            build xenoblade.gba (regenerates assets first)
#   make rom        build without regenerating assets
#   make assets     run all asset generators (art, music) -> src/gen/
#   make size       print ROM / RAM usage
#   make test       build with the scripted autopilot ROM (see tools/test)
#   make clean

TOOLCHAIN ?= $(CURDIR)/arm-toolchain-full/arm-gnu-toolchain-13.3.rel1-mingw-w64-i686-arm-none-eabi
BIN := $(TOOLCHAIN)/bin
CC  := $(BIN)/arm-none-eabi-gcc.exe
AS  := $(BIN)/arm-none-eabi-gcc.exe
LD  := $(BIN)/arm-none-eabi-ld.exe
OBJCOPY := $(BIN)/arm-none-eabi-objcopy.exe
SIZE := $(BIN)/arm-none-eabi-size.exe
NM := $(BIN)/arm-none-eabi-nm.exe

PYTHON ?= $(firstword $(wildcard C:/Users/david/AppData/Local/Python/pythoncore-3.14-64/python.exe) python)
TARGET := xenoblade
BUILD  := build
SRC_DIRS := src/engine src/game src/gen

C_SRC := $(foreach d,$(SRC_DIRS),$(wildcard $(d)/*.c))
S_SRC := $(wildcard src/engine/*.s)
OBJ   := $(patsubst %.c,$(BUILD)/%.o,$(C_SRC)) $(patsubst %.s,$(BUILD)/%.o,$(S_SRC))
DEP   := $(OBJ:.o=.d)

ARCH   := -mcpu=arm7tdmi -mthumb -mthumb-interwork
CFLAGS := $(ARCH) -O2 -Wall -Wextra -Wno-unused-parameter -fno-strict-aliasing \
          -ffreestanding -fno-tree-loop-distribute-patterns -fno-builtin-memcpy -fno-builtin-memset \
          -fomit-frame-pointer -MMD -MP \
          -Isrc/engine -Isrc/game -Isrc/gen $(EXTRA_CFLAGS)
ASFLAGS := -mcpu=arm7tdmi -mthumb-interwork -x assembler-with-cpp
LDFLAGS := -nostdlib -Tsrc/engine/linker.ld -Wl,-Map=$(BUILD)/$(TARGET).map

.PHONY: all rom assets clean size test run

all: assets rom

rom: $(TARGET).gba

assets:
	$(PYTHON) tools/build_assets.py

$(TARGET).elf: $(OBJ)
	$(LD) -nostdlib -Tsrc/engine/linker.ld -Map=$(BUILD)/$(TARGET).map -o $@ $^

$(TARGET).gba: $(TARGET).elf
	$(OBJCOPY) -O binary $< $@
	$(PYTHON) tools/gbafix.py $@ --title XENOBLADEGBA --code AXBE

$(BUILD)/%.o: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD)/%.o: %.s
	@mkdir -p $(dir $@)
	$(AS) $(ASFLAGS) -mcpu=arm7tdmi -c $< -o $@

size: $(TARGET).elf
	@$(SIZE) -A $(TARGET).elf | grep -E "^\.(text|iwram|iwram_bss|data|bss)"
	@$(PYTHON) tools/memreport.py $(BUILD)/$(TARGET).map $(TARGET).gba

# Autopilot test ROM: input is scripted in src/game/autotest.c (see tools/test/README)
test:
	$(MAKE) clean-obj
	$(MAKE) rom EXTRA_CFLAGS="-DAUTOTEST $(AUTOTEST_FLAGS)"

clean-obj:
	@rm -rf $(BUILD)/src

clean:
	@rm -rf $(BUILD) $(TARGET).elf $(TARGET).gba

-include $(DEP)
