/* E081 IMG destination normalization. Legacy builds accept base/+80;
 * aspect_banks accepts aligned destinations in the three OEM preview banks. */
    .section .text,"ax"
    /* Bank span is OEM stride 3840 * 1080, not a new readable allocation.
     * Normalize the destination only; the widget still reads whitelisted bases.
     * Unsigned subtraction also rejects below-bank and wrapped addresses. */
    .macro normalize_bank reject
    btst 1,d0
    bne \reject
    sub 0xadcf2000,d0
    cmp 0x3f4800,d0
    bcs bank0\@
    sub 0x3f4800,d0
    cmp 0x3f4800,d0
    bcs bank1\@
    sub 0x3f4800,d0
    cmp 0x3f4800,d0
    bcc \reject
    mov 0xae4db000,d0
    bra normalized\@
bank1\@:
    mov 0xae0e6800,d0
    bra normalized\@
bank0\@:
    mov 0xadcf2000,d0
normalized\@:
    .endm
    .global preview_offset_producer
preview_offset_producer:
    mov (0x603a5e40),d0
    cmp 0x1800,d0
    bne write_command
    mov (0x603a5f8c),d0
    .ifdef aspect_banks
    normalize_bank restore_command
    .else
    cmp 0xadcf2000,d0
    beq mark_bank
    cmp 0xae0e6800,d0
    beq mark_bank
    cmp 0xae4db000,d0
    beq mark_bank
    add -80,d0
    cmp 0xadcf2000,d0
    beq mark_bank
    cmp 0xae0e6800,d0
    beq mark_bank
    cmp 0xae4db000,d0
    bne restore_command
    .endif
mark_bank:
    mov d0,(0xaf18f4e0)
    lsr 20,d0
    and 12,d0
    mov 0xaf18f4d0,a0
    add d0,a0
    mov (a0),d0
    inc d0
    mov d0,(a0)
restore_command:
    mov 0x1800,d0
write_command:
    mov d0,(0x9b60000c)
    jmp log_resume_3

    .global preview_offset_completion
preview_offset_completion:
    mov d1,(0x603a671c)
    cmp 0x800,d1
    bne irq_done
    cmp 0x1800,d2
    bne irq_done
    mov (0x603a5f8c),d0
    .ifdef aspect_banks
    normalize_bank irq_done
    .else
    cmp 0xadcf2000,d0
    beq complete_bank
    cmp 0xae0e6800,d0
    beq complete_bank
    cmp 0xae4db000,d0
    beq complete_bank
    add -80,d0
    cmp 0xadcf2000,d0
    beq complete_bank
    cmp 0xae0e6800,d0
    beq complete_bank
    cmp 0xae4db000,d0
    bne irq_done
    .endif
complete_bank:
    .ifdef usability
    add -8,sp
    mov d0,(4,sp)
    .else
    add -4,sp
    .endif
    mov a0,(sp)
    lsr 20,d0
    and 12,d0
    mov 0xaf18f4d0,a0
    add d0,a0
    mov (a0),d0
    mov d0,(32,a0)
    .ifdef usability
    mov (4,sp),d0
    mov d0,(0xaf09b4c4)
    .endif
    mov (sp),a0
    .ifdef usability
    add 8,sp
    .else
    add 4,sp
    .endif
irq_done:
    jmp preview_irq_continue
