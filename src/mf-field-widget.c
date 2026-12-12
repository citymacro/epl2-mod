/* Native MF layout renderer. Each threshold row is sampled from the selected
 * preview bank into a compact luma grid; YC422_LUMA selects the verified
 * [Y0,Y1,Cb,Cr] format rather than the historical interleaved assumption. */
#include <stdint.h>
#include "mf-preview-luma.h"
#ifdef RATE_LOG
#include "mf-rate-log.h"
#endif

#ifdef RESPONSIVE_FIELD
enum { analysis_scale = 2 };
#else
enum { analysis_scale = 1 };
#endif
enum { width = 320/analysis_scale, height = 240/analysis_scale, pitch = 3840, cap = 8192 };
extern void e081_field_rectangle(uint16_t *bounds);

#ifdef PEAKING_MENU
/* Native PRM 0x9a21: 0 HIGH (factory/default), 1 NORMAL, 2 LOW, 3 OFF.
 * Read it only in the GUI task; the display/IMG interrupt reads this cached
 * byte, never the PRM service. The byte starts at zero in the loaded image. */
extern unsigned e081_peaking_setting(void);
static volatile uint8_t *const peaking_setting = (volatile uint8_t *)0xaf09b4f0;
#ifdef PEAKING_COLORS
extern unsigned e081_peaking_color(void);
static volatile uint8_t *const peaking_color = (volatile uint8_t *)0xaf09b4f1;
#ifdef INDEXED_INK
/* Native 7:6:6 quantization of the four ROM colours (6ef3cb18..84). */
static const uint32_t indexed_inks[] = {0x0ffc544c,0x0f9400e0,0x0f8080fe,0x0f68fc1c};
#else
static volatile uint32_t *const owned_ink = (volatile uint32_t *)0xaf09b4cc;
/* VSC palette word: opacity, Cr, Cb, Y. Index zero matches the factory
 * witness entry, including its exact chroma. */
static const uint32_t contour_inks[] = {0x0ffc544c, 0x0f9500e2, 0x0f8080ff, 0x0f6bff1d};
#endif
#endif
#define THRESHOLD_PARAMETER , unsigned threshold
#define THRESHOLD_ARGUMENT , threshold
#else
#define THRESHOLD_PARAMETER
#define THRESHOLD_ARGUMENT
#endif

#ifdef VF3_VIEW
enum { finder_output = 4 };
#define PANEL_PARAMETER , unsigned finder
#define PANEL_ARGUMENT , (mode & finder_output)
#else
#define PANEL_PARAMETER
#define PANEL_ARGUMENT
#endif

#ifdef SINGLE_FRAME
enum { spacing = 1, block_rows = analysis_scale == 2 ? 60 : 48, block_count = height / block_rows };
typedef uint8_t *const *field_source;
extern uint8_t *e081_luma_alloc(void);
extern void e081_luma_free(uint8_t *block);
#ifdef PIXEL_LOG
extern unsigned e081_diag_begin(field_source, const uint8_t *, unsigned, unsigned);
extern void e081_diag_row(unsigned, const uint8_t *, const uint8_t *, const uint8_t *, const uint8_t *);
extern void e081_diag_rect(const uint16_t *);
extern void e081_diag_end(void);
#define DIAG_PARAMETER , unsigned diagnostic
#define DIAG_ARGUMENT , diagnostic
#else
#define DIAG_PARAMETER
#define DIAG_ARGUMENT
#endif
#ifdef TRACK_PREVIEW_WRITES
/* The producer records each preview write before starting IMG. Its state
 * lives in the uncached RAM copy of this widget's own layout resource.
 * These three bank addresses have distinct values in bits 23:22. */
static volatile uint32_t *const versions = (volatile uint32_t *)0xaf18f4d0;
#ifndef ASPECT_BANKS
static volatile uint32_t *const last_destination = (volatile uint32_t *)0xaf18f4e0;
#endif
#endif

#ifdef FRESH_RELEASE
/* The GUI task publishes the generation it sampled only after queuing the
 * full contour. A preview or GUI submission during a pause invalidates it. */
struct overlay_generation { uint32_t paused, drawn, mode; };
static volatile struct overlay_generation *const overlay =
    (volatile struct overlay_generation *)0xaf18f4e4;

