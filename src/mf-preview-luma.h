/* E081 preview banks: two luma bytes then Cb/Cr. Confirmed by OEM black
 * fill 0x80800b0b and camera EP000010..12 raw words [11,11,128,128]. */
static inline unsigned preview_luma_offset(unsigned x)
{
#ifdef YC422_LUMA
    return 2*x-(x & 1u); /* 4*(x/2) + x%2 */
#else
    /* Historical sampling, retained only to reproduce old candidates. */
    return 2*x+2;
#endif
}
