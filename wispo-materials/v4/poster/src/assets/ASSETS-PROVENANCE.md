# Image assets of the FusionMind A0 poster

Every figure except Figure 4 is drawn as vector SVG in `poster_final.py`. The files below are the only external assets.

| File | SHA-1 | Source | Use |
|---|---|---|---|
| `flag-kazakhstan.svg` | afc986e83e8d8f0993c1be542565f013a5a532e4 | Wikimedia Commons, "Flag of Kazakhstan.svg", public domain (state symbol). Byte-identical to `sanzhar-2026-12-08b\big\FusionMind-Final-Team-Review\_shared-assets\flag-kazakhstan.svg` | top band, flag slot (vector; element ids prefixed `kz` on embedding) |
| `fusionmind-qr.svg` | e0bfeec85dba58efb7c72e0465c0bea02b8c2dfa | copied unchanged from `v4\qr\` (made by the other chat) | QR-SLOT, vector, 74 mm with quiet zone; decodes to https://fusionmind-wispo.vercel.app |
| `fusionmind-qr.png` | 69ff6e328431d947c2f7f6d621a96a00d338fff2 | copied unchanged from `v4\qr\` | reference only; the poster uses the SVG |
| `legacy-disturbance-1440px.png` | 9c4d1ce15240eb727f146ea6fd3081f5c69b1129 | `v4\poster-brief\inputs\05-figures\`; byte-identical to `_shared-assets\legacy-disturbance.png` in the new package | source of Figure 4 |
| `legacy-disturbance-crop.png` | 9e303e1bb8f038e8012920302c4717d76d740cfa | crop of the file above, pixels (60,228)–(1410,788), 1350 × 560 px, no other change | Figure 4, labelled "Legacy demo · illustrative · not evidence"; about 143 dpi at 240 mm |
| `wispo-2026-event-logo.png` | 0d4134801659f153fb81cd8c441c58f08c6195a3 | copied unchanged from the new package `_shared-assets` | only if `LOGOS_FROM_PACKAGE = True` in `poster_final.py` |
| `iss-organizer-logo.png` | 3540abd74add89c81617cfc2efdbd7b464027e2a | same | only if `LOGOS_FROM_PACKAGE = True`; 340 × 145 px, about 100 dpi at the 84 mm slot width, soft in print: ask the organizers for a vector or larger file |

No stock images, no generated images, no decoration.

**2026-12-10:** `wispo-2026-event-logo.png` and `iss-organizer-logo.png` were removed from the repository: they belong to the event organizers. With `LOGOS_FROM_PACKAGE = True` the build needs them supplied locally again.
