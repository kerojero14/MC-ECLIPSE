#!/usr/bin/env python3
"""CP5 v0.99b original 1.10.2 Calefactor machine + Charge Focus art.

Block 16x16 pieces cropped losslessly from original 64x32 original atlas,
preserving RGBA pixels. The complete 64x32 original atlas is also archived
in arsmagica-fixes/assets. Sprite checksums are those of the PNG crops
directly made from user's 1.10.2 JAR.
"""
from pathlib import Path
import base64,hashlib,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v099b_cp5_calefactor_textures.py arsmagica-upstream")
root=Path(sys.argv[1])
base=Path(__file__).parent/"assets"
dest=root/"src/main/resources/assets/arsmagicalegacy/textures"
data={
"block/calefactor_side.png":(
"a91f04e88a5d9985bb90f6441d645b68bbbd9da4578757fa7afd158b5c7b0313",
"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAB8UlEQVR4nJ2Sy07jQBBFT7fbbcfB6RgkkBIQbFjyFfz/F7BiExAK4IDttN22axZMPAhGmsdZV906VyoFcHt7K23b8vLyQtu2KKWI45hhGJjP54gIZ2dnZFnGw8MDXdchIogI6vT0VJbLJc45drsdwzAQQqAoCkIIiAgAcRxjreXm5oanpyeqqsJ7j3LOyWKxwBiDMYa7uzvFJ66vr2W9XvP8/EySJFPY8fExR0dHGK01VVVhrSXLMr4SQmCz2QBgrSWKIrquY7vd0jQNRik1DfZ9/y3AGIP3nv1+j/ee2WxGkiQMw0Acx2ilFIeQ3xk0TYMxhiRJ8N6z3W55e3tjv98TRRFGRFBKkef51PEzbdvS9z1aa0SE+Xw+mW42G9S3jS9cXFyI955xHNFa45zDew9AmqaY5XIpWmuMMeR5TlEU5HmOtZayLCnLkiiKqOsaay3jOH50/2n0R4MDV1dXEkKg67rJJk1T1Pn5udR1TRRFLBYLDj+htSbLMtI05f7+nr7vGYYBay1VVdH3PcaYvzc4cHl5KUop3t/fPx7p5OREDr2UUqxWK4qiQGvNbrfj9fWVpmmmi+M4opRCRKiq6t8NDqzXa/HeY1arlSRJQl3XiAiz2QznHM458jzn8fGRqqqm/iEEyrJEKYW19n/v/+IHEIXzq/JBO34AAAAASUVORK5CYII="),
"block/calefactor_top.png":(
"2bf49887fd30d0ce9599242b4dcb1e5641475260e1dd7cbe6ba48731220c18d3",
"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACUklEQVR4nK2QzUrjYBhGT/I1NjWm8acWrVA1VRRR3CluXbvyKr0PRRdeQFsRjJHWik1CbWP+881CHBmY3cyzfjjPeV/Ftm05nU6RUiKEQNd1bNvm8vIS13W5ublhOp1Sq9VoNBo4jkMQBGRZhq7rKEdHRzLLMvI8J01TNE0DYG9vj4uLCxzH4fr6GsuyCMMQRVGIooiXlxeSJEE9Oztjf3+fjY0NNjc3WVlZwbIshsMhV1dXHBwcYBgGg8EAy7KYTCZ4nsdoNFKCIFAq3W6XJEkIggBd16nX67TbbTzPwzAMHh4eiKKIra0tVldXeXx8JMsyvqMWRUGSJHx8fDCZTKjVavi+T7Vapd1us7a2hhCCXq9Hr9fj8PCQSqXyA4jjGNM06XQ6aJpGWZZMJhPSNOXt7Y3n52dOTk5QFIXxeEy/30cI8RtQiaKIPM9ZXl7GsixeX1+ZzWb4vo/v+6iqyu7uLq1WC9d1KYoCy7J+AGVZIqWkXq9j2zZ3d3fEcUy1WsXzPIqiIIoijo+PaTabdLtdRqPRD0AIgRCCIAgAaDQaxHHMt5mqqgwGA+I45vz8HNu2ub+/Zzgcfv3gu1gUBQDj8RjDMGi1WiwuLiKlJAxD3t/fub29ZWFhgZ2dnT8N4jhG0zTCMMQ0TdI0xTAMhBC/z5BS4rouUkq2t7c5PT2VS0tL/HOUTqcjTdNkfn6eoihoNpv4vo/jOMzNzaHrOmVZ0u/3lX+f+5vB+vq6/F5XlK8RXdf5/Pwkz3MqlQqapqGqKrPZDFVV0TSNp6en/2P0C9F/Kop8Pa7aAAAAAElFTkSuQmCC"),
"block/calefactor_front_idle.png":(
"82781ea9fa412592628ce258d95416c58509c64e5c0078e75a9ee1adeb3b9d12",
"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABvUlEQVR4nO2SvU4rMRCFP4/t3SWwBIpIJKGhQLz/E1FRoSjJmhivfykQG913uFNNMTpz5psD/0v9Nfv9vhljANBac3d3x2q1Yp5nuq4j58zlcmGaJpRSaK3p+x5ZlJTCGMNms2EYBrTWDMOAiOC9p9aK1poYI601vPdM04T5E9hutzjnGMcREcEYg3OOnDPWWmqt1Frpuo4QAqUUSilXB601Xl5e6PuelBKHw4FSClprQgh47xGR5URrLa21q4D3nvf3d5xzPD09UUohpUStFaUUKSVCCNRayTlzc3OD1voK8e3trc3zTCmFzWbDer3mcDjw/f1NCGHZHGMkxohSitbalcHn5ye1VkSEGCPOOQCmaSLGiIjQWqPruuXkeZ6vDrbbbUspkXNevnJ7e8v9/T0xRo7HI601gGWJiFwdlFKw1hJjxBiDtZZ5nvn6+gJgt9vhnMMYwzAMfHx8/AsxpURrjYeHB8Zx5Pn5eSHd9z2lFB4fH1FKcT6fWa/XWGtRr6+v7XQ6LcSNMb8JEyHnzDAMv4NKISJ0XbekMYSAjOPIarVCa42ILINaa5RSS0L7vudyueCcQ2uN955SCj8O/fUZX+Rb7QAAAABJRU5ErkJggg=="),
"block/calefactor_front_active.png":(
"0af53b6726eb0108b47dcef774e42a3a61fac252b60779ad0ecfadb964f7cd57",
"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABV0lEQVR4nOWRTaoTQRSFv1s/3cYOQeQZHZiZI92GO3DqMsSVvPFbjAOHbwOCCCaaSBIw5rerq66DrkiSDroADxQHinPOvXVKuMCrfqU3wyGv6y1+t2ElkX5IPHcVlX/Im+lYTvXmMmCy3fHr+4z72mD8Ex7FCh88e1swLuVSjru8ODjDl/rAcj5jah7w9OULBmXBfLdjM/naCehEjpzThSrBCM4aRrakNMJ6s2YD/EjpzCN3jwcKlohj60s+OOHb+ief6wMrK2gdkZgAiALqLeCQxlBRILfPelpEQy8ILjr2rmDmLR+dMF0u+BQakrRDgyq1ANYijeJUu084xztta3KABwoEi/L+j69T4jmazJrr6nzaPwIkgcZsDoCiEtu8o6TreqsgICWozTNO2bdHPEhxbYPQrqrHlVM2JhALmsdnvhLQ5MWabIxZFlqWBGh+WvprA/8LfgPQU3ri5g/OJgAAAABJRU5ErkJggg=="),
}
for rel,(expected,encoded) in data.items():
    png=base64.b64decode(encoded,validate=True)
    if hashlib.sha256(png).hexdigest()!=expected:
        raise RuntimeError("Original Calefactor crop hash mismatch "+rel)
    file=dest/rel
    if file.exists():
        prior=file.read_bytes()
        if not prior.startswith(bytes((137,80,78,71,13,10,26,10))):
            raise RuntimeError("Existing Calefactor texture is not PNG "+rel)
        if prior!=png:print("Replacing Calefactor baseline texture with verified original:",rel)
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_bytes(png)