static __attribute__((section(".visibility"),noinline)) unsigned visible_mode(void)
{
    uintptr_t address = *(const volatile uint32_t *)0x603aaa40;
#ifdef ASSIST_GATE
    if (address < 0x60000000 || address > 0x6ffffff1) return 0;
#else
    if (address < 0x60000000 || address > 0x6ffffff8) return 0;
#endif
    const volatile uint8_t *focus = (const volatile uint8_t *)address;
#ifdef ASSIST_GATE
    if (focus[14] != 1 || *(const volatile uint32_t *)0x604621f0 != 0) return 0;
#endif
#ifdef CAPTURE_GATE
    /* E081 APP_TRIG_STATE names at 0x6f09a57c. The second-stage request,
     * self-timer, picture and end states can outlive physical S1. The two
     * native MF Assist wait states (4 and 13) still use the body's assist. */
    uint32_t take_state = *(const volatile uint32_t *)0x60462174;
#ifdef RELEASE_VIEW
    /* A plain half-press release also passes END_WAIT and END. Both need
     * the normal live-view/recview gate even when no shot was taken. */
    if ((take_state >= 5 && take_state <= 10) || take_state >= 16) return 0;
#else
    if ((take_state >= 5 && take_state <= 10) || take_state >= 14) return 0;
#endif
#endif
    if (focus[7]) return 0;
#ifdef INTERACTION_FIX
    /* Owner-selected behavior: hide on S1 in both MF and S-AF+MF, even
     * while magnified. The input hook clears both palettes and invalidates
     * the old generation; release requires a newly completed GUI contour. */
    if (!(*(const volatile uint32_t *)0x9ce004ec & 16)) return 0;
#endif
#ifdef VF3_VIEW
    unsigned panel = 0;
    if (*(const volatile uint8_t *)0x6041e8e7 == 3) {
        if (*(const volatile uint16_t *)0x6041e9da != 514 ||
            (*(const volatile uint32_t *)0x6041a1c4 & 16)) return 0;
        panel = finder_output;
    }
#ifdef USABILITY
    /* Read the OEM still magnifier state, including button-initiated zoom.
     * No lens event is required; all live/movie/capture gates above remain. */
    unsigned zoom = *(const volatile uint8_t *)0x603aa3c0 == 1;
    if (focus[5]==1 && focus[6]==0)
        return (zoom || (*(const volatile uint32_t *)0x9ce004ec & 16)) ? (panel | 1) : 0;
    if (focus[5]==0 && focus[6]==1 &&
        (zoom || *(const volatile uint16_t *)0x6045b1ac==2))
#else
    if (focus[5]==1 && focus[6]==0)
        return (*(const volatile uint32_t *)0x9ce004ec & 16) ? (panel | 1) : 0;
    if (focus[5]==0 && focus[6]==1 && *(const volatile uint16_t *)0x6045b1ac==2)
#endif
        return panel | 2;
#else
    if (focus[5]==1 && focus[6]==0)
        return !!(*(const volatile uint32_t *)0x9ce004ec & 16);
    if (focus[5]==0 && focus[6]==1 && *(const volatile uint16_t *)0x6045b1ac==2)
        return 2;
#endif
    return 0;
}

__attribute__((section(".visibility"))) void e081_publish_ink(unsigned gui)
{
#ifdef DISPLAY_POWER_GUARD
    /* OEM VSC-ready byte: 6ef36193 sets it after clock/display setup;
     * 6ef364e6 clears it before 6ef30869 disables the VSC clocks.
     * Check RAM before either palette bank, including input-queue calls.
     * Invalidate the old contour so wake-up needs a fresh GUI generation. */
    if (*(const volatile uint8_t *)0x6041c2ae != 1) {
        ++overlay->paused;
        return;
    }
#endif
    volatile uint32_t *const ink = (volatile uint32_t *)0x9be005b4;
    unsigned mode = visible_mode();
#ifdef PEAKING_MENU
    if (*peaking_setting == 3) mode = 0;
#endif
    if (!mode) ++overlay->paused;
#ifdef INDEXED_INK
    unsigned fresh = mode && overlay->mode == mode && overlay->drawn == overlay->paused;
    if (fresh && !gui) return;
#ifdef RATE_LOG
    uint32_t serial = rate_state->serial;
    if (fresh && (serial & 1) && rate_state->submitted_serial != serial) {
        rate_state->submitted_serial = serial;
        ++rate_state->submissions;
    }
#endif
    /* The native writer loads banks 3 and 4 from independent RAM shadows
     * (6ef33048..62). Either can hold another palette. Use each source's
     * red marker and native packed words, even on write-only MMIO readback. */
    const volatile uint32_t *const source = (const volatile uint32_t *)(0x6041a360+109*4);
    unsigned selected = *peaking_color & 3u;
    for (unsigned bank=0; bank<2; ++bank) {
        const volatile uint32_t *native = source+bank*256;
        if ((native[0] & 0x0ffcfcfe) != indexed_inks[0]) continue;
        for (unsigned i=0; i<4; ++i) {
            uint32_t word = native[i];
            if ((word & 0x0ffcfcfe) != indexed_inks[i]) continue;
            if (!fresh || i != selected) word &= ~0x0f000000u;
            ink[128*bank+i] = word;
        }
    }
#else
    uint32_t a = ink[0], b = ink[128];
    const uint32_t clear = 0x00fc544c, red = 0x0ffc544c;
#ifdef PEAKING_COLORS
    if (a != b || (a != clear && a != red && (!*owned_ink || a != *owned_ink))) return;
#else
    if (a != b || (a != clear && a != red)) return;
#endif
    if (!mode || overlay->mode != mode || overlay->drawn != overlay->paused)
        a = clear;
    else if (gui)
#ifdef PEAKING_COLORS
        a = contour_inks[*peaking_color & 3u];
#else
        a = red;
#endif
    else return;
#ifdef PEAKING_COLORS
    *owned_ink = a;
#endif
    ink[0] = a;
    ink[128] = a;
#endif
}
#endif

