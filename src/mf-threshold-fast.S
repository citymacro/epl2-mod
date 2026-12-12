/* Five-tap luma filter: top, middle, bottom, hits, threshold. Width 160.
 * Read each source byte once. No MMIO, allocation or native service call. */
.text
.global _e081_threshold_fast
_e081_threshold_fast:
    movm [d2,d3,a2,a3],(sp)
    add -16,sp
    mov d0,a0
    mov d1,a1
    mov (44,sp),a2
    mov (48,sp),a3
    mov (52,sp),d0
    mov d0,(4,sp)
    mov a3,d0
    add 159,d0
    mov d0,(8,sp)
    clr d0
    movbu d0,(a3)
    movbu d0,(159,a3)
    inc a0
    inc a2
    inc a3
filter_point:
    movbu (a1),d0
    movbu (2,a1),d1
    mov d0,d2
    add d1,d2
    sub d0,d1
    cmp 0,d1
    bge gx_positive
    not d1
    inc d1
gx_positive:
    mov d1,d3
    movbu (a0),d0
    movbu (a2),d1
    add d0,d2
    add d1,d2
    sub d0,d1
    cmp 0,d1
    bge gy_positive
    not d1
    inc d1
gy_positive:
    add d1,d3
    cmp 8,d3
    blt no_hit
    movbu (1,a1),d0
    asl2 d0
    sub d2,d0
    cmp 0,d0
    bge laplace_positive
    not d0
    inc d0
laplace_positive:
    mov (4,sp),d1
    cmp d1,d0
    bcs no_hit
    mov 1,d0
    bra store_hit
no_hit:
    clr d0
store_hit:
    movbu d0,(a3)
    inc a0
    inc a1
    inc a2
    inc a3
    mov (8,sp),d0
    cmp d0,a3
    bne filter_point
    ret [d2,d3,a2,a3],32

.ifdef usability
/* Same eight-neighbour >=2 predicate, on binary threshold rows. Keep source
 * rows intact: future rows still need the unfiltered neighbour masks. */
.global _e081_support_fast
_e081_support_fast:
    movm [d2,d3,a2,a3],(sp)
    mov d0,a0
    mov d1,a1
    mov (28,sp),a2
    mov (32,sp),a3
    clr d0
    movbu d0,(a3)
    movbu d0,(159,a3)
    inc a3
    mov 158,d3
support_point:
    movbu (1,a1),d0
    cmp 0,d0
    beq support_store
    movbu (a0),d0
    movbu (1,a0),d1
    add d1,d0
    movbu (2,a0),d1
    add d1,d0
    movbu (a1),d1
    add d1,d0
    movbu (2,a1),d1
    add d1,d0
    movbu (a2),d1
    add d1,d0
    movbu (1,a2),d1
    add d1,d0
    movbu (2,a2),d1
    add d1,d0
    cmp 2,d0
    bcs support_none
    mov 1,d0
    bra support_store
support_none:
    clr d0
support_store:
    movbu d0,(a3)
    inc a0
    inc a1
    inc a2
    inc a3
    add -1,d3
    bne support_point
    ret [d2,d3,a2,a3],16
.endif