# Original Charge Focus sprite from 1.10.2 16x16 PNG.
source=(base/"original_focus_machinery_charge.b64").read_text().strip()
focus=base64.b64decode(source,validate=True)
if hashlib.sha256(focus).hexdigest()!="2e4c65922386680171844af1a5129c316dba474916bf84fbcebe5bff36e3edbc":
    raise RuntimeError("Original Charge Focus 1.10.2 sprite checksum mismatch")
p=dest/"item/charge_focus.png"
if p.exists():
    prior=p.read_bytes()
    if not prior.startswith(bytes((137,80,78,71,13,10,26,10))):
        raise RuntimeError("Existing Charge Focus sprite is not PNG")
    if prior!=focus:print("Replacing Charge Focus baseline sprite with verified original")
p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(focus)
atlas=base64.b64decode((base/"original_block_calefactor_64x32.b64").read_text().strip(),validate=True)
if hashlib.sha256(atlas).hexdigest()!="47585b2ae38168333afd0a4645ba464603e8e7e7df80afb64c309fe43aa967a4":
    raise RuntimeError("Original full Calefactor block atlas checksum mismatch")
p=dest/"block/calefactor_original_atlas.png"
if p.exists():
    prior=p.read_bytes()
    if not prior.startswith(bytes((137,80,78,71,13,10,26,10))):
        raise RuntimeError("Existing Calefactor atlas is not PNG")
    if prior!=atlas:print("Replacing Calefactor atlas with verified original")
p.write_bytes(atlas)
print("PASS CP5 v0.99b four lossless original Calefactor faces + full atlas + Charge Focus sprite")
