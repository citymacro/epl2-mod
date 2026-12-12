/* Bounded GUI-task diagnostics. No file I/O from IMG hooks or interrupts. */
#include <stdint.h>
extern uint8_t *e081_luma_alloc(void);
extern void e081_luma_free(uint8_t *);
extern unsigned e081_log_write(uint32_t *);
extern unsigned e081_log_exists(uint32_t *);
static volatile uint32_t *const state = (volatile uint32_t *)0xaf09b440;
#define READ(a) (*(const volatile uint32_t *)(a))

/* Native directory op 1 invokes this for any exact matching entry. Do not
 * filter attributes: a hidden/read-only file or a directory also owns a name. */
unsigned e081_log_file_found(void)
{
    state[15]=1;
    return 0x0e0a; /* OEM enumeration stop sentinel */
}

static void save_log(void)
{
    unsigned id=state[13] ? state[13] : 1;
    unsigned result=0;
    if (id>999999) { result=0xffff; goto done; }
    char name[12]="EP000000BIN";
    unsigned digits=id;
    for(int i=7;i>=2;--i) { name[i]='0'+digits%10; digits/=10; }
    uint32_t request[32];
    for(unsigned i=0;i<32;++i) request[i]=0;
    request[2]=0xffffffff;
    request[4]=(uintptr_t)name;
    request[12]=(uintptr_t)e081_log_file_found;
    state[3]=1; state[15]=0;
    result=e081_log_exists(request);
    if(state[15]) {
        state[13]=id+1;
        state[3]=0; /* one directory lookup per GUI callback; no busy scan */
        return;
    }
    if(result) goto done; /* errors never grant permission to overwrite */
    volatile uint32_t *b=(volatile uint32_t *)((state[0]+511)&~511u);
    b[7]=id;
    for(unsigned i=0;i<32;++i) request[i]=0;
    request[2]=0xffffffff;
    request[4]=(uintptr_t)name;
    request[5]=(uintptr_t)b;
    request[6]=8; request[7]=4096;
    result=e081_log_write(request);
done:
    e081_luma_free((uint8_t *)state[0]);
    state[0]=0;
    state[3]=result ? (0x80010000 | (result & 0xffff)) : 2;
}

/* Shared bounded allocation, owned and freed by the numbered logger. */
volatile uint8_t *e081_log_buffer(unsigned create)
{
    if (state[3] || state[2]>=4) return 0;
    if (!state[0] && !create) return 0;
    if (!state[0]) {
        uint8_t *raw = e081_luma_alloc();
        if (!raw) { state[12]=0; state[3]=0x80000001; return 0; }
        uintptr_t a = (uintptr_t)raw;
        if (a < 0xa0000000 || a > 0xafffc000) {
            e081_luma_free(raw); state[12]=0; state[3]=0x80000002; return 0;
        }
        state[0]=a;
        volatile uint32_t *b=(volatile uint32_t *)((a+511)&~511u);
        for (unsigned i=0;i<1024;++i) b[i]=0;
        b[0]=0x324c5045; b[1]=0x31474f4c; /* EPL2LOG1 */
        b[2]=1; b[3]=4096; b[5]=96; b[6]=512;
        state[12]=1; /* enable the four lightweight entry observers */
    }
    return (volatile uint8_t *)((state[0]+511)&~511u);
}

void e081_log_sample(unsigned stage)
{
    if (state[3]) return; /* one attempt per boot, including failures */
    if (state[2]==4) { save_log(); return; }
    if (!e081_log_buffer(1)) return;
    unsigned tick=state[1]++;
    volatile uint32_t *b=(volatile uint32_t *)((state[0]+511)&~511u);
    unsigned count=state[2];
    volatile uint32_t *r=b+128+count*24;
    r[0]=tick; r[1]=stage; r[2]=READ(0x6041a0a0);
    r[3]=READ(0x603a5f8c); r[4]=READ(0x603a5e40);
    r[5]=READ(0x603a5e3c); r[6]=READ(0x603a671c);
    r[7]=READ(0xaf18f4e0);
    for(unsigned i=0;i<4;++i) {
        r[8+i]=READ(0xaf18f4d0+4*i);
        r[12+i]=READ(0xaf18f4f0+4*i);
        r[16+i]=state[4+i];
    }
    r[20]=state[8]; r[21]=state[9]; r[22]=state[10];
    r[23]=READ(0x9ce004ec);
#ifdef GEOMETRY_LOG
    /* Reserved header extension; old 96-byte state records stay unchanged.
     * Read RAM shadows only, including when display clocks are stopped. */
    b[8]=0x314f4547; b[9]=1; b[10]=64; b[11]=96; /* GEO1 */
    volatile uint32_t *g=b+16+count*24;
    g[0]=*(const volatile uint8_t *)0x604727c0;
    g[1]=*(const volatile uint8_t *)0x604727c1;
    g[2]=*(const volatile uint8_t *)0x6041e8e7;
    g[3]=*(const volatile uint8_t *)0x6041c2ae;
    g[4]=READ(0x6041a0f4); g[5]=READ(0x6041a0f8); g[6]=READ(0x6041a0fc);
    g[7]=READ(0x6041a154); g[8]=READ(0x6041a158); g[9]=READ(0x6041a15c);
    g[10]=READ(0x6041a160); g[11]=READ(0x6041a164);
    g[12]=READ(0x6041a130); g[13]=READ(0x6041a134); g[14]=READ(0x6041a138);
    g[15]=READ(0x6041a1c4); g[16]=READ(0x6041a1c8); g[17]=READ(0x6041a1cc);
    g[18]=READ(0x6041a1d0); g[19]=READ(0x6041a1d4);
    g[20]=READ(0x6041a17c); g[21]=READ(0x6041a180); g[22]=READ(0x6041a188);
    g[23]=*(const volatile uint16_t *)0x6045b1ac;
#endif
#ifdef SAMPLE_LOG
    b[12]=0x31504d53; b[13]=1024; b[14]=80; b[15]=4; /* SMP1 */
    volatile uint32_t *s=b+256+count*20;
    s[0]=READ(0xaf09b4c0);
    if(s[0]) for(unsigned i=0;i<16;++i) s[1+i]=READ(0xaf09b480+4*i);
#endif
    state[2]=++count;
    b[4]=count;
    if (count < 4) return;
    state[12]=0;
    save_log();
}
