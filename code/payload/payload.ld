/* payload.ld - minimal freestanding link for the capture-path skeleton (GX9 / MC282).
 *
 * This is a generic freestanding layout for an offline/sim build. The REAL load address and the loader ABI are
 * part of the private loader mechanism and are NOT here; pick any base that does not overlap your test harness.
 * Change BASE to wherever your own loader places a payload when you move from sim to hardware.
 */
ENTRY(nova_candidate_entry)

BASE = 0x04758000;   /* placeholder base for an offline build - not the production load address */

SECTIONS
{
  . = BASE;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
  _end = .;

  /DISCARD/ : { *(.ARM.exidx*) *(.comment) *(.note*) }
}