#ifdef CAMERA_FIELD
/* True device logs EP000005/6: DMA6 and GUI11 have equal windows,
 * 480 rows, 720/640 columns, both scalers disabled. Sample the whole canvas
 * including aspect borders; do not add the IMG crop offset a second time.
 * Other configurations retain their previously validated projection. */
static unsigned canvas_width(void)
{
    const volatile uint32_t *v=(const volatile uint32_t *)0x6041a000;
    unsigned w=v[0xf4/4]&0xffff;
    if ((w!=640 && w!=720) || v[0xfc/4]!=480 || v[0x138/4]!=480 ||
        v[0xf4/4]!=v[0x130/4] || v[0xf8/4]!=v[0x134/4] ||
        v[0x154/4]!=0 || v[0x1c4/4]!=0) return 0;
    return w;
}
static inline unsigned cell_x(unsigned x,unsigned canvas)
{
    return 2*analysis_scale*x+(canvas==720 ? x/2 : 0);
}
#endif

static __attribute__((section(".snapshot"),noinline))
void copy_luma(uint8_t **blocks, const uint8_t *preview PANEL_PARAMETER)
{
#ifdef CAMERA_FIELD
    unsigned canvas=canvas_width();
#endif
    for (unsigned y = 0; y < height; ++y) {
#ifdef VF3_VIEW
        unsigned row = (4096*analysis_scale*y+2048)/2252;
        if (finder) row = 2*analysis_scale*y;
#ifdef CAMERA_FIELD
        if (canvas) row=2*analysis_scale*y;
#endif
        const uint8_t *src = preview + row*pitch;
#else
        const uint8_t *src = preview + ((4096*y+2048)/2252)*pitch;
#endif
        uint8_t *dst = blocks[y/block_rows] + (y%block_rows)*width;
#ifdef FOLLOW_FIELD
        /* Four scattered YY samples, one aligned uncached store. The 720
         * canvas advances 18 pixels per group: byte offsets 0,8,17,25.
         * The 640/legacy grid advances 16 pixels: 0,8,16,24. */
        unsigned extra=canvas==720;
        unsigned stride=32+4*extra;
        for(unsigned x=0; x<width; x+=4,src+=stride) {
            uint32_t word=(uint32_t)src[0] | ((uint32_t)src[8]<<8) |
                ((uint32_t)src[16+extra]<<16) | ((uint32_t)src[24+extra]<<24);
            __builtin_memcpy(__builtin_assume_aligned(dst+x,4),&word,4);
        }
#else
        for (unsigned x = 0; x < width; x += 8) {
#ifndef PIXEL_LOG
            #pragma GCC unroll 8
#endif
            for (unsigned i = 0; i < 8; ++i)
#ifdef CAMERA_FIELD
                dst[x+i] = src[preview_luma_offset(cell_x(x+i,canvas))];
#else
                dst[x+i] = src[preview_luma_offset(2*analysis_scale*(x+i))];
#endif
        }
#endif
    }
}

static const uint8_t *sample_row(field_source blocks, unsigned y)
{
    return blocks[y/block_rows] + (y%block_rows)*width;
}
#else
enum { spacing = 4 };
typedef const uint8_t *field_source;
static const uint8_t *sample_row(field_source preview, unsigned y)
{
    return preview + ((4096 * y + 2048) / 2252) * pitch + 2;
}

#endif

/* Compact rows contain just the sampled luma. In native YUYV rows the
 * comparison also includes chroma and Y samples between analysis cells. */
