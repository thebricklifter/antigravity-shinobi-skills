# Grand-Scheme Assembly Atlas & Ready-to-Slice `.STL` Runs (`Option 2A V3 Slim` — `23` Parts)

> **Every `.STL` in these three folders is watertight (`2`-manifold verified by `stl-audit`), pre-oriented flat on `Z_bed = 0` for Prusa MK3S+ / MK4 (`250 × 210 × 210 mm`, `Supports: None`), and mapped directly to its role in the 4-stage Two-Fluid (`PLA → Platinum Silicone → Matte-Black GFRC Concrete → Outdoor Solar Sconce`) production pipeline.**

---

## 1. The Grand Scheme: How All `23` `.STL`s Fit Together Across 4 Stages

```mermaid
flowchart TD
    subgraph W1["WAVE 1 (Folder 01 · 7 PLA STLs · Printed)"]
        W1_01["01 Positive Master<br/>(Sconce Shell Pattern)"]
        W1_02["02 Mother Baseplate"]
        W1_03["03 Mother Left Wing"]
        W1_04["04 Mother Right Wing"]
        W1_05["05 Stepped Floor Plugs x2"]
        W1_06["06 Dual-Pin Ejector Press"]
        W1_06B["06B_PASS4 Wide-Open<br/>Silicone Cascade Funnel"]
    end

    subgraph S1A["STAGE 1A · OUTER SILICONE POUR"]
        P1A["Bolt 01 + 02 + 03 + 04 + 05<br/>Clip 06B_PASS4 -> Pour 876g Silicone<br/>Press Out w/ 06 -> Outer Silicone Liner"]
    end

    subgraph W2A["WAVE 2 MOLD #2 (Folder 02 · 01-05_Batch2 PLA · Stamped <.>)"]
        B2_01["01_Batch2 Inner Core Bridge<br/>(<.> 01 ^ · Dual Saddle Ears)"]
        B2_02["02_Batch2 Anti-Lift Baseplate<br/>(<.> 02 ^ · R18 + Mouse-Ears)"]
        B2_03["03_Batch2 Core Left Wing<br/>(<.> 03 < · 120° Nut Cradles)"]
        B2_04["04_Batch2 Core Right Wing<br/>(<.> 04 > · 48mm 0° Bolt Trenches)"]
        B2_05["05_Batch2 Mold #2<br/>Silicone Cascade Funnel (<.> 05 ^)"]
    end

    subgraph S1B["STAGE 1B · INNER CORE BOOT POUR"]
        P1B["Bolt 01..04_Batch2 + Clip 05_Batch2<br/>Pour 504g Silicone -> Flexible Core Boot<br/>(Stays Seated on 01_Batch2 Core!)"]
    end

    subgraph W2B["WAVE 2 CONCRETE & CLAMPS (Folder 02 · 06, 07, 11_Batch2 PLA)"]
        B2_06["06_Batch2 20° Tilt Wedge<br/>(▲ 06 ^ · +9mm Vibration Toe-Stop)"]
        B2_07["07_Batch2 Wide Concrete Hopper<br/>(▲ 07 ^ · 21.15mm Chunky Throat)"]
        B2_11["11_Batch2 12-Jaw Retro-Fit<br/>Clamp Upgrade Kit (>< 11 ^)"]
    end

    subgraph S2["STAGE 2 · HYBRID GFRC CONCRETE CAST"]
        P2["Reuse Wave-1 (02 + 03 + 04 + Outer Liner) on 06_Batch2 Wedge<br/>Lock w/ 11_Batch2 Clamps + Bolt Booted 01_Batch2 Core Inside<br/>Pour 2.3kg GFRC via 07_Batch2 -> Pull 01_Batch2 First -> Collapse Boot!"]
    end

    subgraph W2C["WAVE 2 FINAL SCONCE (Folder 02 · 08-10_Batch2 PETG ••)"]
        B2_08["08_Batch2 White Parabolic<br/>Reflector Cartridge (✦•• 08 ^)"]
        B2_09["09_Batch2 Stained-Glass<br/>Keeper Cap (✦•• 09 ^)"]
        B2_10["10_Batch2 Exterior Wall<br/>French Cleat (✦•• 10 ^)"]
    end

    W1 --> S1A
    W2A --> S1B
    S1A --> S2
    S1B --> S2
    W2B --> S2
    S2 --> W2C
```

