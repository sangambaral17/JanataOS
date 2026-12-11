"""Two bounded real map tile checks. No raw imagery retained or published."""
import math
import struct
from urllib.request import Request, urlopen
z=14
lat,lon=27.6705,85.280
x=int((lon+180)/360*2**z)
y=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**z)
base="https://tiles.maps.eox.at/wmts/1.0.0/"
for layer,ext,kind in (("s2cloudless-2025_3857","jpg","image/jpeg"),("overlay_bright_3857","png","image/png")):
    url=base+f"{layer}/default/g/{z}/{y}/{x}.{ext}"
    with urlopen(Request(url,headers={"User-Agent":"JanataOS-noncommercial-preview/1.0","Referer":"https://janata.urjaos.com/","Accept":kind}),timeout=20) as r:
        assert r.status==200 and r.geturl()==url and r.headers.get_content_type()==kind
        raw=r.read(1024*1024+1)
    assert 50<len(raw)<=1024*1024
    if ext=="jpg":
        assert raw[:2]==b"\xff\xd8" and raw[-2:]==b"\xff\xd9"
    else:
        assert raw.startswith(b"\x89PNG\r\n\x1a\n")
        assert struct.unpack(">II",raw[16:24])==(256,256)
        assert raw[25] in (4,6) or b"tRNS" in raw, "Overlay has no transparency channel"
    print("PASS: "+layer+" actual image response, no bytes retained")