#ifndef SHORT_RUNS
static int equal_rows(const uint8_t *left, const uint8_t *right)
{
    /* Native rows begin two bytes before the centre tap. Copied rows
     * begin at the tap. Both row representations have word-aligned starts. */
    const unsigned offset = spacing == 4 ? 2 : 0;
    left = __builtin_assume_aligned(left-offset,4);
    right = __builtin_assume_aligned(right-offset,4);
    #pragma GCC unroll 4
    for (unsigned i=0; i<width*spacing/4; ++i) {
        uint32_t a,b;
        __builtin_memcpy(&a,left+4*i,4);
        __builtin_memcpy(&b,right+4*i,4);
        if (a!=b) return 0;
    }
    return 1;
}

#endif

#ifdef SPARSE_FIELD
static inline uint32_t four_columns(const uint8_t *pixels)
{
    uint32_t word;
    __builtin_memcpy(&word, __builtin_assume_aligned(pixels, 4), sizeof word);
    return word;
}
#endif

#ifdef ROLLING_FILTER
extern void e081_threshold_fast(const uint8_t *,const uint8_t *,const uint8_t *,uint8_t *,unsigned);
static void load_row(uint8_t *dst, field_source preview, unsigned y)
{
    const uint8_t *src=sample_row(preview,y);
    for(unsigned x=0;x<width;x+=4) {
        uint32_t word;
        __builtin_memcpy(&word,__builtin_assume_aligned(src+x,4),4);
        __builtin_memcpy(__builtin_assume_aligned(dst+x,4),&word,4);
    }
}
#define ROW_CACHE_PARAMETER , uint8_t cache[3][width]
#define ROW_CACHE_ARGUMENT , cache
#else
#define ROW_CACHE_PARAMETER
#define ROW_CACHE_ARGUMENT
#endif

static void threshold_row(field_source preview, unsigned y, uint8_t *hits THRESHOLD_PARAMETER DIAG_PARAMETER ROW_CACHE_PARAMETER)
{
    if (y == 0 || y >= height - 1) {
        for (unsigned x = 0; x < width; ++x) hits[x] = 0;
        return;
    }
#ifdef ROLLING_FILTER
    /* Sequential rows: retain the two overlapping CPU rows and load only
     * the new bottom row. The complete version-checked snapshot stays owned. */
    load_row(cache[(y+1)%3],preview,y+1);
    const uint8_t *a=cache[(y-1)%3], *b=cache[y%3], *c=cache[(y+1)%3];
#else
    const uint8_t *a = sample_row(preview,y-1), *b = sample_row(preview,y),
                  *c = sample_row(preview,y+1);
#ifdef CACHED_FILTER_ROWS
    /* CPU-only stack rows; never create a cached alias of DMA or OEM heap.
     * Keep the completed, version-checked full snapshot as the input. */
    _Alignas(4) uint8_t local[3][width];
    const uint8_t *source[3] = {a,b,c};
    for (unsigned r=0; r<3; ++r)
        for (unsigned x=0; x<width; x+=4) {
            uint32_t word;
            __builtin_memcpy(&word,__builtin_assume_aligned(source[r]+x,4),4);
            __builtin_memcpy(local[r]+x,&word,4);
        }
    a=local[0]; b=local[1]; c=local[2];
#endif
#endif
#ifdef ROLLING_FILTER
    e081_threshold_fast(a,b,c,hits,threshold);
#else
    hits[0] = hits[width-1] = 0;
    for (unsigned x = 1; x < width-1; ++x) {
        unsigned i = spacing*x;
        int left=b[i-spacing], right=b[i+spacing], up=a[i], down=c[i];
        int laplace = 4*b[i] - left - right - up - down;
#ifdef PEAKING_MENU
        unsigned hit = laplace >= (int)threshold || laplace <= -(int)threshold;
#ifdef SHORT_RUNS
        /* Reject tiny alternating noise before joining hits. Keep the public
         * sensitivity threshold, but require a spatial brightness gradient. */
        int gx=right-left, gy=down-up;
        if(gx<0) gx=-gx;
        if(gy<0) gy=-gy;
        if(gx+gy<8) hit=0;
#endif
        hits[x]=hit;
#else
        hits[x] = laplace >= 40 || laplace <= -40;
#endif
    }
#endif
#ifdef PIXEL_LOG
    if(diagnostic) e081_diag_row(y,a,b,c,hits);
#endif
}

/* Keep vertical runs open until their endpoint is known. Adjacent columns
 * with identical endpoints become one command for the camera's GUI task. */
