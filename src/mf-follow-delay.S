# Choose the cooldown on the OEM status-notification path, including MF zoom.
# Preserve D0 and the OEM pending flag/timer callback.
.text
.global follow_notification_delay
follow_notification_delay:
    .ifdef active_refresh_ms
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
    mov active_refresh_ms,d1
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
