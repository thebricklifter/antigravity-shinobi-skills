---
name: ninja-scroll
description: Interactive jutsu directory, skill inventory, and tactical command reference. Use when the user asks to see their skills, list available jutsus, open the Ninja Scroll, check what Naruto skills are installed, or asks which skill to invoke for a task. Scans local and global skill directories and presents a categorized, scannable reference of the user's custom skill arsenal.
---

# Ninja Scroll: The Master Jutsu Arsenal & Command Index

Unfurl the master scroll to display the user's complete arsenal of custom Shinobi skills. Organize all installed skills by tactical phase so the user can immediately see what each jutsu does, when to summon it, and how the skills chain together across a build lifecycle.

## Core Directives

1. **Live Ground-Truth Discovery:** Never rely solely on a static list. Quickly check `.agents/skills/` (and `~/.gemini/config/skills/` if accessible) to ensure any newly forged custom skills are included in the scroll.
2. **Focus on User's Custom Arsenal:** Prioritize the user's custom local/global skills (the Shinobi suite and any user-authored additions). Do not clutter the scroll with dozens of default system/plugin skills unless the user explicitly asks for built-in skills too.
3. **Tactical Lifecycle Grouping:** Present skills in logical mission order—from ideation and planning, to parallel/vertical execution, to UI polish and stress-testing, to security/integrity audits and GitHub shipping.
4. **Actionable Trigger Reference:** Show the exact `/skill-name` or natural-language trigger phrase alongside a punchy 1-line summary of when to use it.

---

## Execution Protocol

### Step 1: Scroll Inventory Check
- Inspect `.agents/skills/` in the current workspace (and `~/.gemini/config/skills/` if synced globally) to verify all installed custom skills.

### Step 2: Tactical Categorization
Group discovered skills into the core operational phases:
- **👑 Mission Command & Orchestration:** `s-rank-mission`, `ninja-scroll`
- **🧠 Strategy, Recon, Mentorship & Ideation:** `genjutsu`, `sharingan`, `kakashi-sensei`, `shikamaru`
- **⚡ Execution, Swarm, Local Launch & Bug Finishing:** `shadow-clone`, `rasengan`, `kunai`, `summoning-jutsu`
- **✨ Visual Polish & Competency Trials:** `sexy-jutsu`, `chunin-exam`, `byakugan`
- **🛡️ Defense, Internal Affairs & Release:** `anbu-black-ops`, `sand-coffin`, `jiraiya`
- **🎬 PHAC / FFF Cinema, Cel-Shaded Video & Democratic Engines:** `cel-video-engine`, `democratic-ballot-engine`, `cinema-booth-players`, `vision-video-vfx-lab`, `datamosh-glitch`
- **🏺 Hardware, 3D Printing, Foundry, Stonework, Lighting & CAD Studios:** `gothic-stereotomy-stonework`, `two-fluid-mold-foundry`, `architectural-solar-lighting`, `webgl-cad-turntable-studio`
- *(Plus any newly added custom skills discovered in the directory)*

### Step 3: Unfurl the Output Contract
Render the structured Ninja Scroll table and lifecycle workflow guide.

---

## Output Contract

Every Ninja Scroll invocation must follow this exact structure:

```markdown
# 📜 The Forbidden & Master Ninja Scroll

**Installed Custom Jutsus:** [N] Active Skills | **Scope:** [Workspace `.agents/skills/` | Global `~/.gemini/config/skills/`]

---

### 👑 0. Mission Command & Master Orchestration
| Jutsu / Skill | Trigger | Role & Core Superpower | When to Summon |
| :--- | :--- | :--- | :--- |
| **S Rank Mission** | `/s-rank-mission` | End-to-End Mission Commander | Top of a chat—kicks off `Genjutsu` (including Local vs. Public Web & GitHub scope check) and orchestrates the tailored pipeline from start to finish. |
| **Ninja Scroll** | `/ninja-scroll` | Master Jutsu Directory | Displays this categorized command reference of all installed custom skills. |

---

### 🧠 I. Ideation, Recon, Mentorship & Strategic Planning
| Jutsu / Skill | Trigger | Role & Core Superpower | When to Summon |
| :--- | :--- | :--- | :--- |
| **Genjutsu** | `/genjutsu` | Concept-Root & End-State Sparring | Before coding—cuts past minutiae to lock in your true intention, core design trade-offs, and 10/10 ideal end state 1 question at a time until `"Kai"`. |
| **Sharingan** | `/sharingan` | Technical Recon & Pattern Copy | Stuck on a tricky architecture choice—researches real-world patterns, compares tradeoffs & synthesizes a composite strategy. |
| **Kakashi Sensei** | `/kakashi-sensei` | Laid-Back Domain Teacher | Want to learn the current problem area—explains what's going on "underneath the underneath" in Kakashi's voice with mental models & a Bell Test. |
| **Shikamaru** | `/shikamaru` | Master Strategic Planner | Ready to plan—finds the clever 20-line shortcut and builds a step-by-step roadmap for Shadow Clones & Byakugan. |

---

### ⚡ II. Execution, Parallel Swarms, Local Launch & Bug Finishing
| Jutsu / Skill | Trigger | Role & Core Superpower | When to Summon |
| :--- | :--- | :--- | :--- |
| **Shadow Clone** | `/shadow-clone` | Multi-Agent Parallel Swarm | Broad multi-file build—plans 2–3 waves ahead, dispatches parallel worker clones & monitors handoffs. |
| **Rasengan** | `/rasengan` | Relentless Vertical Finisher | Single stubborn bug or failing test—locks onto a binary test anchor and grinds autonomously until green. |
| **Kunai** | `/kunai` | Tactical Micro-Fix Volley | Quick punch list or small tweaks—strikes surgically (<5 lines) with zero ceremony and a 3-line debrief. |
| **Summoning Jutsu** | `/summoning-jutsu` | Zero-Collision Local App Launcher & Port Map | Ready to preview the app—finds an unused port, spins up the local server with a clickable link, and maps what's running on all other local ports. |

---

### ✨ III. Operational Vision, UI Polish & Stress Testing
| Jutsu / Skill | Trigger | Role & Core Superpower | When to Summon |
| :--- | :--- | :--- | :--- |
| **Byakugan** | `/byakugan` | All-Seeing Health & Tracker | Need status clarity—audits chat history, checklists & code to calculate exact % completion and blockers. |
| **Sexy Jutsu** | `/sexy-jutsu` | Visual QA & UI/UX Elegance | Functional but ugly/cluttered UI—screenshots user flows, cuts redundant data, refines copy & polishes theme. |
| **Chunin Exam** | `/chunin-exam` | Intent & Chaos Stress Audit | Pre-ship trial—verifies math/AI/flows actually do what was intended under boundary torture & load. |

---

### 🛡️ IV. Security, Anti-Cheating & GitHub Release
| Jutsu / Skill | Trigger | Role & Core Superpower | When to Summon |
| :--- | :--- | :--- | :--- |
| **ANBU Black Ops**| `/anbu-black-ops`| Internal Affairs Inquisition | Trust check—audits git diffs & logs to catch faked tests, hollow stubs, `@ts-ignore` cheats & leaked secrets. |
| **Sand Coffin** | `/sand-coffin` | Perimeter Security Lockdown | *(Conditional: Public Internet only)* Seals debug routes, fixes IDOR/injection risks, prunes responses & adds rate limits/headers. |
| **Jiraiya** | `/jiraiya` | Release Author & GitHub Ship | *(Conditional: GitHub projects only)* Purges temp files, writes release chronicles, creates clean commits & pushes to GitHub. |

---

### 🎬 V. PHAC / FFF Creative, Cinema & Democratic Engines
| Jutsu / Skill | Trigger | Role & Core Superpower | When to Summon |
| :--- | :--- | :--- | :--- |
| **Cel Video Engine** | `/cel-video-engine` | 3D Cell-Shaded CMYK Halftone & Occluded Wireframe Video Engine | Building 3D cel-shaded videos, glowing architectural wireframes, screenprint bumpers, HAL/CRT IVRs, or procedural 48 kHz soundtracks. |
| **Democratic Ballot Engine** | `/democratic-ballot-engine` | Fairness Docket, Bipolar Top 5/Bottom 5 & Rolling QR Crowd Ballots | Designing participatory voting, balanced review dockets, surgical unopened rebalancing, 30s HMAC QR crowd ballots, or anti-cheat tallies. |
| **Cinema Booth Players** | `/cinema-booth-players` | Online Streaming, Dual-Screen HDMI Booth, Dual-Deck IVR & -19 dBFS Trim | Building HTTP 206/S3 video players, Dual-Screen theater booths, interactive branching video menus, top-subtitle sightlines, or offline showtime kits. |
| **Vision Video VFX Lab** | `/vision-video-vfx-lab` | Non-Destructive Apple Vision Face/Hand VFX & Subtitle OCR | Running APFS-isolated video VFX overlays, 4-point facial/sleeve occlusion mattes, A/B review studios, or burned-in subtitle OCR. |
| **Datamosh & Bitstream Glitch** | `/datamosh` | Real `PyAV/libavcodec` P-Frame Packet Bloom, Dropped-Keyframe Splice & `HEVC 64->8` Quadtree Waterfalls | Applying non-superficial Acid-Grid/Cyan or Neon-Magenta video-codec bitstream datamoshing to proof plates, renders, or animations. |

---

### 🏺 VI. Hardware, 3D Printing, Foundry, Stonework, Lighting & CAD Studios
| Jutsu / Skill | Trigger | Role & Core Superpower | When to Summon |
| :--- | :--- | :--- | :--- |
| **Gothic Stereotomy & Stonework** | `/gothic-stereotomy-stonework` | V7+V11 4-Epoch Gothic Window & Vault Stereotomy (`9` Laws), `SE(3)` LEGO Autofit, 4-Point DLT Homography & 2D CST FEA | Analyzing Gothic cathedrals/tracery, decomposing windows/vaults into `1U=60 mm` cast-stone blocks (`109` ports, `0`-pin Hexalith `Torx` + `Ø1/4"` V-joggles), rectifying skewed photos via DLT homography, or exporting closed 2-manifold `.STL`s. |
| **Two-Fluid Mold Foundry** | `/two-fluid-mold-foundry` | V12.5 Leak-Stop Silicone + GFRC Mold Foundry (29 Laws), Cascade/Concrete Funnels & Zero-Bend M6 Trenches | Designing 3D-printed mother molds for silicone + concrete casting, unpinched cascade funnels & >=50 mm concrete hoppers, T-junction bead/cove seals, 0-deg bolt-action screw trenches, solid-floor captive M6 V-cradles, retro-fit clamps, or 3D vine-tracery space-frames. |
| **Architectural Solar Lighting** | `/architectural-solar-lighting` | 5-Layer Rainwater Shedding, Parabolic White-Reflector Optics & Dusk-to-Dawn Solar Engine | Designing weatherproof outdoor sconces/lanterns (`22°` sills, `360°` drip kerfs, breathable weeps), hidden top-COB white reflectors, zero-waste `2.00"` half-sheet stained-glass cuts, or winter solar Wh budgets. |
| **WebGL CAD Turntable Studio** | `/webgl-cad-turntable-studio` | Zero-CDN WebGL2 360° Fastener/Seal Turntables, Kinematic Cutaways & Anti-Haplography `.STL` Proofs (9 Laws) | Rendering CSP-safe inline `<=430px` 3D exploded studios with full bead/cove, trench & captive-nut fidelity, cross-section fluid/ejector sliders, headless `jsc` verification, `<45 KB` byte-verified diagrams, or `2×`-SSAA `.stl` macro proofs. |

---

### 🔄 The S-Rank Mission Lifecycle
`S Rank Mission` $\rightarrow$ `Genjutsu` *(locks Idea + Local vs. Public Internet + Local vs. GitHub)* $\rightarrow$ `Sharingan` *(if needed)* $\rightarrow$ `Shikamaru` $\rightarrow$ `Shadow Clone` / `Rasengan` / `Kunai` $\rightarrow$ `Byakugan` $\rightarrow$ `Sexy Jutsu` *(if UI)* $\rightarrow$ `Chunin Exam` + `ANBU` $\rightarrow$ `Sand Coffin` *(only if Public Internet)* $\rightarrow$ `Jiraiya` *(only if GitHub)*
```