#ifdef SINGLE_FRAME
#ifdef PEAKING_TRACE
static __attribute__((noinline)) unsigned draw_field(field_source preview PANEL_PARAMETER DIAG_PARAMETER)
#else
static __attribute__((noinline)) void draw_field(field_source preview PANEL_PARAMETER DIAG_PARAMETER)
#endif
#else
void e081_field_widget(field_source preview)
#endif
{
#ifdef PEAKING_MENU
    unsigned setting = *peaking_setting;
#if (defined(CAMERA_FIELD) && !defined(YC422_LUMA)) || (defined(PEAKING_SUPER) && !defined(RESPONSIVE_FIELD))
    unsigned threshold = setting == 2 ? 64 : setting == 1 ? 40 : 2;
#else
    unsigned threshold = setting == 2 ? 64 : setting == 1 ? 40 : 24;
#endif
#endif
#ifndef SINGLE_FRAME
    const uintptr_t address = *(const volatile uint32_t *)0x603aaa40;
    if (address < 0x60000000 || address > 0x6ffffff8) return;
    const volatile uint8_t *focus = (const volatile uint8_t *)address;
    if (focus[7] || !((focus[5]==1 && focus[6]==0) ||
        (focus[5]==0 && focus[6]==1 && *(const volatile uint16_t *)0x6045b1ac==2))) return;
#endif
#ifdef SPARSE_FIELD
    _Alignas(4)
#endif
    uint8_t rows[3][width], open[width];
#ifdef USABILITY
    uint8_t supported[width];
    extern void e081_support_fast(const uint8_t *,const uint8_t *,const uint8_t *,uint8_t *);
#endif
#ifdef ROLLING_FILTER
    _Alignas(4) uint8_t cache[3][width];
    load_row(cache[0],preview,0);
    load_row(cache[1],preview,1);
#endif
#ifdef RESPONSIVE_FIELD
    /* 8 by 12 spatial cells, at most four OEM rectangle submissions each.
     * No top-to-bottom global point quota: noise cannot starve the bottom.
     * Cap GUI service calls (384), rather than just accepted edge pixels. */
    uint8_t budget[12][8];
    for (unsigned by=0; by<12; ++by)
        for (unsigned bx=0; bx<8; ++bx) budget[by][bx]=0;
#endif
#ifdef CAMERA_FIELD
    unsigned canvas=canvas_width();
#endif
#ifdef FOLLOW_FIELD
    unsigned xmin=1,xmax=width-1,ymin=1,ymax=height-1;
    if(canvas==720) {
        uintptr_t dest=*(const volatile uint32_t *)0x603a5f8c;
        unsigned offset=(unsigned)(dest-(dest>=0xae4db000 ? 0xae4db000 :
                                      dest>=0xae0e6800 ? 0xae0e6800 : 0xadcf2000));
        /* Exclude two analysis cells around known crop transitions. A zero
         * offset, including magnification, keeps the full canvas. Unknown
         * destinations do not invent a crop. */
        if(offset==80) {xmin=11;xmax=149;}
        if(offset==240) {xmin=29;xmax=131;}
        if(offset==145920) {ymin=12;ymax=108;}
    }
#endif
    uint8_t *upper = rows[0], *middle = rows[1], *lower = rows[2];
    unsigned count = 0;
#ifndef SHORT_RUNS
    unsigned from = 0, until = 0;
#endif
    for (unsigned x = 0; x < width; ++x) open[x] = 0;
    threshold_row(preview,0,upper THRESHOLD_ARGUMENT DIAG_ARGUMENT ROW_CACHE_ARGUMENT);
    threshold_row(preview,1,middle THRESHOLD_ARGUMENT DIAG_ARGUMENT ROW_CACHE_ARGUMENT);
    for (unsigned y = 1; y < height; ++y) {
#ifndef SHORT_RUNS
        if (y+2 < height && y+2 > until) {
            from = until = y+2;
            const uint8_t *first = sample_row(preview,from);
            while (until+1 < height && equal_rows(first,sample_row(preview,until+1)))
                ++until;
        }
#endif
        threshold_row(preview,y+1,lower THRESHOLD_ARGUMENT DIAG_ARGUMENT ROW_CACHE_ARGUMENT);
#ifdef USABILITY
        e081_support_fast(upper,middle,lower,supported);
#endif
        unsigned start = 0, top = 0;
#ifndef SHORT_RUNS
        unsigned before = count;
#endif
        for (unsigned x = 1; x < width; ++x) {
#ifdef SPARSE_FIELD
            // Eight empty columns cannot start or close a stroke. Finish
            // any pending horizontal rectangle before using this shortcut.
            if (!(x & 7) && !top &&
                !(four_columns(middle+x) | four_columns(middle+x+4) |
                  four_columns(open+x) | four_columns(open+x+4))) {
                x += 7;
                continue;
            }
#endif
            unsigned end = 0;
            if (middle[x] &&
#ifdef FOLLOW_FIELD
                x>=xmin && x<xmax && y>=ymin && y<ymax &&
#endif
#ifndef RESPONSIVE_FIELD
                count < cap &&
#endif
#ifdef USABILITY
                supported[x]) {
#else
                upper[x-1]+upper[x]+upper[x+1]+middle[x-1]+middle[x+1]+
                lower[x-1]+lower[x]+lower[x+1] >= 2) {
#endif
                if (!open[x]) open[x] = y;
#ifdef SHORT_RUNS
                /* A low threshold can mark entire noisy columns. Flush at
                 * two cells, then continue the contour as a separate segment.
                 * No single draw may fill a long strip of the live view. */
#ifdef USABILITY
                if (y-open[x]>=6) { end=open[x]; open[x]=y; }
#else
                if (y-open[x]>=2) { end=open[x]; open[x]=y; }
#endif
#endif
                ++count;
            } else {
                end = open[x];
                open[x] = 0;
            }
            if (end == top) continue;
            if (top) {
#ifdef RESPONSIVE_FIELD
                unsigned by = top / (height/12), bx = start / (width/8);
                if (budget[by][bx] == 4) goto next_run;
                ++budget[by][bx];
#endif
                uint16_t bounds[4];
#ifdef CAMERA_FIELD
                if (canvas) {
                    bounds[0]=cell_x(start,canvas);
                    bounds[1]=2*analysis_scale*top;
                    bounds[2]=cell_x(x,canvas)-bounds[0];
                    bounds[3]=2*analysis_scale*(y-top);
                } else
#endif
                {
#ifdef VF3_VIEW
                unsigned gui_top, gui_end;
                if (finder) {
                    gui_top = 2*analysis_scale*top;
                    gui_end = 2*analysis_scale*y;
                } else {
                    unsigned first = (analysis_scale*top*4096 + 2251) / 2252;
                    unsigned last = (analysis_scale*y*4096 - 1) / 2252;
                    gui_top = first*4508 / 4096;
                    gui_end = last*4508/4096 + 1;
                }
                uint16_t legacy[4] = {2*analysis_scale*start, gui_top, 2*analysis_scale*(x-start),
                                      gui_end - gui_top};
#else
                unsigned first = (top*4096 + 2251) / 2252;
                unsigned last = (y*4096 - 1) / 2252;
                unsigned gui_top = first*4508 / 4096;
                uint16_t legacy[4] = {2*start, gui_top, 2*(x-start),
                                      last*4508/4096 + 1 - gui_top};
#endif
                    for(unsigned i=0;i<4;++i)bounds[i]=legacy[i];
                }
#ifdef PIXEL_LOG
                if(diagnostic) e081_diag_rect(bounds);
#endif
                e081_field_rectangle(bounds);
            }
#ifdef RESPONSIVE_FIELD
next_run:
#endif
            start = x;
            top = end;
        }
#ifndef SHORT_RUNS
        if (y >= from+2 && y+2 < until) {
            unsigned points = count-before, extra = until-y-2;
#ifndef RESPONSIVE_FIELD
            if (points && extra*points > cap-count) extra = (cap-count)/points;
#endif
            count += extra*points;
            y += extra;
        }
#endif
        uint8_t *old = upper;
        upper = middle;
        middle = lower;
        lower = old;
    }
#ifdef PEAKING_TRACE
    return count;
#endif
}

