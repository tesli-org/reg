from pathlib import Path
base=Path('/workspace/bohm/kicad/reg-v2/scripts')
p=base/'sheet_mod_cha.py'
s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)

rep('"SH1", "RF SHIELD CAN", 170, 62.23','"SH1", "RF SHIELD CAN", 185.42, 55.88')
rep('Nylon (non-conductive) standoffs.", 164, 39, size=1.15)','Nylon (non-conductive) standoffs.", 151, 35, size=1.15)')
rep('sh.label("+13V5_PRE", 411.48, 44.45)','sh.label("+13V5_PRE", 417.83, 44.45, justify="right")')
rep('sh.label("+13V5_PRE", 417.83, 44.45, justify="right")','sh.label("+13V5_PRE", 403.86, 44.45)')

rep('''    sh.wire(ex - 5.08, en[1] + 22.86, ex - 15.24, en[1] + 22.86)
    add_tp(sh, "TP2", "TP_5V", (ex - 15.24, en[1] + 22.86), dy=0)''',
'''    sh.wire(ex - 5.08, en[1] + 22.86, ex + 10.16, en[1] + 22.86)
    sh.wire(ex + 10.16, en[1] + 22.86, ex + 10.16, en[1] + 17.78)
    add_tp(sh, "TP2", "TP_5V", (ex + 10.16, en[1] + 17.78), dy=0)''')

# Move AIN1 label clear of R86/R87 wire
rep('sh.label("ADC_ZENER", 30.48, zn_mid, justify="right")',
'''sh.wire(30.48, zn_mid, 27.94, zn_mid)
    sh.label("ADC_ZENER", 27.94, zn_mid, justify="right")''')
rep('''    sh.wire(38.1, zn_mid, 38.1, zn_mid)
''','')

# AIN0 label: move below the branch to avoid C33 ground wire
rep('sh.label("ADC_VBIAS", 552.45, vb_mid, justify="right")',
'sh.label("ADC_VBIAS", 552.45, vb_mid, angle=270, justify="right")')

# Connector: draw all odd-pin labels at a common, shorter distance
for pin,name in [("1","VPACK"),("3","+5V"),("5","+3V3"),("7","RNG_OUT"),("9","CH_EN"),("11","SCL")]:
 pass
p.write_text(s)

p=base/'mod_cha_layout.py'
s=p.read_text()
a=s.index('LEFT_FIELDS =')
extra='''FB = ((0, -4.2, "center"), (0, 4.5, "center"))
CAP_H = ((0, -4.0, "center"), (0, 4.0, "center"))
L = lambda d=2.54: ((-d, -1.27, "right"), (-d, 1.27, "right"))
R = lambda d=2.54: ((d, -1.27, "left"), (d, 1.27, "left"))
TP = lambda side=1: ((2.0*side, -3.0, "left" if side>0 else "right"), (2.0*side, -0.8, "left" if side>0 else "right"))
OVERRIDES.update({
    "FB2": FB, "FB3": FB, "FB6": FB,
    "C36": CAP_H, "C38": CAP_H, "C40": CAP_H, "C42": CAP_H,
    "TP2": TP(1),
    "R26": L(), "C28": L(),
    "R30": R(), "R31": R(), "C34": L(),
    "C33": L(),
    "U19": (R(10.16)[0], (-10.16, 13.0, "center")),
    "U11": ((-3.0 - 4.0, -10.0, "right"), (5.0, 10.0, "left")),
    "SH1": ((0, -5.8, "center"), (0, 17.5, "center")),
    "D3": ((2.54, -1.27, "left"), (-3.0, 4.5, "center")),
})

'''
s=s[:a]+extra+s[a:]
p.write_text(s)
