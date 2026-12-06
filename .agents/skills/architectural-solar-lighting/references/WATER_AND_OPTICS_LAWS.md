# Exterior Cast Luminaires — 5-Layer Water Shedding & Indirect White-Reflector Optical Laws

## 1. The 5-Layer Exterior Water & Vapor Architecture
Outdoor concrete and masonry fixtures fail when designers treat concrete like a sealed plastic box (trapping freeze-thaw moisture) or leave flat sills/undersides that wick rainwater into cable ports:

1. **Steep Architectural Sill Slope ($\theta_{\text{sill}} \ge 22^\circ$):**
   Across a deep concrete window reveal ($d_{\text{rev}} = 22\text{ mm}$), drop the sill height forward by $\Delta z = d_{\text{rev}} \tan(22^\circ) \approx 8.9\text{ mm}$ (`Z = 26 -> 17.1 mm`). Rainwater sheds instantly away from the stained-glass bedding joint, and the outward flare automatically creates positive $+Y$ silicone release draft.
2. **`360°` Underside Capillary Drip Kerf (`3.5 mm wide × 3.0 mm deep`):**
   Inset `8.5–12.0 mm` inside the bottom perimeter. Water droplets migrating along the horizontal bottom cannot climb the `3.0 mm` air gap against gravity and fall cleanly before reaching the wall or DC barrel bay. Bevel the `+Y` kerf wall at `45°` when printing the master back-down so `Supports: None` is preserved.
3. **Sloped Internal Cartridge Floor Gutter (`1.0°–1.8°` Rearward Pitch):**
   Inside the removable sub-chassis (`unibody_cartridge`), slope the floor $z_{\text{floor}}(y) = z_{\text{front}} - 0.018\,(y_{\text{front}} - y)$ toward the rear wall.
4. **Breathable Rear Condensation Weep Slots (`3×` at `Y = 0, Z = 0..6 mm`):**
   Diurnal temperature swings pump humid air into any outdoor lamp; `3` rear weep notches drain condensation and equalize pressure while staying shielded behind the wall plane.
5. **Sheltered Bottom Cord Pocket + Self-Fusing Silicone Tape + Penetrating Sealer:**
   Recess the `5.5 × 2.1 mm` screw-terminal female barrel adapter `9 mm` up into the underside (`X = -58, Y = 25`), wrap exterior barrel connections in `1"` `XFasten` self-fusing silicone tape with a downward drip loop, and treat `72h`-dry concrete with `2` coats of breathable `Miracle Sealants 511 Impregnator` (siloxane/fluoropolymer pore liner that blocks liquid water while allowing vapor out and preserving a dead-matte stone look).

## 2. Parabolic Matte-White Integrating Reflector & Sightline Baffle Math
To illuminate transparent `3 mm` stained glass evenly from a single top-mounted `10 mm` COB LED strip with **zero visible LED bar hotspot**:
- **Sightline Baffle Condition:** Place the COB strip face-down/angled inside a ceiling channel at $z_{\text{LED}} \ge z_{\text{arch\_peak}} + 1.5\text{ mm}$ behind a front lip dropping to $z_{\text{arch\_peak}} + 1.5\text{ mm}$. Every exterior line of sight through the arch ($z \le z_{\text{arch\_peak}}$) intersects only the curved white rear reflector, never the emitter!
- **Parabolic Diffuse Reflector Wall:** Place a Matte-White curved reflector wall `32–38 mm` behind the glass:
  $$y_{\text{refl}}(z) = y_{\text{mid}} + k\,(z - z_{\text{mid}})^2, \qquad k \approx 0.0024\text{ mm}^{-1}$$
  curving slightly forward at top and bottom so lower window regions intercept higher solid angle from the top COB strip, delivering uniform luminance from sill to crown.
