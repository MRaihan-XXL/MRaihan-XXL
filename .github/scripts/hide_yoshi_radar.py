"""Hide the radar baked into the 3D contribution SVG — our Scouter radar is the only one."""
from pathlib import Path

target = Path("profile-3d-contrib/profile-custom-ssb.svg")
style = "<style>g:has(> polygon.radar){display:none}</style>"
svg = target.read_text(encoding="utf-8")
if style in svg:
    print("radar already hidden")
else:
    target.write_text(svg.replace("</svg>", style + "</svg>"), encoding="utf-8")
    print("radar hidden")