#ifdef SINGLE_FRAME
#ifdef SCENE_RETRY
static __attribute__((noinline,section(".bankcheck"))) int valid_preview(const uint8_t *p)
{
    uintptr_t bank = (uintptr_t)p;
    return bank == 0xadcf2000 || bank == 0xae0e6800 || bank == 0xae4db000;
}
/* One horizontal band is an inexpensive motion witness. If it differs,
 * retry from the panel's new preview once. Other motion remains possible. */
static __attribute__((noinline,section(".motion")))
int scene_changed(uint8_t **blocks, const uint8_t *previous PANEL_PARAMETER)
{
    const uint8_t *current = *(const uint8_t *volatile *)0x6041a0a0;
    if (current == previous) return 0;
    if (!valid_preview(current)) return 0;
    unsigned y = height/2;
#ifdef CAMERA_FIELD
    unsigned canvas=canvas_width();
#endif
#ifdef VF3_VIEW
    unsigned source_y = (4096*analysis_scale*y+2048)/2252;
    if (finder) source_y = 2*analysis_scale*y;
#ifdef CAMERA_FIELD
    if (canvas) source_y=2*analysis_scale*y;
#endif
    const uint8_t *row = current + source_y*pitch;
#else
    const uint8_t *row = current + ((4096*y+2048)/2252)*pitch;
#endif
    const uint8_t *saved = blocks[y/block_rows] + (y%block_rows)*width;
    for (unsigned x=4; x<width; x+=8) {
#ifdef CAMERA_FIELD
        int difference = (int)row[preview_luma_offset(cell_x(x,canvas))] - saved[x];
#else
        int difference = (int)row[preview_luma_offset(2*analysis_scale*x)] - saved[x];
#endif
        if (difference > 24 || difference < -24) return 1;
    }
    return 0;
}
#endif

