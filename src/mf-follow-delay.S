# Only the gated MF zoom detour reaches this notification with state == 1.
# Preserve D0 and the OEM pending flag/timer callback; other modes stay 250 ms.
.text
.global follow_notification_delay
follow_notification_delay:
    .ifdef smooth_refresh
    # This splice is reached only with D0=1. A0 and A1 are replaced by
    # the original continuation; the helper preserves the callee-saved set.
    add -12,sp
    call visibility_entry,[],0
    add 12,sp
    mov 250,d1
    cmp 0,d0
    beq smooth_ready
    movbu (0xaf09b4f0),d0
    cmp 3,d0
    beq smooth_ready
    .ifdef usability
    mov 60,d1
    .else
    mov 100,d1
    .endif
smooth_ready:
    mov 1,d0
    .else
    movbu (0x603aa3c0),d1
    cmp 1,d1
    bne ordinary_delay
    mov 150,d1
    bra delay_ready
ordinary_delay:
    mov 250,d1
delay_ready:
    .endif
    mov 0x6ee77d58,a0
    jmp follow_notification_continue
