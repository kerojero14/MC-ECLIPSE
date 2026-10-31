#!/usr/bin/env python3
"""Restore original AM2 Base Essence Core art for both core tiers pending
the exact Pure Core renderer; no invented source art for invisible End Portal.
Original PNG from user's ArsMagica2-1.10.2-1.5.1-19.jar.
"""
import sys,base64,hashlib
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v084_cp3_core_original_textures.py arsmagica-upstream")
folder=Path(sys.argv[1])/"src/main/resources/assets/arsmagicalegacy/textures/item"
folder.mkdir(parents=True,exist_ok=True)
BASE="iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAAsTAAALEwEAmpwYAAAAB3RJTUUH3QoKFQUXozBNjQAAAfRJREFUWMPtlb9LG2Ech59XDgzJEMjUBJIzhXDR4UoX49ammO6dxMVCB7dauzvqXMzUqXTS/6BDGxDplC5ChPaOgPFOyJUKQoaEOJ2DvkcuGL03tnS5z3Lwvrzv8/n+eg9ixYr1nyVUD5Q23t+5365/+HcGJNysVVlIJkN7PwcDWt8OlE1oKnAJXszr/DhzGBzYvtxfqBqCWlU5G2IauPvd8gGKhSwd1wPgpOMCcFrJCyByNrRp4M+XkjjdNHquB2TDB5quf1rJC7NWDUzcpZkoGRiFFwvXQD3Xw+mmAei4HnL9cbHAXPPMj1ramSjRL+Z1nmh2AE6kygAYpSx6rhfA5VdFWpToP9u/ePFH3ETfY9i3AhOJVBk9Z+F006FM0HT9VoQem5iBrdXlYLzG5XTTDPsWQMjMaFMCrJwfB/dMVYKV8+Nb141SNgS3295NQ4ZlGpmH9YBpZJjfq98afSJVJpEqM+xboYZU1b1T8PrtK+b36niNXSHTK2HD/nXtR6dBvgkV7VC07IvpDWzvN5AXrO9ssr6zyUnHDSB22wtFPf4g/bUpOPp6yNOXz5h9pPPujS52PzkTZ1zCR6Pf3m887CneWl3GNDIsra1x+dsB4OMXJppQgUf+F0gT42rZF8H6eL2jwJV+x/fNsyo4VqxYsaSuABFC3z23qn58AAAAAElFTkSuQmCC"
raw=base64.b64decode(BASE)
if hashlib.sha256(raw).hexdigest()!="ab16752e8daecab98828d22241547cb145608014bebf4742b792a2757c225649":
    raise RuntimeError("Original base Essence Core SHA-256 mismatch")
for name in ("base_essence_core","pure_essence_core"):
    f=folder/(name+".png")
    if f.exists():raise RuntimeError("Existing core texture, must inspect before replacing "+name)
    f.write_bytes(raw)
print("PASS original Base Core RGBA PNG copied; Pure uses original Core art provisionally")
