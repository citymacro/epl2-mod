/* Observers are in reset-loaded padding. Before GUI recording starts they
 * touch only the initialized early log state, never the late overlay state. */
    .section .text,"ax"
    .macro observe name, index, resume
    .global \name
\name:
    add -4,sp
    mov a0,(sp)
    mov (0xaf09b470),d0
    cmp 0,d0
    beq 1f
    mov 0xaf09b450+4*\index,a0
    mov (a0),d0
    inc d0
    mov d0,(a0)
    mov \index+1,d0
    mov d0,(0xaf09b460)
    mov (0x603a5e40),d0
    mov d0,(0xaf09b464)
    mov (0x603a5f8c),d0
    mov d0,(0xaf09b468)
1:
    mov (sp),a0
    add 4,sp
    .if \index == 3
    jmp log_original_producer
    .else
    mov (0x603a5e40),d0
    mov d0,(0x9b60000c)
    jmp \resume
    .endif
    .endm
    observe log_start_0,0,log_resume_0
    observe log_start_1,1,log_resume_1
    observe log_start_2,2,log_resume_2
    observe log_start_3,3,log_resume_3

    .global _e081_log_write
_e081_log_write:
    add -4,sp
    mov d0,a0
    movhu (0x6edf7c96),d0
    exth d0
    mov 0x71,d1
    call log_native_rpc,[d2,d3],12
    ret [],4

    .global _e081_log_exists
_e081_log_exists:
    add -4,sp
    mov d0,a0
    movhu (0x6edf7c96),d0
    exth d0
    mov 0x62,d1
    call log_native_rpc,[d2,d3],12
    ret [],4
