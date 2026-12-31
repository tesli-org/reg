p = '/workspace/bohm/kicad/reg-v2/scripts/sheet_mod_cha.py'
s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)

rep('''    for p in ("2", "4", "6", "8", "12"):
        x, y = j1[p]
        sh.wire(x, y, x + 5.08, y)
        sh.wire(x + 5.08, y, x + 5.08, y + 2.54)
        sh.add_pwr("GND", x + 5.08, y + 2.54)
    stub_label(sh, j1["10"], "SDA", "right", 10.16)''',
'''    gx = j1["2"][0] + 10.16
    ys = []
    for p in ("2", "4", "6", "8", "12"):
        x, y = j1[p]
        sh.wire(x, y, gx, y)
        ys.append(y)
    sh.wire(gx, min(ys), gx, max(ys) + 5.08)
    for y in ys[1:]:
        sh.junc(gx, y)
    sh.add_pwr("GND", gx, max(ys) + 5.08)
    stub_label(sh, j1["10"], "SDA", "right", 5.08)''')

rep('500 mm max.", 20, 70, size=1.15)', '500 mm max.", 84, 36, size=1.15)')

rep('''    sh.add_pwr("PWR_FLAG", vx - 7.62, vy - 5.08)
''', '''    sh.add_pwr("PWR_FLAG", vx - 7.62, vy - 5.08)
    # +5V, +3V3 and GND arrive through passive connector pins: flag them as driven
    for px, py in ((j1["3"][0] - 7.62, j1["3"][1]), (j1["5"][0] - 7.62, j1["5"][1])):
        sh.wire(px, py, px - 5.08, py)
        sh.junc(px, py)
        sh.add_pwr("PWR_FLAG", px - 5.08, py, angle=270)
    sh.wire(gx, max(ys) + 5.08, gx + 5.08, max(ys) + 5.08)
    sh.junc(gx, max(ys) + 5.08)
    sh.add_pwr("PWR_FLAG", gx + 5.08, max(ys) + 5.08, angle=90)
''')

rep('''    wire_to_gnd(sh, u8["5"], dy=10.16)
''', '''    # ILIM to GND, routed left so the wire does not run through the SET pin below it
    il = u8["5"]
    sh.wire(il[0], il[1], il[0] - 6.35, il[1])
    sh.wire(il[0] - 6.35, il[1], il[0] - 6.35, il[1] + 15.24)
    sh.add_pwr("GND", il[0] - 6.35, il[1] + 15.24)
''')

rep('''    sh.wire_pts([u8["7"], (441.96, u8["7"][1]), r26["1"]])
    sh.wire(449.58, u8["7"][1], c29["1"][0], c29["1"][1])
    sh.junc(449.58, u8["7"][1])
''', '''    st = u8["7"]
    sh.wire(st[0], st[1], st[0], st[1] + 6.35)
    sh.wire_pts([(st[0], st[1] + 6.35), (441.96, st[1] + 6.35), r26["1"]])
    sh.wire(449.58, st[1] + 6.35, 449.58, c29["1"][1])
    sh.junc(449.58, st[1] + 6.35)
''')

rep('sh.wire(u6["5"][0], u6["5"][1], 306.07, u6["5"][1])', 'sh.wire(u6["5"][0], u6["5"][1], 300.99, u6["5"][1])')
rep('sh.wire(fb6["2"][0], fb6["2"][1], 86.36, fb6["2"][1])', 'sh.wire(fb6["2"][0], fb6["2"][1], 81.28, fb6["2"][1])')
rep('r32 = sh.add_sym("Device:R", "R32", "10k 0.1%", 34.29, 224,', 'r32 = sh.add_sym("Device:R", "R32", "10k 0.1%", 34.29, 244,')
rep('r33 = sh.add_sym("Device:R", "R33", "10k 0.1%", 34.29, 242,', 'r33 = sh.add_sym("Device:R", "R33", "10k 0.1%", 34.29, 262,')
rep('''    sh.add_sym("Connector:TestPoint", "TP15", "TP_GND", 520, 350, footprint=FP_TP, mpn="5015",
               ref_offset=(0, -3.5), val_offset=(0, -1.5))''',
'''    tp15 = sh.add_sym("Connector:TestPoint", "TP15", "TP_GND", 520, 350, footprint=FP_TP, mpn="5015",
                      ref_offset=(3.5, -1.5), val_offset=(3.5, 1.5))
    sh.wire(tp15["1"][0], tp15["1"][1], tp15["1"][0], tp15["1"][1] + 5.08)
    sh.add_pwr("GND", tp15["1"][0], tp15["1"][1] + 5.08)''')
open(p, 'w').write(s)
print('patched')
