/* Native menu label dispatcher and GUI-only PRM reader.
 * Private Chinese resource uses the stock viewport path followed by bitmap
 * op 25; OEM text IDs retain their displaced instructions. */
    .section .menu_entry,"ax"
    .global menu_widget
menu_widget:
    movhu (18,a0),d1
    cmp 0x6a54,d1
    beq ascii_label
    .ifdef super_test
    cmp 0x6a52,d1
    beq diagnostic_field
    .endif
    /* Exactly the displaced five bytes of the prior selection widget. */
    movm [d2,d3,a2,a3],(sp)
    add -16,sp
    jmp selection_continue
    .ifdef super_test
diagnostic_field:
    movm [d2,d3,a2,a3],(sp)
    add -16,sp
    mov (0x6041a0a0),d0
    call shooting_ready,[],0
    clr d0
    ret [d2,d3,a2,a3],32
    .endif
ascii_label:
    .ifdef chinese_label
    movm [d2,d3,a2,a3],(sp)
    add -16,sp
    mov a0,a2
    mov 0x000700ff,d1
    mov d1,(8,sp)
    mov 0x00ff00ff,d1
    mov d1,(12,sp)
    mov sp,a1
    add 8,a1
    mov a2,a0
    inc4 a0
    mov 0x6a55,d1
    call native_label_draw,[d2,d3,a2,a3],40
    clr d0
    ret [d2,d3,a2,a3],32
    .else
    movm [d2,d3,a2,a3],(sp)
    add -16,sp
    mov a0,a2
    /* Same four palette bytes as the stock firmware-version text. */
    mov 0x07ffffff,d1
    mov d1,(8,sp)
    mov sp,a1
    add 8,a1
    mov a1,(4,sp)
    mov a2,a1
    inc4 a1
    mov (20,a2),a0
    mov 57,d1
    call native_ascii,[d2,d3,a2,a3],60
    clr d0
    ret [d2,d3,a2,a3],32
    .endif

    .ifdef chinese_label
    .global menu_glyph_draw
menu_glyph_draw:
    cmp 0x6a55,d1
    beq menu_glyph_direct
    movhu (0x6045a40c),d2
    jmp native_text_draw_continue
menu_glyph_direct:
    .ifdef menu_fit
    /* OEM wrapper has converted row centre to physical coordinates on its
     * stack. Centre the immutable 50px glyph here, independent of viewport. */
    movhu (2,a0),d2
    add -25,d2
    movhu d2,(2,a0)
    .endif
    jmp native_bitmap_draw

    .global menu_glyph_lookup
menu_glyph_lookup:
    cmp 0x6a55,d0
    beq menu_glyph_found
    mov a0,d2
    movhu d2,(8,sp)
    jmp native_glyph_lookup_continue
menu_glyph_found:
    mov menu_glyph_descriptor,a0
    ret [d2,d3,a2,a3],28

    .section .rodata,"a"
    .balign 4
    .global menu_glyph_descriptor, menu_glyph_data
menu_glyph_descriptor:
    .ifdef menu_fit
    .short 172,50
    .else
    .ifdef usability
    .short 192,48
    .else
    .short 96,24
    .endif
    .endif
    /* 2D DMA reads the uncached alias of reset-loaded immutable data. */
    .long menu_glyph_data+0x40000000
    .byte 0,0,0,0
    .ifdef usability
    .set menu_glyph_data,0x6f18e200
    .else
menu_glyph_data:
    .incbin "mf-menu-zh-glyph.bin"
    .endif
    .section .menu_entry,"ax"
    .endif

    .global menu_version
menu_version:
    movbu (37,sp),d0
    movhu (a2),d1
    cmp 1,d1
    bne version_original
    .ifdef super_test
    mov 57,d0
    .else
    mov 80,d0
    .endif
version_original:
    add 68,a0
    jmp version_continue

    .section .text,"ax"
    .global _e081_peaking_setting
_e081_peaking_setting:
    add -12,sp
    mov 0x9a21,d0
    mov 0,a0
    clr d1
    call native_prm_get,[d2,d3],12
    extbu d0
    ret [],12
