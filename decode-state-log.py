#!/usr/bin/env python3
"""Decode the bounded E081 diagnostic file; never treat fixtures as camera logs."""
import argparse
import json
import struct
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('file', type=Path)
a = p.parse_args()
b = a.file.read_bytes()
if len(b) != 4096 or b[:8] != b'EPL2LOG1':
    p.error('expected a 4096-byte EPL2LOG1 diagnostic file')
version, size, count, stride, offset = struct.unpack_from('<5I', b, 8)
if (version, size, stride, offset) != (1, 4096, 96, 512) or not 1 <= count <= 32:
    p.error('unsupported or damaged diagnostic header')
rows = []
for i in range(count):
    r = struct.unpack_from('<24I', b, offset+i*stride)
    hx = lambda v: f'0x{v:08x}'
    rows.append(dict(callback=r[0], stage=r[1], preview=hx(r[2]),
                     destination=hx(r[3]), command=hx(r[4]), operation=hx(r[5]),
                     irq_status=hx(r[6]), tracked_destination=hx(r[7]),
                     versions=list(r[8:12]), completed=list(r[12:16]),
                     start_counts=list(r[16:20]), last_start=r[20],
                     last_start_command=hx(r[21]), last_start_destination=hx(r[22]),
                     shutter_gpio=hx(r[23])))
if b[32:36] == b'GEO1':
    gv, go, gs = struct.unpack_from('<3I', b, 36)
    if (gv,go,gs) != (1,64,96) or count > 4:
        p.error('unsupported geometry extension')
    names = ['output_mode','output_submode','panel','vsc_ready',
             'dma6_window_x','dma6_window_y','dma6_window_height',
             'dma6_control','dma6_h_ratio','dma6_h_origin','dma6_v_ratio','dma6_v_phase',
             'gui_window_x','gui_window_y','gui_window_height',
             'gui_control','gui_h_ratio','gui_h_origin','gui_v_ratio','gui_v_phase',
             'target_control','target_h_ratio','target_v_ratio','assist_state']
    for i,row in enumerate(rows):
        row['geometry'] = dict(zip(names,struct.unpack_from('<24I',b,go+i*gs)))
if b[48:52] == b'SMP1':
    so, ss, sn = struct.unpack_from('<3I', b, 52)
    if (so,ss,sn) != (1024,80,4) or count > 4:
        p.error('unsupported sample extension')
    for i,row in enumerate(rows):
        valid = struct.unpack_from('<I',b,so+i*ss)[0]
        grid = list(b[so+i*ss+4:so+i*ss+68]) if valid else []
        row['snapshot_grid'] = dict(valid=bool(valid), values=grid,
                                    minimum=min(grid) if grid else None,
                                    maximum=max(grid) if grid else None)
capture = None
if b[1408:1412] == b'PXR1':
    h = struct.unpack_from('<16I', b, 1408)
    if h[1] not in (1,2) or h[2] not in (1,2) or h[12] > 384 or h[8] not in (640,720):
        p.error('unsupported pixel/rectangle extension')
    points = []
    for n in range(6):
        off=1472+48*n
        x,y=struct.unpack_from('<2H',b,off)
        snapshot=list(b[off+4:off+13]); filtered=list(b[off+14:off+23])
        lane=b[off+23]
        if lane not in ((0,1) if h[1]==2 else (0,2)): p.error('bad raw pixel lane')
        raw=[list(b[off+24+4*r:off+28+4*r]) for r in range(3)]
        lap=4*filtered[4]-filtered[3]-filtered[5]-filtered[1]-filtered[7]
        gradient=abs(filtered[5]-filtered[3])+abs(filtered[7]-filtered[1])
        px=4*x+(x//2 if h[8]==720 else 0)
        tap=((px & ~1)*2+(px & 1)) if h[1]==2 else 2*px+2
        points.append(dict(x=x,y=y,snapshot_3x3=snapshot,filter_3x3=filtered,
                           filter_logged=bool(h[14]&(1<<n)),hit=b[off+13],
                           expected_hit=int(abs(lap)>=h[10] and gradient>=8),
                           laplacian=lap,gradient=gradient,
                           snapshot_matches_filter=snapshot==filtered,
                           raw_words_bytes=raw,luma_lane=lane,
                           raw_center_column=[r[lane] for r in raw],
                           source_address_derived=f'0x{h[4]+4*y*3840+tap:08x}',
                           source_pitch=3840))
    rects=[]
    for n in range(h[12]):
        x,y,wh=struct.unpack_from('<3H',b,1760+6*n)
        rects.append(dict(x=x,y=y,width=wh&1023,height=wh>>10))
    capture=dict(format_version=h[1],pixel_format='YYCbCr' if h[1]==2 else 'legacy-mixed-lanes',complete=h[2]==2,callback=h[3],preview=f'0x{h[4]:08x}',
                 snapshot_version=h[5],raw_version_before=h[6],raw_version_after=h[7],
                 raw_matches_snapshot_generation=(h[5]==h[6]==h[7]),canvas_width=h[8],
                 setting=h[9],threshold=h[10],rectangle_total=h[11],
                 rectangle_stored=h[12],rectangle_dropped=h[13],probe_mask=h[14],
                 probes=points,rectangles=rects)
rate = {}
if b[1408:1412] == b'FPS1':
    (_, fmt, zoom, color, strength, epoch, start, elapsed, _, _, draws, submits,
     intervals, closed, *stages) = struct.unpack_from('<23I', b, 1408)
    if (fmt != 1 or zoom > 1 or color > 3 or strength > 2 or closed != 1 or
            elapsed < 3000000 or not intervals or sum(stages) != intervals or draws > stages[8]):
        p.error('invalid peaking-rate window')
    def hz(events):
        return round(events * 1000000 / elapsed, 3)
    checks, index, mask, bank3, bank4 = struct.unpack_from('<5I',b,1408+23*4)
    if mask > 15 or checks > stages[8]+1:
        p.error('invalid peaking colour observations')
    rate['rate_window'] = dict(view='magnified' if zoom else 'normal', elapsed_us=elapsed,
        source_clock='OEM 1 MHz counter', start_us=start, visibility_epoch=epoch,
        color=['red','yellow','white','blue'][color], strength=['high','normal','low'][strength],
        callback_intervals=intervals, stages=stages, fresh_nonempty_contours=draws,
        dma11_submits_with_new_contours=submits, callback_hz=hz(intervals),
        fresh_contour_hz=hz(draws), dma11_new_contour_hz=hz(submits),
        oem_fill_samples=checks, last_oem_fill_index=index if checks else None,
        observed_peaking_indices=[109+i for i in range(4) if mask & (1<<i)],
        native_palette_shadow=[hx(bank3),hx(bank4)])
print(json.dumps(dict(source=str(a.file), samples=count,
                     file_number=struct.unpack_from('<I',b,28)[0],
                     stages=sorted({r['stage'] for r in rows}),
                     start_sites=['0x6ee575a5', '0x6ee577fa', '0x6ee57c3c', '0x6ee57d79'],
                     rows=rows, pixel_capture=capture, **rate), ensure_ascii=False, indent=2))
