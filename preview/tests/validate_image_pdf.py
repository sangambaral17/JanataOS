"""Verify a synthetic browser-generated image PDF with Poppler rendering."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

pdf = Path(sys.argv[1])
info = subprocess.check_output(["pdfinfo", str(pdf)], text=True)
assert any(line.startswith("Pages:") and line.split()[-1] == "1" for line in info.splitlines()), info
assert "A4" in info, info
with TemporaryDirectory() as temp:
    out = Path(temp) / "page"
    subprocess.run(["pdftoppm", "-r", "36", "-f", "1", "-l", "1", "-singlefile", str(pdf), str(out)], check=True)
    raw = out.with_suffix(".ppm").read_bytes()
    magic, dims, maximum, data = raw.split(b"\n", 3)
    assert magic == b"P6" and maximum == b"255", "Unexpected raster format"
    width, height = map(int, dims.split())
    assert width > 250 and height > 400 and len(data) == width * height * 3
    def rgb(x,y):
        p = (y * width + x) * 3
        return tuple(data[p:p+3])
    center = rgb(width//2,height//2)
    corner = rgb(4,4)
    assert max(corner)-min(corner) < 10 and min(corner) > 240, corner
    assert abs(center[0]-0) < 25 and abs(center[1]-107) < 25 and abs(center[2]-96) < 25, center
    print(f"PASS: PDF rendered as A4 with centered synthetic teal image and white margins ({width}x{height})")
