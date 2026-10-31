#!/usr/bin/env python3
"""Install original AM2 Mana Battery and cropped, original Conduit atlas pixels.

Pixels originate from user's ArsMagica2-1.10.2-1.5.1-19.jar.
Original Mana Battery 16px texture is byte-identical; conduit vanilla cube
texture crops are from the original 64x32 custom TESR atlas (16px portions).
Exact model/TESR reconstruction remains a CP14 artwork issue.
"""
from pathlib import Path
import base64,hashlib,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v082_cp4_original_textures.py arsmagica-upstream")
root=Path(sys.argv[1])
folder=root/"src/main/resources/assets/arsmagicalegacy/textures/block"
folder.mkdir(parents=True,exist_ok=True)
textures={
"mana_battery":("b9e09681080bb392616a2d04e5a6e0728fd16bfd5277ef8a65f289e7fc1ec80b",
"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAAsTAAALEwEAmpwYAAAAB3RJTUUH4AcQDCUA2UATLgAAAstJREFUOMtNks2LG3UYxz+/yeRtJpuAwWVd1iJURNr6D3jyphRZKOhN8OLBg0hF8CBKT+5BPSiiPQge1K0geFAoFoVlKRTtutu6uKvWNc3GzTbBJJv3mUwyM18PSYPP6eH5Ps8D3xfkfYkkJFGr1Tg5OUESgYT0FfLW53ir1Zr3Ywn5X4Ak3lgTtX7Azs4vunnzJ3kS734i+tF0+e0PRcMLuX59U9vbWxpJvPTedGYkUR+MqZQOeOzUstLpNF4oM5iIR4o/Akl60bNUSnd59OGHFIYhoWUbJdI8kLGwG40G5b//0tmzT5DP5wGYdLtSpwrFGwYW6d97XKdXlslmswD0ej3t/bpDLIztui62bZNIJLhfyWQSx3GBCJigOOb/lUwmWcgvUCw+OKUwiKHf7rCQtmVZFo7jGAGG7/BHkM2s4ociGHRVKBQwxhiAWquDFQEfvA8BNr1OnW67TgysfQSwSjazyqXPoe0F+IMWB3d2AXj1EoxkYaSvCXieNN8C14AAOA88x2s/wDgHHz8J8A3w/YzEU/i8gN25gk1kSCcAHKAILOEPDVkXxnnwl6Ynwz64bnH2IEHWgiCMpjlYuyzaY3GvWlK59Lsk8fqnmofm5atTvPrPgY4O70gSL74pfGkqYtOPOK6UOb2yJGMMJpU1HX/Mcv4GXW+CnX2GauWIxUJOhUIBLMsAVOsN7GazyeHhXZ05cw7HcQAYjUYKGiXI3zYFx6VS/kMri6dwXRcAz/NUOSwzCSNjpVIpojAiiqK5z3Eck0lnAAExtp1k5hzxLBPdXpdcLjfVYCTR8QLiOFa9Xtd97tJVpGtzLXzf13A4lCTi2cwaA6+8A0qk2Nr6mePjI2LgwkUY6jzwNBcuwhjY3b3NrVvbAKy+Bb9V6qB4naYfIYmNjQ329vaQxP5Rg7C9TnhyhX+HEySxubnJ/v4+kvjzuIlqn/Ef79DEw2/HZ2wAAAAASUVORK5CYII="),
"essence_conduit":("18f4e70c05f5624f3c0e39f24ba501e6ee71eaed3dbc97ca3e0e536a19613c9d",
"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACXUlEQVR4nEWTy1KsQBBED/1keM1TDT/An/LjXRozoQYMDNDdNHAXhtxlLSrqZFZm8v7+viqlWNcV7z11XfN4PHh+fmYcR06nE9ZamqYhyzIAkiQhxogxBlWWJQB939N1HTFGtNbs93uMMVhr2e12LMvCNE1UVUXTNAghkFKiPj4+qKqKaZpomobD4cD5fGaaJqSUhBAwxuCcQ2tNkiTM80zbtmitUVJKiqJgHEeKoqAsS4qiQCnF5+cnAEopAIQQtG1LCGEjU8YY5nnGWsvLywtVVfHz84NSijzP8d6TZRn7/R7vPc45jDGbPJGmKdM04b0nxohzDiklzjmEEBwOB/q+x3vPMAzUdU2aplhryfMc5b0nSRKklByPR3a7HeM4EkJgGAaUUrRty/V6peu6jert7e1XXlEUGGMIIeCc43a7IYQA2Mi89wgheHp6Ik1TpJR8f3//eaWIMdJ1HVprzuczzjmcc2RZRghhQ7bWMs8zIQTyPGcYBgRAjJEsy2jblr7vCSFwuVw4HA4opXDOcTqdmKYJgNfXV7TW5HmOSJKEZVkAOB6PCCG4XC4b+rIs5HkOQFmWOOcIIbAsCyEE1OPx2Jwvy3ILSpZlOOdo25Ysy6jrmvP5jFKK+/2Oc+43G3+pu9/vG1bXdYzjiHOOZVmoqoo8z7ler+z3e6y1/yU0TcO6rpRlybIs/M3DMGy/LoqCGCO73Q5r7UastUbdbrfNg77vKYoC59x25W9hHEfmed6K9ng8MMYgqqpiHEe01kgpsdZSVRXWWv4MjjH+Nk8phBDM88y6rnx9ffEPQVBXIrmlThAAAAAASUVORK5CYII="),
}
for name,(sha,b64) in textures.items():
    file=folder/(name+".png")
    raw=base64.b64decode(b64)
    if hashlib.sha256(raw).hexdigest()!=sha:raise RuntimeError("Original texture changed unexpectedly "+name)
    if file.exists():
        prior=file.read_bytes()
        if not prior.startswith(bytes((137,80,78,71,13,10,26,10))):
            raise RuntimeError("Existing CP4 texture is not PNG: "+str(file))
        if prior!=raw:
            print("CP4 replacing baseline placeholder texture with SHA-verified original:",file)
        else:
            print("CP4 original texture already matches:",file)
    file.write_bytes(raw)
print("PASS CP4 original 1.10.2 PNG battery + original cropped conduit pixels, SHA256 verified")
