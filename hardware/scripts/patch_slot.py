p='sheet_modules_main.py'
s=open(p).read()
a=s.index('    for n in range(1, 13):\n        px, py = conn_pin(c, n)')
b=s.index('    return c', a)
new='''    for n in range(1, 13):
        px, py = conn_pin(c, n)
        net, kind = sig[n]
        left = n % 2 == 1
        ex = px - 12.7 if left else px + 12.7
        sh.wire(px, py, ex, py)
        if left:
            sh.label(net, ex, py, justify="right")
        else:
            sh.label(net, ex, py)
'''
s=s[:a]+new+s[b:]
# power symbols tying the rail labels to the global rails, placed clear of the connectors
s=s.replace('    sh.text("Pin  Signal    Slot A net', '''    for k, rail in enumerate(["+VSW", "+5V", "+3V3", "GND"]):
        x = 30 + k * 20.32
        sh.wire(x, 40, x + 7.62, 40)
        sh.add_pwr(rail, x, 40, angle=180)
        sh.label(rail, x + 7.62, 40)

    sh.text("Pin  Signal    Slot A net''')
open(p,'w').write(s)