#ifdef PEAKING_TRACE
/* Countable marks below the already verified fixed bar. They report which
 * sampling stage was reached without opening a new I/O or storage path. */
static void sampling_status(unsigned stage)
{
#if !defined(PIXEL_LOG) && !defined(FOLLOW_FIELD)
    if (*peaking_setting != 0) return;
#endif
#ifdef PEAKING_STATE_LOG
    extern void e081_log_sample(unsigned);
    e081_log_sample(stage);
#if defined(PIXEL_LOG) || defined(FOLLOW_FIELD)
    if (*peaking_setting != 0) return;
#endif
#endif
#ifndef USABILITY
#ifdef PEAKING_STATE_LOG
    unsigned saved=*(const volatile uint32_t *)0xaf09b44c;
    unsigned samples=*(const volatile uint32_t *)0xaf09b448;
    if (!saved || saved==1) {
        if (samples>4) samples=4;
        for(unsigned i=0;i<samples;++i) {
            uint16_t progress[4]={260+32*i,112,20,12};
            e081_field_rectangle(progress);
        }
    }
    if (saved==2 || (saved & 0x80000000)) {
        uint16_t line[4]={260,112,saved==2 ? 120 : 20,12};
        e081_field_rectangle(line);
        if (saved & 0x80000000) {
            uint16_t error_mark[4]={260,132,20,12};
            e081_field_rectangle(error_mark);
        }
    }
#endif
    for (unsigned i=0; i<stage; ++i) {
        uint16_t mark[4] = {260+16*i, 88, 10, 12};
        e081_field_rectangle(mark);
    }
#endif
}
#endif

/* The OEM graphics queue retains rectangle geometry only. Return every
 * temporary work block before leaving this GUI callback. */
