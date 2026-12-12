#!/usr/bin/env bash
# build.sh - compile the capture-path skeleton into a freestanding ARMv7 .bin (GX9 / MC282).
#
# Needs an ARM bare-metal toolchain: arm-none-eabi-gcc + arm-none-eabi-objcopy (or an LLVM equivalent).
# This builds the EMPTY skeleton so you can confirm your toolchain works before you write any patch. It does
# not produce a working NOVAX9 payload (the film engine and the loader are not here, by design - safety).
set -euo pipefail

# Run from this script's own directory, so it works no matter where it is called from.
cd "$(dirname "$0")"

CC="${CC:-arm-none-eabi-gcc}"
OBJCOPY="${OBJCOPY:-arm-none-eabi-objcopy}"
OUT="${OUT:-out}"
mkdir -p "$OUT"

CFLAGS=(
  -mcpu=cortex-a7 -mthumb
  -ffreestanding -nostdlib -fno-builtin
  -fno-stack-protector -fomit-frame-pointer
  -O2 -Wall -Wextra -Werror
  -ffunction-sections -fdata-sections
)

echo "[build] $CC $(${CC} -dumpversion 2>/dev/null || echo '?')"
"$CC" "${CFLAGS[@]}" -T payload.ld -Wl,--gc-sections \
      hook_skeleton.c -o "$OUT/skeleton.elf"
"$OBJCOPY" -O binary "$OUT/skeleton.elf" "$OUT/skeleton.bin"

echo "[build] wrote $OUT/skeleton.elf and $OUT/skeleton.bin"
echo "[build] next: edit payload/hook_skeleton.c, then verify offline with  python3 emu/sim_check.py"
