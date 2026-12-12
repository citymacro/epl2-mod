/* Native menu label dispatcher and GUI-only PRM reader.
 * Private Chinese resource uses the stock viewport path followed by bitmap
 * op 25; OEM text IDs retain their displaced instructions. */
    .section .menu_entry,"ax"
    .global menu_widget
menu_widget:
    movhu (18,a0),d1
    cmp 0x6a54,d1
    beq ascii_label
    .ifdef peaking_colors
    cmp 0x6a60,d1
    bcs widget_oem
    cmp 0x6a67,d1
    bls ascii_label
widget_oem:
    .endif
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
    .ifdef peaking_colors
    movhu (18,a2),d1
    cmp 0x6a65,d1
    bne fixed_menu_label
    mov d0,d3
    call _e081_peaking_color,[],0
    mov d0,d1
    add 0x6a61,d1
    mov d3,d0
    mov sp,a1
    add 8,a1
    mov a2,a0
    inc4 a0
    bra draw_menu_label
fixed_menu_label:
    cmp 0x6a54,d1
    bne draw_menu_label
    .endif
    mov 0x6a55,d1
draw_menu_label:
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
    .ifdef peaking_colors
    beq size_list_title
    .else
    beq menu_glyph_direct
    .endif
    .ifdef peaking_colors
    cmp 0x6a60,d1
    bcs stock_glyph_draw
    beq size_list_title
    cmp 0x6a64,d1
    bls centre_one_character
    cmp 0x6a66,d1
    bcs stock_glyph_draw
    cmp 0x6a67,d1
    bhi stock_glyph_draw
    /* The template supplies each popup's logical centre. The wrapper
     * has already scaled it; the 132px title is drawn 1:1 on either panel. */
    movhu (a0),d2
    add -66,d2
    movhu d2,(a0)
small_glyph_top:
    movhu (2,a0),d2
    add -16,d2
    bra clamp_glyph_top
size_list_title:
    /* The shortest native row is 32 physical px. Use the smaller
     * bitmap there so that even the first line can stay on its axis. */
    movhu (2,a0),d2
    cmp 18,d2
    bcc menu_glyph_direct
    cmp 0x6a55,d1
    bne small_color_title
    mov 0x6a66,d1
    bra small_glyph_top
small_color_title:
    mov 0x6a67,d1
    bra small_glyph_top
centre_one_character:
    movhu (2,a0),d2
    cmp 18,d2
    bcc full_size_character
    add 7,d1
    movhu (a0),d2
    add -16,d2
    movhu d2,(a0)
    bra small_glyph_top
full_size_character:
    movhu (a0),d2
    add -18,d2
    movhu d2,(a0)
    bra menu_glyph_direct
stock_glyph_draw:
    .endif
    movhu (0x6045a40c),d2
    jmp native_text_draw_continue
menu_glyph_direct:
    .ifdef menu_fit
    /* OEM wrapper has converted row centre to physical coordinates on its
     * stack. Offset by half the physical bitmap height after scaling. */
    movhu (2,a0),d2
    .ifdef compact_label
    add -18,d2
clamp_glyph_top:
    cmp 0,d2
    bge write_glyph_top
    clr d2
write_glyph_top:
    .else
    add -25,d2
    .endif
    movhu d2,(2,a0)
    .endif
    jmp native_bitmap_draw

    .global menu_glyph_lookup
menu_glyph_lookup:
    cmp 0x6a55,d0
    beq menu_glyph_found
    .ifdef peaking_colors
    cmp 0x6a60,d0
    bcs stock_glyph_lookup
    cmp 0x6a65,d0
    beq stock_glyph_lookup
    cmp 0x6a6b,d0
    bhi stock_glyph_lookup
    sub 0x6a60,d0
    asl2 d0
    mov color_glyph_table,a0
    mov (d0,a0),a0
    ret [d2,d3,a2,a3],28
stock_glyph_lookup:
    .endif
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
    .ifdef compact_label
    .short 148,36
    .else
    .short 172,50
    .endif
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
    .ifdef peaking_colors
    .balign 4
color_glyph_table:
    .long color_title, color_red, color_yellow, color_white, color_blue
    .long 0, popup_strength, popup_color
    .long small_red, small_yellow, small_white, small_blue
    .macro color_glyph name,width,height,file
    .balign 4
\name:
    .short \width,\height
    .long 1f+0x40000000
    .long 0
1:
    .incbin "\file"
    .endm
    color_glyph color_title,148,36,mf-menu-color-title.bin
    color_glyph color_red,37,36,mf-menu-color-red.bin
    color_glyph color_yellow,37,36,mf-menu-color-yellow.bin
    color_glyph color_white,37,36,mf-menu-color-white.bin
    color_glyph color_blue,37,36,mf-menu-color-blue.bin
    color_glyph popup_strength,132,32,mf-menu-color-popup-strength.bin
    color_glyph popup_color,132,32,mf-menu-color-popup-color.bin
    color_glyph small_red,33,32,mf-menu-color-small-red.bin
    color_glyph small_yellow,33,32,mf-menu-color-small-yellow.bin
    color_glyph small_white,33,32,mf-menu-color-small-white.bin
    color_glyph small_blue,33,32,mf-menu-color-small-blue.bin
    .balign 4
color_value_record:
    .short 392,128
    .long color_value_choices,0
    .short 4,1
    .byte 0,1,0,0
color_value_choices:
    .byte 0,1,2,3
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
    .ifdef indexed_ink
    .global rectangle_ink
rectangle_ink:
    movbu (0xaf09b4f1),d1
    and 3,d1
    add 109,d1
    mov d1,(4,sp)
    clr d1
    jmp rectangle_ink_continue
    .endif
    .global _e081_peaking_setting
_e081_peaking_setting:
    add -12,sp
    mov 0x9a21,d0
    mov 0,a0
    clr d1
    call native_prm_get,[d2,d3],12
    extbu d0
    ret [],12

    .ifdef peaking_colors
    .global _e081_peaking_color
_e081_peaking_color:
    add -12,sp
    mov 0x30c1,d0
    mov 0,a0
    clr d1
    call native_prm_get,[d2,d3],12
    extbu d0
    cmp 3,d0
    bls color_ok
    clr d0
color_ok:
    ret [],12

    .global color_value_init
color_value_init:
    cmp 344,d1
    bcc values_ready
    jmp oem_value_loop
values_ready:
    /* Prepend a single node to bucket (392 & 127), after each rebuild. */
    mov 0xaf09b4d0,a2
    mov color_value_record,d0
    mov d0,(a2)
    mov 0x6045fec8,a0
    mov (a0),d0
    mov d0,(4,a2)
    mov a2,(a0)
    retf [d2,a2,a3],12
    .endif