__attribute__((section(".snapshot")))
void e081_field_widget(const uint8_t *entry_preview)
{
#ifdef CAMERA_FIELD
    volatile uint32_t *sample_valid=(volatile uint32_t *)0xaf09b4c0;
    *sample_valid=0;
#endif
#ifdef PEAKING_MENU
    unsigned setting = e081_peaking_setting();
    if (setting > 3) setting = 0;
    if (*peaking_setting != setting) {
        *peaking_setting = setting;
        ++overlay->paused;
    }
    if (setting == 3) return;
#ifdef PEAKING_COLORS
    unsigned color = e081_peaking_color();
    if (*peaking_color != color) {
        *peaking_color = color;
        ++overlay->paused;
    }
#endif
#endif
#ifdef FRESH_RELEASE
    uint32_t generation = overlay->paused;
    unsigned mode = visible_mode();
    if (!mode) return;
#ifdef PEAKING_SUPER
    /* Diagnostic HIGH: a fixed red bar proves the GUI path without depending
     * on scene contrast, buffer eligibility, allocator or IMG completion.
     * Use the same transparent-on-pause ink as the contour. */
#ifndef USABILITY
    if (setting == 0) {
        uint16_t witness[4] = {260, 64, 120, 16};
        e081_field_rectangle(witness);
        overlay->mode = mode;
        overlay->drawn = generation;
    }
#endif
    if (!valid_preview(entry_preview)) {
#ifdef PEAKING_TRACE
        sampling_status(1);
#endif
        return;
    }
#endif
#else
    const uintptr_t address = *(const volatile uint32_t *)0x603aaa40;
    if (address < 0x60000000 || address > 0x6ffffff8) return;
    const volatile uint8_t *focus = (const volatile uint8_t *)address;
    if (focus[7] || !((focus[5]==1 && focus[6]==0) ||
        (focus[5]==0 && focus[6]==1 && *(const volatile uint16_t *)0x6045b1ac==2))) return;
#endif
#ifdef INTERACTION_FIX
    /* Let the native zoom transition display immediately. The next periodic
     * update adds the contour; no extra frame copy/filter in the first zoom
     * (or unzoom) layout. GUI-owned, not an input/IRQ queue manipulation. */
    volatile uint32_t *last_zoom=(volatile uint32_t *)0xaf09b4c8;
    unsigned zoom=*(const volatile uint8_t *)0x603aa3c0 == 1;
    if (*last_zoom != zoom) {
        *last_zoom=zoom;
        ++overlay->paused;
        return;
    }
#endif
    uint8_t *blocks[block_count];
#ifdef PEAKING_TRACE
    unsigned stage = 2;
#endif
    unsigned n = 0;
    while (n < block_count) {
        uint8_t *block = e081_luma_alloc();
        if (!block) break;
        blocks[n++] = block;
    }
    if (n == block_count) {
#ifdef PEAKING_TRACE
        stage = 3;
#endif
        const uint8_t *preview = *(const uint8_t *volatile *)0x6041a0a0;
#ifdef USABILITY
        if (valid_preview(preview)) {
#else
        if (preview == entry_preview) {
#endif
#ifdef TRACK_PREVIEW_WRITES
#ifdef RETRY_FRAME
            /* A turnover may happen while the GUI is copying. Reuse the five
             * work blocks for one fresh attempt from the current LCD bank. */
            for (unsigned attempt = 0; attempt < 2; ++attempt) {
                if (attempt) {
                    preview = *(const uint8_t *volatile *)0x6041a0a0;
#ifdef USABILITY
                    /* Chronology comes from the completion IRQ, never from
                     * comparing independent per-bank generation counters. */
                    const uint8_t *latest=*(const uint8_t *volatile *)0xaf09b4c4;
                    if (valid_preview(latest)) preview=latest;
#endif
#ifdef SCENE_RETRY
                    if (!valid_preview(preview))
#else
                    uintptr_t bank = (uintptr_t)preview;
                    if (bank != 0xadcf2000 && bank != 0xae0e6800 && bank != 0xae4db000)
#endif
                        break;
                }
#endif
            const uintptr_t src = (uintptr_t)preview;
            const volatile uint32_t *version = versions + ((src >> 22) & 3);
            const uint32_t before = *version;
#ifdef PEAKING_TRACE
            stage = before ? 5 : 4;
#endif
#ifdef CONFIRMED_FRAME
            /* The IMG ISR publishes this generation before waking its client.
             * The latest destination can already be the completed LCD frame. */
            const volatile uint32_t *completed = (volatile uint32_t *)0xaf18f4f0;
#ifdef ASPECT_BANKS
            const int available = completed[(src >> 22) & 3] == before;
#else
            const int available = *last_destination != src || completed[(src >> 22) & 3] == before;
#endif
            if (before && available) {
#else
            if (before && *last_destination != src) {
#endif
                copy_luma(blocks, preview PANEL_ARGUMENT);
#ifdef PEAKING_TRACE
                stage = 6;
#endif
                if (*version == before
#ifdef SCENE_RETRY
                    && (attempt || !scene_changed(blocks,preview PANEL_ARGUMENT))
#endif
                ) {
#ifdef PEAKING_TRACE
#ifdef CAMERA_FIELD
                    if (*(const volatile uint32_t *)0xaf09b448 < 4) {
                        volatile uint8_t *grid=(volatile uint8_t *)0xaf09b480;
                        for(unsigned r=0;r<8;++r)
                            for(unsigned c=0;c<8;++c)
                                grid[r*8+c]=sample_row(blocks,7+15*r)[10+20*c];
                        *sample_valid=1;
                    }
#endif
#ifdef PIXEL_LOG
                    unsigned diagnostic=e081_diag_begin(blocks,preview,before,canvas_width());
#endif
                    stage = draw_field(blocks PANEL_ARGUMENT DIAG_ARGUMENT) ? 8 : 7;
#ifdef RATE_LOG
                    if (stage == 8 && (rate_state->bank != src || rate_state->version != before)) {
                        rate_state->bank = src;
                        rate_state->version = before;
                        rate_state->serial = (rate_state->serial + 2u) | 1u;
                    } else if (stage == 7) {
                        rate_state->serial &= ~1u;
                    }
#endif
#ifdef PIXEL_LOG
                    if(diagnostic) e081_diag_end();
#endif
#else
                    draw_field(blocks PANEL_ARGUMENT);
#endif
#ifdef FRESH_RELEASE
                    overlay->mode = mode;
                    overlay->drawn = generation;
#endif
#ifdef RETRY_FRAME
                    break;
#endif
                }
            }
#ifdef RETRY_FRAME
            }
#endif
#else
            copy_luma(blocks, preview);
            draw_field(blocks);
#endif
        }
    }
    while (n) e081_luma_free(blocks[--n]);
#ifdef PEAKING_TRACE
    sampling_status(stage);
#endif
}
#endif