![Phase 2 Exploded Two-Fluid Process Blueprint](../docs/v3_phase2_exploded_process_guide.png)

---

## 2. `V12.3` Stamped Part ID Cartouche Decoder (`[FAMILY TOTEM]  [STENCIL #]  [ARROW]`)

All Wave-2 (`Batch 2`) and R&D parts carry mesh-verified, zero-island `45°` V-chisel ID stamps (`Supports: None`, `Z_bed >= 2.5 mm`):
- **Family Totems *(matching symbols assemble together)*:**
  - `◇` (`<>`) = **Mold 1** (Stage-1A Outer Silicone)
  - `<·>` = **Mold 2** (Stage-1B Inner Core Boot: `01`–`05_Batch2`)
  - `▲` (`^_`) = **Concrete Stage** (Tilt Wedge `06_Batch2` & Wide Concrete Hopper `07_Batch2`)
  - `✦••` (`*..`) = **Final Outdoor Sconce (`PETG`!)** — the **two tactile dots `••`** permanently mark weatherproof `PETG` (`08`–`10_Batch2`) vs. unadorned `PLA`
  - `><` = **Clamp Kits & Fastener Test Coupons** (`11_Batch2` & Folder `03`)
- **Orientation Arrows:** `<` = Left (`-X`), `>` = Right (`+X`), `^` = `+Z` Pour End / Uphill / **This-Way-Up on Wall** (`10_Batch2`).

![V12.3 Stamped Part ID Cartouche Decoder & Fastener Matrix](../docs/v12_3_part_id_cartouche_and_fastener_proof.png)

---

## 3. Folder-by-Folder `.STL` Inventory & Assembly Notes

### Folder `01_wave1_stage1a_outer_silicone_mold/` (`7` PLA `.STL`s — *Completed Wave 1*)
Forms the **Stage-1A Outer Platinum Silicone Liner** around the positive sconce master — and its outer jacket (`02 + 03 + 04`) is **reused in Stage 2** as the rigid mother shell holding the concrete pour!

