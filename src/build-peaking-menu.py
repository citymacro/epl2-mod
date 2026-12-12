#!/usr/bin/env python3
"""Add a native E081 menu and selectable thresholds to the pinned first release.

The 0x9a21 dormant row follows pen-ep-mods' E-P1 menu technique. Every address
below is independently mapped in E081/1402. Only the normal Custom Menu gains
a row; other factory screens and settings retain their state tables.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import numpy as np

BASE = 0x6ed81420
PARENT = '8b25c8e510e97d023d64cc1128d89d0febd1cd3a7256f61832a7f0aac87fa81c'
LANES = (1, 3, 0, 2, 6, 4, 7, 5, 11, 10, 9, 8, 13, 14, 12, 15)
P = lambda *v: struct.pack('<'+'I'*len(v), *v)
H = lambda *v: struct.pack('<'+'H'*len(v), *v)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('compiler', type=Path)
    ap.add_argument('parent', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--super-test', action='store_true', help='threshold 2 plus fixed red GUI witness')
    ap.add_argument('--both-layouts', action='store_true', help='connect peaking to both factory GUI layout tables')
    ap.add_argument('--trace-sampling', action='store_true', help='countable sampling-stage marks below the fixed red bar')
    ap.add_argument('--ram-frame-source', action='store_true', help='read IMG destination from its OEM RAM descriptor instead of MMIO readback')
    ap.add_argument('--state-log', action='store_true', help='save four internal-state samples to a free EPnnnnnn.BIN once per boot')
    ap.add_argument('--preview-offset80', action='store_true', help='recognize camera-observed IMG destinations at preview base plus 80 bytes')
    ap.add_argument('--display-power-guard', action='store_true', help='check OEM VSC-ready RAM byte before palette access')
    ap.add_argument('--responsive-field', action='store_true', help='160x120 sampling; HIGH 24; spatial budget of 384 scene rectangles')
    ap.add_argument('--aspect-banks', action='store_true', help='normalize aligned destinations inside three preview banks; require completed snapshot')
    ap.add_argument('--cached-filter-rows', action='store_true', help='stage three snapshot rows on the CPU stack using aligned word loads')
    ap.add_argument('--camera-field', action='store_true', help='camera-observed identity windows, sensitive bounded HIGH, 8x8 sampled-luma diagnostics')
    ap.add_argument('--short-runs', action='store_true', help='reject tiny alternating noise; bound vertical edge runs to two analysis rows')
    ap.add_argument('--pixel-log', action='store_true', help='bounded same-frame raw pixels, filter inputs and all scene rectangles')
    ap.add_argument('--yc422-luma', action='store_true', help='verified Y0 Y1 Cb Cr byte layout; HIGH threshold 24')
    ap.add_argument('--follow-field', action='store_true', help='packed luma writes, crop-border exclusion, 150 ms gated MF zoom notification')
    ap.add_argument('--rolling-filter', action='store_true', help='retain overlapping cached luma rows')
    ap.add_argument('--chinese-label', action='store_true', help='bundled Chinese menu label 峰值对焦')
    ap.add_argument('--smooth-refresh', action='store_true', help='150 ms notifications in eligible MF normal and zoom views')
    ap.add_argument('--usability', action='store_true', help='60 ms, completed-bank retry, supported runs, clean display and zoom gates')
    ap.add_argument('--interaction-fix', action='store_true', help='hide during S1, defer contour on zoom transitions, align 48px glyph to native row')
    ap.add_argument('--menu-fit', action='store_true', help='OEM-sized Chinese ink and physical vertical centering')
    args = ap.parse_args()
    if args.menu_fit and not args.interaction_fix:
        ap.error('--menu-fit requires --interaction-fix')
    if args.interaction_fix and not args.usability:
        ap.error('--interaction-fix requires --usability')
    if args.usability and not (args.smooth_refresh and args.short_runs and args.chinese_label and args.aspect_banks):
        ap.error('--usability requires smooth-refresh, short-runs, chinese-label and aspect-banks')
    if args.rolling_filter and not args.follow_field:
        ap.error('--rolling-filter requires --follow-field')
    if args.smooth_refresh and not args.rolling_filter:
        ap.error('--smooth-refresh requires --rolling-filter')
    if args.follow_field and not args.yc422_luma:
        ap.error('--follow-field requires --yc422-luma')
    if args.yc422_luma and not args.camera_field:
        ap.error('--yc422-luma requires --camera-field')
    if args.pixel_log and not (args.short_runs and args.state_log):
        ap.error('--pixel-log requires --short-runs --state-log')
    if args.short_runs and not args.camera_field:
        ap.error('--short-runs requires --camera-field')
    if args.camera_field and not (args.aspect_banks and args.responsive_field and args.cached_filter_rows):
        ap.error('--camera-field requires --aspect-banks --responsive-field --cached-filter-rows')
    if args.aspect_banks and not (args.preview_offset80 and args.state_log):
        ap.error('--aspect-banks requires --preview-offset80 --state-log')
    if args.trace_sampling and not (args.super_test and args.both_layouts):
        ap.error('--trace-sampling requires --super-test --both-layouts')
    if args.state_log and not (args.trace_sampling and args.ram_frame_source):
        ap.error('--state-log requires --trace-sampling --ram-frame-source')
    if args.preview_offset80 and not args.ram_frame_source:
        ap.error('--preview-offset80 requires --ram-frame-source')
    if args.output.exists():
        ap.error('output must be a new directory')
    image = bytearray(args.parent.read_bytes())
    assert len(image) == 49610816 and sha256(image).hexdigest() == PARENT
    size, = struct.unpack_from('<I', image, 12)
    encoded = np.frombuffer(image, 'u1', size, 32).reshape(-1, 16)
    data = bytearray(np.bitwise_not(encoded[:, LANES]).tobytes())
    original = bytes(data)
    patches = []
    here = Path(__file__).resolve().parent
    read = lambda a, n: original[a-BASE:a-BASE+n]
    u32 = lambda a: struct.unpack('<I', read(a, 4))[0]

    def patch(a, old, new, note):
        assert len(old) == len(new) and read(a, len(old)) == old, (hex(a), note)
        assert all(a+len(new) <= x['address'] or x['address']+x['length'] <= a
                   for x in patches), (hex(a), 'overlap')
        data[a-BASE:a-BASE+len(new)] = new
        patches.append(dict(address=a, length=len(new), purpose=note,
                            before=sha256(old).hexdigest(), after=sha256(new).hexdigest()))

    # Reset copies all 0xc800 bytes from 0x6f092600, including this padding.
    # The subsequent initialized-data copy ends at 0x6f09b434, below our arena.
    assert read(0x6f09b434, 0x6f09ee00-0x6f09b434) == b'\xff'*(0x6f09ee00-0x6f09b434)
    patch(0x6f09b4f0, b'\xff', b'\0', 'uncached GUI setting starts at HIGH')
    if args.state_log:
        log_state=bytearray(64)
        struct.pack_into('<I',log_state,48,1)
        patch(0x6f09b440,b'\xff'*64,log_state,'bounded log state initialized at reset; observe IMG starts immediately')
    if args.camera_field:
        patch(0x6f09b480,b'\xff'*68,b'\0'*68,'initialize bounded snapshot diagnostic grid')
    if args.usability:
        patch(0x6f09b4c4,b'\xff'*4,b'\0'*4,'last completed preview bank; zero until a validated completion IRQ')
    if args.interaction_fix:
        patch(0x6f09b4c8,b'\xff'*4,b'\0'*4,'GUI-owned last magnification state; defer contour on transition')
    arena = 0x6f09b500
    allocations = {}
    immutable_blobs = {}

    def put(name, blob, alignment=4):
        nonlocal arena
        # Both menu layouts may share byte-identical immutable resources.
        # Compare complete bytes; never alias the writable runtime/state.
        if (args.pixel_log or args.chinese_label) and (name.startswith('popup_') or name.startswith('value_')):
            key=bytes(blob)
            if key in immutable_blobs:
                start=immutable_blobs[key]
                assert start%alignment==0
                allocations[name]=dict(address=start,length=len(blob),shared=True)
                return start
        arena = (arena+alignment-1)//alignment*alignment
        start = arena
        arena += len(blob)
        assert arena <= 0x6f09ee00, ('menu exceeds reset-loaded padding', name, hex(arena))
        patch(start, b'\xff'*len(blob), blob, name)
        allocations[name] = dict(address=start, length=len(blob))
        if name.startswith('popup_') or name.startswith('value_'):
            immutable_blobs[bytes(blob)]=start
        return start

    with tempfile.TemporaryDirectory(prefix='epl2-menu-build-') as work:
        w = Path(work)
        def run(*cmd):
            return subprocess.check_output([str(x) for x in cmd], text=True)
        cc = args.compiler.resolve()
        assert run(cc, '-dumpmachine').strip() == 'mn10300-elf'
        ld = run(cc, '-print-prog-name=ld').strip()
        objcopy = run(cc, '-print-prog-name=objcopy').strip()
        nm = run(cc, '-print-prog-name=nm').strip()
        flags = ['PEAKING_MENU', 'RELEASE_VIEW', 'VF3_VIEW', 'CAPTURE_GATE', 'ASSIST_GATE',
                 'SINGLE_FRAME', 'RETRY_FRAME', 'SPARSE_FIELD', 'SCENE_RETRY',
                 'CONFIRMED_FRAME', 'FRESH_RELEASE', 'TRACK_PREVIEW_WRITES']
        if args.usability:
            flags.append('USABILITY')
        if args.interaction_fix:
            flags.append('INTERACTION_FIX')
        if args.super_test:
            flags.append('PEAKING_SUPER')
        if args.trace_sampling:
            flags.append('PEAKING_TRACE')
        if args.state_log:
            flags.append('PEAKING_STATE_LOG')
        if args.display_power_guard:
            flags.append('DISPLAY_POWER_GUARD')
        if args.follow_field:
            flags.append('FOLLOW_FIELD')
        if args.rolling_filter:
            flags.append('ROLLING_FILTER')
        if args.yc422_luma:
            flags.append('YC422_LUMA')
        if args.pixel_log:
            flags.append('PIXEL_LOG')
        if args.short_runs:
            flags.append('SHORT_RUNS')
        if args.camera_field:
            flags.append('CAMERA_FIELD')
        if args.aspect_banks:
            flags.append('ASPECT_BANKS')
        if args.cached_filter_rows:
            flags.append('CACHED_FILTER_ROWS')
        if args.responsive_field:
            flags.append('RESPONSIVE_FIELD')
        run(cc, '-Os', '-Wall', '-Wextra', '-Werror', '-ffreestanding', '-fno-builtin',
            '-fno-tree-loop-distribute-patterns', *('-D'+f for f in flags),
            '-c', here/'mf-field-widget.c', '-o', w/'field.o')
        run(cc, *(['-Wa,--defsym,super_test=1'] if args.super_test else []),
            *(['-Wa,--defsym,chinese_label=1'] if args.chinese_label else []),
            *(['-Wa,--defsym,usability=1'] if args.usability else []),
            *(['-Wa,--defsym,menu_fit=1'] if args.menu_fit else []),
            '-Wa,-I'+str(here), '-c', here/'mf-menu-runtime.S', '-o', w/'menu.o')
        extra=[]
        if args.state_log:
            run(cc,'-Os','-Wall','-Wextra','-Werror','-ffreestanding','-fno-builtin',
                '-fno-tree-loop-distribute-patterns',*(['-DGEOMETRY_LOG'] if args.aspect_banks else []),*(['-DSAMPLE_LOG'] if args.camera_field else []),'-c',here/'mf-state-log.c','-o',w/'log.o')
            run(cc,'-c',here/'mf-state-log.S','-o',w/'log-asm.o')
            extra=[w/'log.o',w/'log-asm.o']
            if args.pixel_log:
                run(cc,'-Os','-Wall','-Wextra','-Werror','-ffreestanding','-fno-builtin',
                    *(['-DYC422_LUMA'] if args.yc422_luma else []),
                    '-c',here/'mf-pixel-log.c','-o',w/'pixel.o')
                extra.append(w/'pixel.o')
        if args.follow_field:
            run(cc,*(['-Wa,--defsym,usability=1'] if args.usability else []),*(['-Wa,--defsym,smooth_refresh=1'] if args.smooth_refresh else []),'-c',here/'mf-follow-delay.S','-o',w/'delay.o')
            extra.append(w/'delay.o')
        if args.rolling_filter:
            run(cc,*(['-Wa,--defsym,usability=1'] if args.usability else []),'-c',here/'mf-threshold-fast.S','-o',w/'threshold.o')
            extra.append(w/'threshold.o')
        if args.preview_offset80:
            run(cc,*(['-Wa,--defsym,usability=1'] if args.usability else []),*(['-Wa,--defsym,aspect_banks=1'] if args.aspect_banks else []),'-c',here/'mf-preview-offset.S','-o',w/'offset.o')
            extra.append(w/'offset.o')
        script = '''SECTIONS {
          . = 0x6f09b500;
          .runtime : { *(.menu_entry) *(.text) *(.snapshot) *(.visibility)
                       *(.bankcheck) *(.motion) *(.rodata*) *(.data*) }
          .bss : { *(.bss*) *(COMMON) }
          ASSERT(SIZEOF(.bss) == 0, "Unexpected writable state")
        }
        _e081_field_rectangle = 0x6f18e1a0;
        _e081_luma_alloc = 0x6f18f110;
        _e081_luma_free = 0x6f18f127;
        selection_continue = 0x6f0c17ee;
        native_ascii = 0x6f0ffab5;
        native_menu_rectangle = 0x6f0d9be9;
        native_bitmap_draw = 0x6f0a8a2d;
        native_text_draw_continue = 0x6f0a86e9;
        native_label_draw = 0x6f0d9b4c;
        native_glyph_lookup_continue = 0x6f4120d5;
        visibility_entry = 0x6f18f390;
        version_continue = 0x6f0c4d30;
        native_prm_get = 0x6ed9f14c;
        shooting_ready = 0x6f191610;
        log_original_producer = 0x6f18f340;
        log_resume_0 = 0x6ee575b1;
        log_resume_1 = 0x6ee57806;
        log_resume_2 = 0x6ee57c48;
        log_resume_3 = 0x6ee57d85;
        log_native_rpc = 0x6ef4287e;
        preview_irq_continue = 0x6ee5792d;
        follow_notification_continue = 0x6ee78571;
        '''
        (w/'runtime.ld').write_text(script)
        run(ld, '--no-relax', '-T', w/'runtime.ld', w/'menu.o', w/'field.o', *extra, '-o', w/'runtime.elf')
        syms = {}
        for line in run(nm, '-n', w/'runtime.elf').splitlines():
            parts = line.split()
            if len(parts) == 3:
                syms[parts[2]] = int(parts[0], 16)
        run(objcopy, '-j', '.runtime', '-O', 'binary', w/'runtime.elf', w/'runtime.bin')
        runtime = (w/'runtime.bin').read_bytes()
        put('runtime', runtime)
        elf = (w/'runtime.elf').read_bytes()
    if args.usability:
        # Reclaim the retired original renderer, not OEM code or writable state.
        # The only live native wrapper, 6f18e1a0..6f18e1d8, stays untouched;
        # the snapshot entry at 6f18f1e3 is redirected to the new runtime below.
        glyph=(here/('mf-menu-zh-fit.bin' if args.menu_fit else 'mf-menu-zh-large.bin')).read_bytes()
        assert len(glyph)<=0x6f18ed08-0x6f18e200
        patch(0x6f18e200,read(0x6f18e200,len(glyph)),glyph,'immutable menu glyph in retired custom renderer storage')
        allocations['retired_field_glyph']=dict(address=0x6f18e200,length=len(glyph))
    if args.chinese_label:
        patch(0x6f0a86e3,bytes.fromhex('fc ae 0c a4 45 60'),
              struct.pack('<Bi',0xdc,syms['menu_glyph_draw']-0x6f0a86e3)+b'\xcb',
              'private glyph uses bitmap op 25 after OEM viewport scaling; other text unchanged')
        patch(0x6f4120d0,bytes.fromhex('f1 d2 f8 9b 08'),
              struct.pack('<Bi',0xdc,syms['menu_glyph_lookup']-0x6f4120d0),
              'private Chinese glyph ID 0x6a55; all OEM IDs retain original lookup')
    if args.follow_field:
        patch(0x6ee78568, bytes.fromhex('2d fa 00 fc dc 58 7d e7 6e'),
              struct.pack('<Bi',0xdc,syms['follow_notification_delay']-0x6ee78568)+bytes.fromhex('cb cb cb cb'),
              ('eligible MF normal/zoom notification 60 ms; inactive/OFF 250 ms; retain OEM pending guard' if args.usability else 'eligible MF normal/zoom notification 100 ms; inactive/OFF 250 ms; retain OEM pending guard' if args.smooth_refresh else 'MF zoom notification 150 ms; ordinary 250 ms; retain OEM pending guard'))
    for old, symbol in [(0x6f0c17e9, 'menu_widget'), (0x6f18f1e3, '_e081_field_widget'),
                        (0x6f18f390, '_visible_mode'), (0x6f18f43c, '_e081_publish_ink')]:
        patch(old, read(old, 5), struct.pack('<Bi', 0xdc, syms[symbol]-old), 'redirect '+symbol)
    assert read(0x6f0c17e9, 5) == bytes.fromhex('cf f0 f8 fe f0')
    if not args.super_test:
        patch(0x6f0c4d2b, bytes.fromhex('f8 b8 25 20 44'),
              struct.pack('<Bi', 0xdc, syms['menu_version']-0x6f0c4d2b),
              'body version display 1.P; internal version unchanged')

    label = put('label', '峰值对焦\0'.encode('utf-8') if args.chinese_label else (b'999\0' if args.super_test else b'PEAKING\0'))
    def ascii_record(x, y):
        return H(8, 13, x, y, 0, 0, 0, 0, 0, 0x6a54) + P(label)

    # Append the eighth row to Custom A. Preserve the complete original
    # state table; splice its up/down links between the old last A row and B.
    n, st, sm, ga = 132, 0x6f2aa260, 0x6f2abd30, 0x6f2abf5c
    desc = 0x6f2bdeec
    assert [u32(desc+i*4) for i in range(6)] == [n, 0x6f2ac0e0, st, 0x6f2ac1d8, 0x6f2ac114, 0]
    states = bytearray(read(st, 52*n))
    S = lambda i: list(struct.unpack_from('<13I', states, 52*i))
    last, following, row, lst = S(16), S(17), S(15), S(78)
    assert last[2] == 17 and following[0] == 16 and row[6] == 78
    last[2] = n
    following[0] = n
    row[0], row[2], row[6], row[8] = 16, 17, n+1, n+1
    lst[0] = lst[2] = 0x200000 | (n+1)
    lst[4] = lst[8] = lst[10] = n
    struct.pack_into('<13I', states, 52*16, *last)
    struct.pack_into('<13I', states, 52*17, *following)
    states += P(*row) + P(*lst)
    nst = put('custom_states', states)
    nsm = put('custom_state_map', read(sm, 4*n)+P(0x10800, 0x10801))
    items = put('custom_A_items', read(0x6f2abf40, 14)+H(257), 2)
    flags = put('custom_A_flags', read(0x6f2abf4e, 14)+H(1), 2)
    def list2000(a):
        words = []
        while (v := u32(a+4*len(words))) != 2000:
            words.append(v)
            assert len(words) < n
        return words
    np3 = put('row_info', P(*list2000(0x6f2ac1d8), n<<16 | 257, 2000))
    np4 = put('list_info', P(*list2000(0x6f2ac114), (n+1)<<16 | 257, 2000))
    for a, old, new, why in [
        (desc, n, n+2, 'state count'), (desc+8, st, nst, 'states'),
        (desc+12, 0x6f2ac1d8, np3, 'row mapping'),
        (desc+16, 0x6f2ac114, np4, 'list mapping'),
        (0x6f2ac10c, sm, nsm, 'state map'),
        (ga+4, 0x6f2abf40, items, 'A item list'), (ga+8, 7, 8, 'A row count'),
        (ga+12, 0x6f2abf4e, flags, 'A row flags')]:
        patch(a, P(old), P(new), why)

    values = put('values', bytes([0, 1, 2, 3]))
    patch(0x6f2ea24c, P(0x6f2e4060), P(values), 'PRM value list')
    patch(0x6f2ea254, H(2), H(4), 'PRM value count')
    # Native HIGH / NORMAL / LOW / OFF strings, GUI id = English text index+101.
    labels = [397, 240, 398, 196]
    elements = [622, 623, 0x551, 0x552]
    options = put('value_elements', b''.join(H(1, 0)+P(i)+H(e, 0) for i,e in enumerate(elements)))
    patch(0x6f29c900, P(0x6f29bd58), P(options), 'op52 value element list')
    patch(0x6f29c904, P(2), P(4), 'op52 element count')
    # Both LCD/VF layout tables use the same native menu state machine.
    for layout, table, empty in [(0, 0x6f1f7e40, 0x6f161c64), (1, 0x6f29492c, 0x6f1fe750)]:
        at = lambda e: u32(table+4*e)
        row_at = at(619)
        assert read(row_at+96, 10) == H(8, 45, 8, 16, 1041)
        patch(row_at+96, read(row_at+96, 24), ascii_record(8, 16 if args.menu_fit else 4 if args.interaction_fix else 16 if args.usability else 4), f'layout {layout} row label')
        # Reuse an existing four-choice popup geometry, preserving all native
        # highlight and selection callbacks. Only title and option labels differ.
        pop = bytearray(read(at(859), 15*24))
        assert struct.unpack_from('<2H', pop, 24) == (3, 992)
        pop[24:48] = ascii_record(170, 16 if args.menu_fit else 4 if args.interaction_fix else 16 if args.usability else 5)
        for i, text in enumerate(labels):
            assert struct.unpack_from('<2H', pop, (10+i)*24) == (8, 45)
            struct.pack_into('<H', pop, (10+i)*24+8, text)
        popup = put(f'popup_{layout}', pop)
        patch(table+4*620, P(at(620)), P(popup), f'layout {layout} popup')
        template = read(at(622), 48)
        for i, (el, text) in enumerate(zip(elements, labels)):
            value = bytearray(template)
            struct.pack_into('<H', value, 8, text)
            if i < 2:
                patch(at(el), read(at(el), 48), value, f'layout {layout} value {i}')
            else:
                assert at(el) == empty
                address = put(f'value_{layout}_{i}', value)
                patch(table+4*el, P(empty), P(address), f'layout {layout} value {i} binding')

    if args.both_layouts:
        # The stock dispatcher 0x6f0fdb45 chooses either table via 0x6f0da268.
        # Keep each layout's native children/coordinates, adding only our callback.
        table = 0x6f29492c
        marker = H(8,13,0,0,0,0,0,0,0,0x6a52,0,0)
        end = bytes(24)
        assert read(0x6f224ebc+48,24) == end
        normal = put('second_layout_normal', read(0x6f224ebc,48)+marker+end)
        patch(table+4*0x554, P(0x6f1fe750), P(normal), 'second layout peaking entry')
        for a in [0x6f22a7a6,0x6f22c9b6,0x6f22cc86,0x6f22d136]:
            patch(a,H(0x101c),H(0x554),'second layout normal/histogram/zoom references')
        original_zoom = 0x6f22d194
        children = read(original_zoom,192)
        assert read(original_zoom+192,24) == end
        assert all(struct.unpack_from('<H',children,k)[0]==21 for k in range(0,192,24))
        enter, leave = H(21,9)+bytes(20), H(21,8)+bytes(20)
        assert read(0x6f22d11c,24) == enter and read(0x6f22d164,24) == leave
        zoom = put('second_layout_zoom',children+enter+marker+leave+end)
        patch(table+4*0xff2,P(original_zoom),P(zoom),'second layout magnified peaking entry')

    if args.ram_frame_source:
        # Stock 0x6ee58d32 sets a0=0x9b600600, a1=0x603a5f8c;
        # 0x6ee58f58 copies (a1) directly to (a0), without transformation.
        # Both hooks keep their existing command/bank/completion guards.
        for a in (0x6f18f34c, 0x6f1915c2):
            patch(a, bytes.fromhex('fca40006609b'), bytes.fromhex('fca48c5f3a60'),
                  'IMG destination from OEM RAM descriptor; no MMIO readback')
    if args.state_log:
        for i,a in enumerate((0x6ee575a5,0x6ee577fa,0x6ee57c3c,0x6ee57d79)):
            expected=(bytes.fromhex('fca4405e3a60fc810c00609b') if i<3 else
                      bytes.fromhex('dcc7753300cbcbcbcbcbcbcb'))
            patch(a,expected,struct.pack('<Bi',0xdc,syms[f'log_start_{i}']-a)+b'\xcb'*7,
                  'count IMG start path '+str(i)+'; preserve native execution')
    if args.preview_offset80:
        for a,s,old in ((0x6f18f340,'preview_offset_producer','fca4405e3a60'),
                        (0x6f1915b0,'preview_offset_completion','fc851c673a60')):
            patch(a,bytes.fromhex(old),struct.pack('<Bi',0xdc,syms[s]-a)+b'\xcb',
                  ('normalize preview bank ranges: ' if args.aspect_banks else 'recognize exact preview base or camera-observed base+80: ')+s)

    old_sum = int(np.frombuffer(original, '<u4').sum(dtype=np.uint64))
    new_sum = int(np.frombuffer(data, '<u4').sum(dtype=np.uint64))
    encoded[:, LANES] = np.bitwise_not(np.frombuffer(data, 'u1').reshape(-1, 16))
    checksum, = struct.unpack_from('<I', image, size+60)
    struct.pack_into('<I', image, size+60, (checksum+old_sum-new_sum) & 0xffffffff)
    args.output.mkdir()
    (args.output/'candidate.sim-image').write_bytes(image)
    (args.output/'runtime.elf').write_bytes(elf)
    manifest = dict(parent_sha256=PARENT, sha256=sha256(image).hexdigest(),
                    symbols=syms, allocations=allocations, patches=patches,
                    arena_end=arena, default='HIGH', super_test=args.super_test,
                    body_version='1.4' if args.super_test else '1.P',
                    both_layouts=args.both_layouts,
                    trace_sampling=args.trace_sampling,
                    ram_frame_source=args.ram_frame_source,
                    state_log=args.state_log,
                    numbered_logs=args.state_log,
                    log_samples=4 if args.state_log else 0,
                    log_cadence=1 if args.state_log else 0,
                    preview_offset80=args.preview_offset80,
                    display_power_guard=args.display_power_guard,
                    responsive_field=args.responsive_field,
                    aspect_banks=args.aspect_banks, cached_filter_rows=args.cached_filter_rows,
                    geometry_log=args.aspect_banks, camera_field=args.camera_field,
                    sample_log=args.camera_field, short_runs=args.short_runs, pixel_log=args.pixel_log, yc422_luma=args.yc422_luma, follow_field=args.follow_field,
                    rolling_filter=args.rolling_filter, chinese_label=args.chinese_label,
                    smooth_refresh=args.smooth_refresh,
                    chinese_glyph=args.chinese_label, usability=args.usability, interaction_fix=args.interaction_fix, menu_fit=args.menu_fit, refresh_ms=60 if args.usability else 100 if args.smooth_refresh else 250,
                    menu_label='峰值对焦' if args.chinese_label else ('999' if args.super_test else 'PEAKING'),
                    thresholds=dict(HIGH=2 if (args.camera_field and not args.yc422_luma) or (args.super_test and not args.responsive_field) else 24, NORMAL=40, LOW=64),
                    setting=dict(tag=0x9a21, info=257, cache=0xaf09b4f0, off=3))
    (args.output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps(dict(sha256=manifest['sha256'], arena_used=arena-0x6f09b500,
                          arena_available=0x6f09ee00-0x6f09b500, output=str(args.output))))


if __name__ == '__main__':
    main()
