"""Validate downloaded edited PDFs independently using Poppler."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

root=Path(sys.argv[1])
with TemporaryDirectory() as temp:
    for mode, count, colors, rotation in [
        ("merged",2,[(255,0,0),(0,255,0)],0),
        ("extracted",1,[(0,255,0)],0),
        ("rotated",2,[(255,0,0),(0,255,0)],90),
        ("reordered",2,[(0,255,0),(255,0,0)],0),
        ("removed",1,[(0,255,0)],0),
        ("compressed",30,[(255,0,0),(0,255,0)]*15,0),
    ]:
        pdf=root/f"janataos-{mode}.pdf"
        info=subprocess.check_output(["pdfinfo","-f","1","-l",str(count),str(pdf)],text=True)
        assert any(line.startswith("Pages:") and line.split()[-1]==str(count) for line in info.splitlines()),info
        for n,expected in enumerate(colors,1):
            prefix=Path(temp)/f"{mode}-{n}"
            subprocess.run(["pdftoppm","-r","36","-f",str(n),"-l",str(n),"-singlefile",str(pdf),str(prefix)],check=True)
            magic, dims, maximum, data=prefix.with_suffix(".ppm").read_bytes().split(b"\n",3)
            w,h=map(int,dims.split())
            assert magic==b"P6" and maximum==b"255" and len(data)==w*h*3
            assert (w,h)==((150,100) if rotation else (100,150)),(mode,w,h)
            i=((h//2)*w+w//2)*3
            actual=tuple(data[i:i+3])
            assert all(abs(a-b)<10 for a,b in zip(actual,expected)),(mode,n,actual,expected)
        print(f"PASS: {mode} actual PDF, {count} pages, order/colors and rotation independently rendered")
