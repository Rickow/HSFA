#!/usr/bin/env python3
"""dis_image.py BUILD ADR N | BUILD find HEX | BUILD hex ADR N: disassembles N instructions of the 68000 image of a frozen
graft build from ADR (hex), finds a byte pattern, or dumps N bytes. Read only; capstone (project venv).
From the reviewer's notes of the portraits V2 review (work/portraits_v2/relecture_notes/dis.py)."""
import sys
import image68k as I

if len(sys.argv) < 4:
    sys.exit(__doc__)
img = I.image(sys.argv[1])
if sys.argv[2] == 'find':
    p = bytes.fromhex(sys.argv[3]); k = img.find(p)
    while k >= 0:
        print('%06x' % k); k = img.find(p, k + 1)
    sys.exit()
if sys.argv[2] == 'hex':
    a = int(sys.argv[3], 16); print(img[a:a + int(sys.argv[4])].hex()); sys.exit()
a, n = int(sys.argv[2], 16), int(sys.argv[3])
md = I.desassembleur()
for k, i in enumerate(md.disasm(img[a:a + n * 10], a)):
    if k >= n:
        break
    print('%06x: %-20s %-8s %s' % (i.address, i.bytes.hex(), i.mnemonic, i.op_str))