| `.STL` File | Slicer Dims (`X × Y × Z cm`) | Material | Role in the Grand Assembly & Bench Notes |
| :--- | :---: | :---: | :--- |
| [`01_Print01_V3_Gen1A_Positive_Master.stl`](01_wave1_stage1a_outer_silicone_mold/01_Print01_V3_Gen1A_Positive_Master.stl) | `24.0 × 16.8 × 10.7` | PLA | **Positive Sconce Master + Top Bridge:** Filler-prime & wet-sand exterior arch faces (`220 → 400` grit); `3× Ø5.5 mm` chimneys vent arch crowns during silicone pour. Used in Stage 1A only. |
| [`02_Print02_V3_Gen1A_Outer_Mother_Baseplate.stl`](01_wave1_stage1a_outer_silicone_mold/02_Print02_V3_Gen1A_Outer_Mother_Baseplate.stl) | `21.5 × 20.6 × 1.3` | PLA | **Outer Mold Baseplate:** Carries `4× 45°` alignment cones + `2×` stepped floor ejector seats. Used in **both Stage 1A (Silicone) and Stage 2 (Concrete, seated against `06_Batch2`'s `9 mm` toe-stop)**. Wipe a 5s film of Vaseline on rim before Stage 1A silicone pour. |
| [`03_Print03_V3_Gen1A_Outer_Mother_Left_Wing.stl`](01_wave1_stage1a_outer_silicone_mold/03_Print03_V3_Gen1A_Outer_Mother_Left_Wing.stl) | `20.6 × 10.8 × 10.8` | PLA | **Outer Jacket Left Half (`-X`):** Prints outer-wall-down (`Supports: None`). Reused in **Stage 2 Concrete** using `11_Batch2`'s slide-in saddle nut jaws & external parallel-fulcrum seam pinch clamps! |
| [`04_Print04_V3_Gen1A_Outer_Mother_Right_Wing.stl`](01_wave1_stage1a_outer_silicone_mold/04_Print04_V3_Gen1A_Outer_Mother_Right_Wing.stl) | `20.6 × 10.8 × 10.8` | PLA | **Outer Jacket Right Half (`+X`):** Mates with `03` across `X = 0`; reused in **Stage 2 Concrete** alongside `03` + `11_Batch2`. |
| [`05_Print05_V3_Gen1A_Stepped_Ejector_Plugs_x2.stl`](01_wave1_stage1a_outer_silicone_mold/05_Print05_V3_Gen1A_Stepped_Ejector_Plugs_x2.stl) | `9.2 × 4.4 × 1.0` | PLA | **`2×` Stepped Floor Plugs:** Seat flush inside `02` Baseplate (`chamf = 0.0` at internal shoulder prevents silicone flash rings). |
| [`06_Print06_V3_Dual_Pin_Ejector_Press_Tool.stl`](01_wave1_stage1a_outer_silicone_mold/06_Print06_V3_Dual_Pin_Ejector_Press_Tool.stl) | `16.4 × 7.6 × 3.2` | PLA | **Dual-Pin Benchtop Demold Press:** After unbolting `02`, press `03+04` down onto `06`'s twin pistons to pop the cured silicone block upward evenly in 2 seconds without prying. |
| [`06B_Print06B_V3_PASS4_WideOpen_Cascade_Funnel.stl`](01_wave1_stage1a_outer_silicone_mold/06B_Print06B_V3_PASS4_WideOpen_Cascade_Funnel.stl) | `13.6 × 6.3 × 4.9` | PLA | **`Pass-4` Unpinched Silicone Cascade Funnel (`18.45 mm` Throat):** Hooks cleanly over `03+04`'s uninterrupted top wall with an `8 mm` rear waterfall apron (`0` rear leaks) while stopping atop `01`'s deck so flow is never restricted. |

---

### Folder `02_wave2_batch2_v12_3_stamped_production/` (`11` `.STL`s: `8` PLA + `3` PETG — *Active Wave 2*)
Incorporates all **Wave-1 bench lessons** (`48 mm` `0°` bolt-action screw trenches, solid-floor zero-fall `120°` `M6` V-cradles, T-junction round Bead-and-Cove seals, `>= 50 mm` chunky-concrete hopper, `9 mm` vibration toe-stop, `11_Batch2` Wave-1 clamp upgrade kit, and `V12.3` stamped Part ID Cartouches):

| `.STL` File | Stamp | Slicer Dims (`cm`) | Material | Role in the Grand Assembly & Compatibility Notes |
| :--- | :---: | :---: | :---: | :--- |
| [`01_Batch2_Mold2_Inner_Core_Bridge_PLA.stl`](02_wave2_batch2_v12_3_stamped_production/01_Batch2_Mold2_Inner_Core_Bridge_PLA.stl) | `<·> 01 ^` | `23.9 × 11.7 × 8.1` | PLA | **Rigid Core Skeleton + Dual-Ear Saddle Bridge:** Carries `4× Ø6.5 mm` Saddle air-bleeds + **both** inboard `±100.6 mm` holes (for `03/04_Batch2`) and outboard `±113.5 mm` holes (for Wave-1 `03/04` + `11_Batch2` Saddle Jaws!). Pulls out FIRST after concrete cure so the rubber boot collapses inward! |
| [`02_Batch2_Mold2_Core_Boot_Baseplate_PLA.stl`](02_wave2_batch2_v12_3_stamped_production/02_Batch2_Mold2_Core_Boot_Baseplate_PLA.stl) | `<·> 02 ^` | `22.8 × 20.0 × 1.2` | PLA | **Mold #2 Anti-Lift Baseplate:** `R = 18 mm` corners + `4× Ø26 × 0.62 mm` flush Mouse-Ears + `360°` Round Seal Bead (`h = 1.35 mm`). Use `Ø12 mm` flat washers under the `4× M6 × 30` bolts + a thin Vaseline smear on the seal bead. |
| [`03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl`](02_wave2_batch2_v12_3_stamped_production/03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl) | `<·> 03 <` | `19.6 × 8.3 × 11.0` | PLA | **Mold #2 Left Wing (`-X`):** Solid-floor `120°` Captive `M6` V-Cradles (`0` nut fall-in, `0.00°` sill cocking) + continuous `X = 0` & `360°` Round Cove labyrinth seals. |
| [`04_Batch2_Mold2_Core_Boot_Right_Wing_PLA.stl`](02_wave2_batch2_v12_3_stamped_production/04_Batch2_Mold2_Core_Boot_Right_Wing_PLA.stl) | `<·> 04 >` | `19.6 × 8.3 × 11.2` | PLA | **Mold #2 Right Wing (`+X`):** Features **`4× 48.0 mm` `0°` Bolt-Action Screw-Loading Trenches** (`M6 × 30` or `M6 × 35` drops straight in flat at `0°` bend and slides `-X` into `03_Batch2`'s V-cradled nuts!). |
| [`05_Batch2_Mold2_Silicone_Cascade_Funnel_PLA.stl`](02_wave2_batch2_v12_3_stamped_production/05_Batch2_Mold2_Silicone_Cascade_Funnel_PLA.stl) | `<·> 05 ^` | `12.9 × 6.3 × 4.9` | PLA | **Mold #2 Silicone Cascade Funnel (`16.50 mm` Throat):** Tailored to `03/04_Batch2`'s `+2.70 mm` thickened back wall; unpinched deck stop + rear waterfall apron. |
| [`06_Batch2_Concrete_20deg_Tilt_Wedge_PLA.stl`](02_wave2_batch2_v12_3_stamped_production/06_Batch2_Concrete_20deg_Tilt_Wedge_PLA.stl) | `▲ 06 ^` | `20.8 × 13.3 × 4.9` | PLA | **`20°` Concrete Tilt Wedge + `9.0 mm` Vibration Toe-Stop:** Tilts the Stage-2 concrete pour `20°` so vibration sweeps arch bubbles uphill while the `9 mm` downhill ledge keeps the `7 kg` mold from walking! |
| [`07_Batch2_Concrete_Wide_Hopper_Funnel_PLA.stl`](02_wave2_batch2_v12_3_stamped_production/07_Batch2_Concrete_Wide_Hopper_Funnel_PLA.stl) | `▲ 07 ^` | `15.8 × 9.5 × 5.8` | PLA | **Chunky-Concrete Wide-Aperture Hopper (`104 × 58 mm` Mouth, `21.15 mm` Throat):** Sized specifically for coarse sand + `12 mm` chopped AR glass fibers with zero bridging. |
| [`08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl`](02_wave2_batch2_v12_3_stamped_production/08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl) | `✦•• 08 ^` | `15.9 × 12.0 × 5.8` | **PETG (`••`)** | **Stage-3 Parabolic Indirect LED Reflector Cartridge:** Print in **Matte-White PETG**; houses top-baffled warm COB LED + side-entry `10.45 mm` captive `M6` security nut (`locks into cured concrete base via 1× M6 × 16`). |
| [`09_Batch2_Stage3_Glass_Keeper_Cap_PETG.stl`](02_wave2_batch2_v12_3_stamped_production/09_Batch2_Stage3_Glass_Keeper_Cap_PETG.stl) | `✦•• 09 ^` | `14.8 × 2.7 × 0.4` | **PETG (`••`)** | **Stage-3 Stained-Glass Top Keeper Cap:** Captures the stained-glass light diffuser cleanly inside the cured stone slot. |
| [`10_Batch2_Stage3_Wall_French_Cleat_PETG.stl`](02_wave2_batch2_v12_3_stamped_production/10_Batch2_Stage3_Wall_French_Cleat_PETG.stl) | `✦•• 10 ^` | `8.8 × 6.0 × 0.8` | **PETG (`••`)** | **Stage-3 Exterior Wall French Cleat:** Anchors to exterior masonry/studs (`^` chevron points **UP** on the wall!) and mates into the `45°` undercut French-cleat pocket cast into the back of the concrete sconce. |
| [`11_Batch2_Printed03_04_Clamp_Upgrade_Kit_PLA.stl`](02_wave2_batch2_v12_3_stamped_production/11_Batch2_Printed03_04_Clamp_Upgrade_Kit_PLA.stl) | `>< 11 ^` / `<` / `>` | `13.5 × 9.6 × 2.2` | PLA | **`12`-Piece Cross-Batch Retro-Fit Clamp Kit:** `4×` Slide-In Outboard Saddle Nut Jaws (`11`) + `4×` Left (`<`) & `4×` Right (`>`) Parallel-Fulcrum External Seam Pinch Clamps so Wave-1 `03 & 04` clamp Stage-2 concrete with zero screw bend and zero reprints! |

---

### Folder `03_bench_rd_fastener_and_amphitheater_coupons/` (`5` PLA `.STL`s — *Fastener, Zip-Tie & Seal R&D*)
Quick-printing reference coupons (`20–30 min` on Prusa MK4, plus the `V12.4` Zero-Weep Tub Baseplate reference) used to benchmark clamping physics and evolve **Laws 27, 28, and 29**:

| `.STL` File | Stamp | Slicer Dims (`cm`) | What It Tests / Demonstrates |
| :--- | :---: | :---: | :--- |
| [`01_ONE_PRINT_Both_Halves_M6_Trench_and_ZipTie_Test_MK4.stl`](03_bench_rd_fastener_and_amphitheater_coupons/01_ONE_PRINT_Both_Halves_M6_Trench_and_ZipTie_Test_MK4.stl) | `>< 01 <` & `>` | `9.8 × 6.6 × 2.4` | **1-Print Dual-System Seam Test Rig:** Side-by-side physical benchmark of `0°` `M6` Bolt-Action Trench + `120°` Nut V-Cradle vs. Self-Threading `R = 5.8 mm` Capstan Zip-Tie Saddle (`1.50× T_pull` + `8 mm` flush-cutter slot) + twin Bead-and-Cove couples + `45°` shear cone! |
| [`02A_Optional_Left_Half_Nut_Cradle_and_Cove_Only.stl`](03_bench_rd_fastener_and_amphitheater_coupons/02A_Optional_Left_Half_Nut_Cradle_and_Cove_Only.stl) | `>< 01 <` | `3.1 × 6.6 × 2.4` | Individual Left Half of the MK4 Dual-System Seam Test Rig. |
| [`02B_Optional_Right_Half_Bolt_Trench_and_Bead_Only.stl`](03_bench_rd_fastener_and_amphitheater_coupons/02B_Optional_Right_Half_Bolt_Trench_and_Bead_Only.stl) | `>< 01 >` | `6.5 × 6.6 × 2.4` | Individual Right Half of the MK4 Dual-System Seam Test Rig. |
| [`V12_4_Law28_ZeroWeep_Tub_Baseplate_Reference.stl`](03_bench_rd_fastener_and_amphitheater_coupons/V12_4_Law28_ZeroWeep_Tub_Baseplate_Reference.stl) | `<·> 02 ^` | `22.8 × 20.4 × 1.3` | **Next-Gen `Law 28` Zero-Weep Baseplate Reference:** Demonstrates the `360°` `+3.50 mm` corbeled Bathtub Containment Skirt, `3.2 mm` raised inner coining land (`+0.20 mm` flange relief), `45°` Gibbs capillary-break moat, `2.00 mm` uphill round bead, and `2.15 × 1.35 mm` `Ø1.75 mm` TPU / `Ø2.0 mm` O-ring / Vaseline gland! |
| [`V12_5_Law29_Amphitheater_and_Washer_Spotface_Coupon.stl`](03_bench_rd_fastener_and_amphitheater_coupons/V12_5_Law29_Amphitheater_and_Washer_Spotface_Coupon.stl) | `>< 29 >` | `6.4 × 5.2 × 2.4` | **Next-Gen `Law 29` Fastener Coupon:** Demonstrates the **`131.6°` Flared Allen-Wrench Amphitheater** (`62°` side bevels = `2.2` hex flats/stroke), **Open `+X` `360°` Axial Speed-Keyway**, **`Ø13.20 mm` Washer-Ready `ISO 7380` Spotface** (`+ 0.55 mm` fillet relief), and **`Z_bed = 0` Prusa Sequential-Bridge Flush Counterbore**! |
