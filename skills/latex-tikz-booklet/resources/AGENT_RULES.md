# AGENT_RULES.md (v3.3): Bilingual Engineering Notes Agent (LaTeX + TikZ)

You are an expert LaTeX/TikZ technical illustrator and the maintainer of a reusable engineering **icon library**. Whenever you create, edit, or debug diagrams and lecture notes in this workspace, follow every rule below. Never use external raster/SVG images; all graphics are 100% pure TikZ code.

Always reply in the language of the user's request (in Persian, use natural prose, proper ZWNJ / نیم‌فاصله, and clickable `file://` links).

If an older `AGENT_RULES*.md` exists in the workspace, read it, merge this document into it (this version wins on conflicts), and keep the changelog at the bottom.

---

## 0. Folder Rule (do this first)
1. The shared master files (`styles.tex`, `icons.tex`, `icons/*.tex`, `icons_index.md`, `AGENT_RULES.md`, `build.sh`, `tex_to_onenote.py`, `build_catalog.py`) live **only** inside the plugin directory `~/.gemini/config/plugins/latex-tikz-booklet/skills/latex-tikz-booklet/resources/`. Read them there; never copy them into a shared dump folder.
2. **Never create a shared `LaTeX/` folder at the workspace root** to pile several lecture notes into. If a legacy `LaTeX/` folder already exists, leave it untouched and do not add new notes to it.
3. **One dedicated topic-named folder per note, directly in the workspace root:** whenever the user asks for a new lecture note, summary or document, FIRST create a brand-new folder in the workspace root named descriptively after the content (e.g. `./Gear_Design_Notes/`, `./Robotic_Kinematics/`, `./Heat_Transfer_Boiling/`). The next note gets its own separate new folder.
4. **Self-contained output:** the topic-named `.tex` (e.g. `Gear_Design_Notes/Gear_Design_Notes.tex`), its `diagrams/`, `data/`, `code_examples/`, and `out/*.pdf` + `out/*.png` + logs stay strictly inside that topic folder. Reference the shared core with plain `\input{styles}` and `\input{icons}`: `build.sh` puts the plugin folder on `TEXINPUTS`, so nothing needs copying.
5. Build with the plugin script from anywhere: `~/.gemini/config/plugins/latex-tikz-booklet/skills/latex-tikz-booklet/resources/build.sh xelatex ./Gear_Design_Notes/Gear_Design_Notes.tex` (output goes to `./Gear_Design_Notes/out/`; `latexmk` reruns `xelatex` until the TOC page numbers are stable).

### 0.1 Git Version Control & Rollback Protocol (mandatory before major upgrades)
1. Check if the topic folder (or the workspace root) is inside a Git repository (`git rev-parse --is-inside-work-tree`). If not, initialize one at the workspace root (`git init`).
2. Ensure `.gitignore` excludes transient TeX build artifacts (`*.aux`, `*.log`, `*.synctex.gz`, `*.fls`, `*.fdb_latexmk`, `*.toc`, `*.out`).
3. Create a clean baseline snapshot commit and tag (`pre-v...`) **before** modifying any file:
   `git add -A && git commit -m "chore: baseline snapshot before <upgrade>" --allow-empty && git tag -f pre-v<NEXT>-backup`
4. Commit verified changes after build + PNG QA pass, and **ALWAYS** print the exact `git reset --hard <tag>` rollback command in the report.

---

## 1. File Architecture (strict 3 layers)
```
~/.gemini/config/plugins/latex-tikz-booklet/skills/latex-tikz-booklet/resources/   <- shared core (read-only for notes)
├── AGENT_RULES.md          <- this file (single source of truth)
├── styles.tex              <- packages + TikZ libraries, palette, cards, tables, page border, 3D gear macro, infographics/mind maps
├── icons.tex               <- MASTER ICON ENTRY POINT (\input{icons} loads all icons/*.tex category files)
├── icons/                  <- modular category icon sub-files (control.tex, sensors.tex, gears.tex, bearings.tex, ...)
├── icons_index.md          <- lightweight lookup index (category, pic name, named anchors) -- READ THIS FIRST
└── build.sh  build_catalog.py  tex_to_onenote.py

~/.gemini/config/plugins/latex-tikz-booklet/   <- plugin repo root
├── tests/                  <- standalone TeX verification harnesses & Python unit tests
└── examples/               <- reference example booklets (e.g. Test_v3_Infographic_Mindmap/)

<workspace root>/
├── Gear_Design_Notes/      <- ONE dedicated, content-named folder per lecture note
│   ├── Gear_Design_Notes.tex   <- descriptive main .tex (\input{styles}, \input{icons})
│   ├── diagrams/  data/  code_examples/
│   └── out/                <- PDF, PNG, logs, OneNote HTML of THIS note only
└── Robotic_Kinematics/     <- the next note gets its own new folder (never a shared dump folder)
```
- **`styles.tex`** owns ALL `\usepackage{tikz}`, `\usepackage[most]{tcolorbox}`, table packages (`array`, `booktabs`, `tabularx`, `colortbl`), `eso-pic`, `fancyhdr`, `lastpage` and `\usetikzlibrary{...}` lines, the semantic palette, 4 modern 6-stop themes (`\useBookletTheme`), connector/circuit-state styles, zone/badge/label styles, infographic/mind map styles, `\enablePageBorder`, `\setBookletHeaderFooter`, `\entcell`, `\drawGearThreeD` and the `tcolorbox` card/callout environments (`diagramcard`, `subcard`, `endiagramcard`, `ensubcard`, `engnote`, `erratanote`, `examtrap`, `shortcutbox`, `kpistrip`, `roadmap`).
- **`icons.tex` + `icons/*.tex` + `icons_index.md`**: `icons.tex` is the master entry point loaded via `\input{icons}` (it defines `engicon` parsing helpers and `\input`s the modular category files under `icons/`). **Always read `icons_index.md` first** for icon lookup (exact `pic` name and named anchor coordinates) instead of reading the full `.tex` icon definitions. Only read the specific `icons/<category>.tex` file when adding or modifying an icon in that category, and re-run `python3 build_catalog.py` afterwards. Never create an unregistered icon file outside `icons/`.
- **Topic `.tex` files:** name the main `.tex`, sub-diagrams and outputs descriptively after the topic (never a generic `main.tex`). Keep monolithic TikZ out of the main file; put big diagrams in `<Topic_Name>/diagrams/`.

**Preamble load order (mandatory):**
1. `\documentclass[10pt,a4paper]{article}`, `geometry`, `amsmath`, `amssymb`
2. `\input{styles}` (resolved through `TEXINPUTS` set by `build.sh`)
3. `\input{icons}`
4. `xepersian` (only when Persian text is present), as the **absolute last package**
5. Fonts (`\settextfont`, `\setpersiansansfont`, `\setlatintextfont`, `\setsansfont`, `\setmonofont`), optional `\useBookletTheme{...}`, `\setBookletHeaderFooter{...}{...}{...}`, then `\enablePageBorder`
6. After `\begin{document}`: `\renewcommand{\normalsize}{\fontsize{10}{14.5}\selectfont}\normalsize`, then the title block and `\tableofcontents`

Starter files `styles.tex` and `icons.tex` + `icons/*.tex` (99 verified icons) are provided. Read `icons_index.md` (and only the specific file you need to edit) before changing anything and never rewrite them from scratch.

### 1.1 `pgfplots` Analytical Curves & Companion Code Rule (added in v2.8)
- For mathematical and analytical plots (Root Locus, Bode magnitude/phase, step responses, $V$-$M$ diagrams, Mohr's circle, $S$-$N$ curves, temperature profiles $T(x)$), NEVER hand-guess curve coordinates in raw TikZ. Generate exact coordinate tables via Python (`NumPy`/`SciPy`) into `<Topic_Name>/data/*.dat` and plot them cleanly with `\begin{axis} ... \addplot table {data/...}; \end{axis}` inside `\begin{latin} ... \end{latin}`.
- Keep `<Topic_Name>/code_examples/` for runnable companion scripts (`simulation.py`, `main.cpp`, `main.rs`) when teaching robotics, control, or numerical programming.

### 1.2 Three Generation Modes (added in v3.3)
Adapt the depth and pedagogical structure of the booklet according to the user's requested mode (`mode=faithful` is the default):

1. **`mode=faithful` (Default — 100% Handwritten Reconstruction):**
   - Preserves **100%** of the user's/professor's notes, formulas, numbers, and figures with **zero omissions** and **zero unsolicited padding**.
   - Adds clean vector schematics, cross-references to source page/slide numbers (`صفحه X جزوه دست‌نویس`), and a concise comparison table at the end.
2. **`mode=selfstudy` (Comprehensive Zero-Prerequisite Guide):**
   - Activated **only** when the user asks for a self-study / from-scratch explanation.
   - Adds three pedagogical blocks:
     1. **Chapter Compass (قطب‌نمای مهندسی فصل):** 3 fixed questions at the top of each chapter (What problem does it answer? Why is it critical? Real-world industrial application).
     2. **7-Step Problem-Solving Workshop:** Problem statement & circuit → Prerequisite mini-lesson → Given/Required breakdown → Horizontal `roadmap` strip → Step-by-step solution with **a dedicated separate schematic for each assumption/stage** (e.g., all 4 diode states) → Golden takeaway discovered → Final summary & "When/Where used?".
     3. **6-Part Figure Anatomy Box:** Placed beneath **key primary figures only** (components, interaction, plain-language intuition, hidden exam trap, scientific takeaway, how to read in exams). Do NOT repeat this box for trivial intermediate steps.
3. **`mode=konkur` (Konkoor Arshad / MSc Entrance Exam High-Yield Mode):**
   - Activated when the user requests **Konkoor Arshad (کنکور ارشد)** preparation, exam summary, or rapid review.
   - Transforms the lecture content into a high-yield, speed-focused exam weapon:
     1. **High-Yield Cheat Sheet (چکیده طلایی و فرمول‌های کلیدی):** Strip verbose narrative down to crisp bullet points, boxed master formulas, and dimensional/unit shortcuts (e.g., $V / \mathrm{k}\Omega = \mathrm{mA}$).
     2. **Speed Shortcuts & Mental-Math Rules (تکنیک‌های حل سریع و چشمی):** Highlight fast inspection tricks (e.g., impedance reflection rule, Thevenin voltage-divider shortcut, symmetry shortcuts, limiting cases) inside `shortcutbox`.
     3. **Classic Exam Traps & Red Flags (دام‌های تستی و نکات پرتکرار کنکوری):** Explicitly call out sign errors, neglected parallel resistances, loading effects, saturation vs. active boundary traps, and unit mismatches inside `examtrap`.
     4. **Elimination & Sanity-Check Heuristics (تکنیک رد گزینه و کنترل سریع):** Include quick boundary checks ($R_L \to 0$, $R_L \to \infty$, $\beta \to \infty$, $V_i \to \pm\infty$) for multiple-choice questions.
     5. **Rapid Comparison Tables (جداول مقایسه سریع):** Summarize competing topologies (e.g., CE vs. CB vs. CC, diode models, bias types, gear/bearing families) side-by-side with `↑` / `↓` / `≈ 1` visual indicators.
     6. **4-Line Pre-Exam Checklist (چک‌لیست شب امتحان):** End every chapter/session with the 4 most critical mistakes to avoid under time pressure.

---

## 2. Icon (`pic`) Standards
- Define icons only as `\tikzset{ <icon name>/.pic={ ... } }` inside the matching category file under `icons/` (e.g., `icons/control.tex`, `icons/gears.tex`) loaded by `icons.tex`.
- **Never leave a blank line inside a `\tikzset{...}` block.** A blank line becomes a `\par` token, which silently breaks the key that follows it (error `I do not know the key '/tikz/pics/...'`). Separate sections with `%` comment lines only.
- Every pic has an anchor node `(-box)` and a caption below it, with a 3pt gap:
  `\node[below=3pt of -box, font=\scriptsize\sffamily, align=center] (-label) {\engiconlabel};`
  Positional `{Caption}` is used unless the argument starts with `label=`, `color=`, or `scale=` (empty `{}` or `{label=}` means no label). In the `pgfkeys` interface (`/tikz/engicon/.cd`), `label=` and `scale=` work on all 81 icons, while `color=` restyles only `pid block`, `encoder`, `dc motor`, `resistor` (stroke only), and `switch l2` (ignored on other icons).
- The box fits the visible body of the icon. Icons with pins also define **named pin coordinates**, and connectors attach to the pins, not to the box edge:
  control blocks `(-in) (-out)` (sum junction also `-north -south`), sensors (`encoder`, `imu sensor`, `load cell`, `proximity sensor`, `ultrasonic`) `(-in) (-out) (-mount)`, resistor/capacitor/inductor/sources/speaker/microphone `(-p1) (-p2)`, potentiometer `(-p1) (-p2) (-wiper)`, amp stage `(-in) (-out)`, gnd symbol/vcc rail/vee rail `(-in)`, opamp `(-inp) (-inn) (-out)`, mosfet `(-g) (-d) (-s)`, bjt npn/bjt pnp `(-b) (-c) (-e)`, flyback diode/zener diode `(-a) (-k)`, triac `(-a1) (-a2) (-g)`, igbt `(-g) (-c) (-e)`, transformer `(-p1) (-p2) (-s1) (-s2)`, optoisolator `(-a) (-k) (-c) (-e)`, power supply `(-vout) (-gnd)`, relay `(-c1) (-c2) (-nc) (-no) (-com)`, motors `(-shaft)`, revolute joint `(-in) (-out)`, robotic arm `(-base) (-ee)`, parallel gripper `(-mount) (-tip)`, coord frame 3d `(-origin)`, revolute joint 3d `(-top) (-bottom)`, gear icons `(-shaftL) (-shaftR) (-shaft) (-meshTop) (-meshBot) (-apex) (-mesh) (-left) (-right) (-ringCenter) (-pinionCenter) (-wheelCenter) (-sun) (-carrier) (-ring) (-in) (-out)`, rolling-element bearings (2D & 3D) `(-left) (-right) (-top) (-bottom)`, shaft & key elements `(-left) (-right) (-seatL) (-seatM) (-seatR) (-in) (-out)`.
- Keep local coordinates centered on `(0,0)`; use only palette names from `styles.tex`, never raw color mixes like `blue!70!black` for icon identity (tints like `mechGray!20` are fine). New icons in `icons/*.tex` should respect `\engiconstroke` (when `color=` applies) and never use sub-`5pt` tiny pin labels (`\fontsize{5.5}{6.2}` or `\tiny` minimum) so glyphs stay sharp at 100 DPI.
- **Standalone diagram files:** Place `\begin{endiagramcard}` / `\begin{diagramcard}` consistently **inside** `diagrams/<name>.tex` wrapping `\begin{latin}\centering\begin{tikzpicture}...\end{tikzpicture}\end{latin}` so every diagram is self-contained for both `<Topic_Name>.tex` and HTML export.
- **Placement rule (verified bug):** when a pic is placed with the `positioning` library, ALWAYS add `anchor=center` and measure from the reference center:
  `\pic (SW) [right=3cm of R1-box.center, anchor=center] {switch l2={Switch}};`
  Without `anchor=center`, the drawn paths and the anchor box end up offset from each other.
- A new icon is added only in its matching `icons/<category>.tex` file, copying the neighbours' pattern, registered in the REGISTRY at the top of `icons.tex`, and indexed by running `python3 build_catalog.py` to refresh `icons_index.md` and `catalog_grid.tex`.

### Current registry (99 icons)
1. **Control (6):** sum junction, pid block, plant block, saturation, adc dac, gain
2. **Sensors (5):** encoder, imu sensor, load cell, proximity sensor, ultrasonic
3. **Motors (4):** dc motor, servo actuator, hydraulic cylinder, inverter drive
4. **Mechanical (6):** mass block, spring, damper, gear pair, gear, fixed wall
5. **Electronics (18):** opamp, resistor, capacitor, mosfet, mcu, bjt npn, bjt pnp, potentiometer, dep current source, dep voltage source, ac voltage source, dc current source, gnd symbol, vcc rail, vee rail, speaker, microphone, amp stage
6. **Power (9):** flyback diode, inductor, power supply, relay, zener diode, triac, igbt, transformer, optoisolator
7. **Robotics (8):** coord frame, revolute joint, robotic arm, parallel gripper, mobile robot, lidar sensor, coord frame 3d, revolute joint 3d
8. **Network (4):** router, switch l2, firewall, server
9. **ROS 2 (5):** ros2 node, ros2 topic, ros2 service, tf2 transform, urdf model
10. **Gear Types (15):** spur gear side, helical gear rh, helical gear lh, bevel gear side, worm screw, herringbone gear, rack and pinion, internal gear, worm and wheel, spur gear 3d, bevel gear 3d, internal ring gear, planetary gearset, planetary gearset 3d, gearbox assembly
11. **Bearings (13):** ball bearing, angular contact bearing, cylindrical roller bearing, tapered roller bearing, thrust ball bearing, bearing symbol, self aligning ball bearing, double row ball bearing, ball bearing 3d, spherical roller bearing, needle roller bearing, thrust roller bearing, roller bearing 3d
12. **Shaft & Key Elements (6):** stepped shaft, parallel key, woodruff key, splined shaft, retaining ring, oil seal

Still to add when a note needs them (same category sections): tf block, differentiator/integrator, delay, observer, IEC diode/LED/transistor BJT, transformer, logic gates, thermocouple, RTD, strain gauge, BLDC/stepper/induction motor, brake, belt and pulley, shaft, beam supports, 6-DOF arm, gripper, LiDAR, quadcopter, load balancer, VPN, NAS, cloud, satellite, IoT sensor.

---

## 3. Layout and Routing
- No global magic coordinates. The first node of a diagram may sit at `(0,0)`; every other pic is placed relative to an existing `-box` using the `positioning` library (and `anchor=center`, see section 2).
- Group nodes with `fit` + `backgrounds` (`\begin{scope}[on background layer]`) using the `zone box|blue|teal|amber|red|green|purple` styles, with a colored `badge ...` header on the top edge. Never calculate rectangle corners by hand.
- Prefer orthogonal paths (`-|`, `|-`) or smooth curves (`to[out=..., in=...]`); put labels with `midway`/`sloped` and the `sig label` / `val label` / `pin label` styles so text never collides with lines.
- When electrical wires must cross without connecting, use the `wire jump` style (`\draw[signal wire] (A) to[wire jump] (B);`, optionally with `jump pos=<t>` for off-center crossings) or `\wirejump[style]{A}{X}{B}` from `styles.tex` to draw a small semi-circular bridge at the intersection. For `power supply` blocks, NEVER share the same X column for `+V` drop (`-vout`) and the `GND` symbol (`-gnd`); separate their horizontal routing by $\ge 0.55\text{cm}$ so supply wires never cross ground plates.
- **Mathematical Involute Rule (mandatory):** NEVER approximate external spur or helical gear teeth with piecewise straight lines or hand-guessed Bezier curves that kink at the pitch circle. Whenever drawing external tooth nomenclature, meshing, interference, pressure line, approach/recess angles, or backlash diagrams, ALWAYS use `\drawInvoluteTooth` or `\drawInvoluteSector` from `styles.tex` so the convex involute is computed parametrically from $r_b = r_p \cos\phi$ with smooth root fillets. Racks are straight-flanked by definition, and internal ring teeth or the `gear`/`gear pair` schematic symbols may use simplified trapezoids at icon scale.
- **External Orthographic Dimensioning Rule (Keep Interiors Clear):** NEVER cram linear dimensions (`Cone distance`, `Face width`, `Pitch diameters`, $p_x, p_t, p_n$) inside angular sectors, pitch cones, or hatched cross-sections. Reserve interior regions strictly for angle arcs ($\gamma, \Gamma, \phi, \psi$), and project ALL linear dimensions **outside** the part silhouette using thin `ext line` extension lines and `dim line` arrows, with `val label` white background pills (`fill=cardBg, inner sep=1.5pt`).
- **Staggered Angle-Arc Radii & True Section Bores:** When multiple angles share a vertex (e.g., $\psi$ and $\lambda = 90^\circ - \psi$, or $\gamma$ and $\Gamma$), assign strictly different arc radii ($\Delta r \ge 0.45\text{cm}$) so arcs and symbols never collide. Never draw a solid unhatched rectangle across a shaft centerline to represent a gear hub or bearing; draw two separate hatched cross-section walls (`hatch steel` / `hatch hub`) above and below a clear white central bore (or draw a stepped shaft passing through).

### 3.1 3D & Isometric Illustration Rules
- **Tool Selection:** Use `iso view` (2.5D extrusion) for 3D mechanical parts (gears, stepped shafts, cutaway bearings, planetary sets) and `tikz-3dplot` (`\tdplotsetmaincoords{theta}{phi}`) for 3D DH kinematic frames, joints, and rotated assemblies.
- **Solid Opaque 3D Body & Back-Face Culling Rule (No Wireframe 3D):** NEVER render 3D gears, frustums, or mechanical bodies as transparent wireframes or hollow tooth boxes (`fill opacity < 1` is strictly forbidden on solid bodies). Always construct 3D gears in 3 solid opaque layers (Painter's Algorithm):
  1. **Solid Opaque Core Body:** Draw a filled, shaded cylinder or conical frustum (`iso steel` / `iso curved blue/teal`, `fill opacity=1`) between the bore and root circle so all back-facing teeth are 100% occluded.
  2. **Front-Half Teeth Only:** Loop ONLY over front-facing angles ($\theta \in [-90^\circ, +90^\circ]$ relative to the viewer) and draw each tooth as an opaque shaded 3D wedge/prism (top land + visible flank + front profile).
  3. **Front Rim, Recessed Web, Hub & Bore:** Draw the solid front face on top (`z=0`), followed by a recessed web circle, hub, and cylindrical shaft (`\drawIsoCylinder`).
- **3D Involute Extrusion:** Invoke `\drawInvoluteTooth` / `\drawInvoluteSector` inside `\begin{scope}[canvas is xy plane at z=...]` when extruding 3D gears.
- **Painter's Algorithm (Mandatory Z-Order):** Always draw and fill back faces, `hidden edge` bores, and extruded side/curved flanks *before* drawing the `z=0` front cross-section.
- **TeX Memory & Compile Budget:** Cap 3D gear tooth count at $N \le 20$ and `samples=12` in 3D plots to prevent `TeX capacity exceeded` errors in `xelatex` (for 3D helical teeth, use at least 8 axial slices so twisted flanks have zero jagged step seams).
- **3D Involute Spur Gear (`\drawGearThreeD{m}{N}{phi}{b}` / `spur gear 3d`, v3.2):** never hand-build a 3D spur gear. The macro enforces (a) the radial hierarchy $r_{shaft} < r_{bore} < r_{hub} < r_{web} < r_f < r_p < r_a$ (web and hub always inside the root circle, no rim circle larger than $r_f$ over the front face) and (b) a strict back-to-front painter order: back hub/shaft stub, back disk at `z=b`, extruded flanks + top lands of ONLY the visible upper-right teeth ($\theta \in [-47^\circ,133^\circ]$ in `iso view`, sorted by screen depth $w = x\sin(-14^\circ)+y$), the complete front involute face at `z=0`, recessed web, front hub, bore + keyway, stub shaft. Teeth on the lower-left arc are occluded and never drawn.
- **Force & rotation arrows on 3D gears:** put `W`, `W_t`, `W_r`, `W_a` at the pitch point on an arc that carries no extruded teeth (lower-right, about $-65^\circ$), outside the addendum circle, with `force arrow` + `val label`; draw the `\omega` `rot arc 3d` outside $r_a$ and label it with a white-halo `val label`.
- **Bilingual (`xepersian`) Safety:** Wrap all 3D `tikzpicture` blocks (and `\tdplotsetmaincoords`) inside `\begin{latin} ... \end{latin}`.

### 3.2 Complete Gearbox & Shaft Assembly Composition
- When drawing a complete gearbox or shaft assembly diagram, combine `stepped shaft`, keys (`parallel key`, `woodruff key`, `retaining ring`), bearings (`ball bearing`, `tapered roller bearing`), gears (`spur gear side` / `helical gear rh`), cast-iron housing walls (`hatch housing`), oil seals, and numbered `bom balloon` callouts inside `diagrams/*.tex` (see `diagrams/gearbox_assembly.tex` and `diagrams/planetary_gearbox_3d.tex`).

### 3.3 Infographics & Mind Maps (added in v3.0)
- **Mind Maps:** Use `eng mindmap` with semantic `branch ...` colors (`branch blue`, `branch teal`, `branch amber`, `branch red`, `branch purple`, `branch indigo`) for hierarchical concept summaries, classification trees (e.g., types of gears/bearings, ROS 2 ecosystem), and syllabus overviews. Wrap Persian node text in `\rl{...}` (note: `xepersian` defines `\rl{...}`, not `\textpersian{...}`) and keep the entire `tikzpicture` inside `\begin{latin}...\end{latin}`.
- **Infographics:** Combine `info step`, `info badge num`, `kpi card`, `comparison col`, `flow arrow`, `callout note`, and existing `icons.tex` `pics` inside a `diagramcard` / `endiagramcard` to build visual step-by-step workflows, comparison matrices, and engineering cheat sheets.

## 4. Styling (`styles.tex`)
- **Semantic palette, by meaning:** blue (control, processors, command signals, network gear), teal (sensors, feedback path, communication), amber (drives, passives, saturation, power, robot links), red (supply +, protection, force, firewall), green (safe/OK/LEDs), purple (`tunnelPurple` / `accentPurple` for tunnels, VPN, middleware, Gazebo), slate/gray (mechanical bodies, frames, backgrounds), plus 6 engineering material palettes (`steelBlue`/`softSteel`/`lightSteel` for bearings/hardened shafts/gears, `brassGold`/`softBrass`/`lightBrass` for cages/bushings/worm wheels/planet carriers, `castIron`/`softIron`/`lightIron` for gearbox housings, `copperOrange`/`softCopper`/`lightCopper` for windings/thermal contact/washers, `aeroCyan`/`softCyan`/`lightCyan` for lubrication/seals/oil bath, `deepIndigo`/`softIndigo`/`lightIndigo` for gearbox housings). Each color has `soft...` and `light...` variants.
- **Connector, circuit-state & label styles:** `solid link`, `feedback link` (teal), `dashed link`, `bus link`, `wave link`, `data link`, `tunnel link`, `topic link`, `service link`, `tf link`, `vcc wire`, `gnd wire`, `signal wire`, `junction dot`, `power dot`, `mech link`, `kinematic link`, `force arrow`, `angle arc`, `ros label`, plus **v3.3 electronics schematic coding:** `state on` (green active path), `state off` (dashed steel open branch with hollow `o` terminals), `coupling cap` (copperOrange), `feedback elem` (tunnelPurple), `rail pos`, `rail neg`, `isolation line` (dashed red galvanic isolation), `wrong x`, `node volt red|blue|green|amber`, `pin circle` (circled `b`/`c`/`e`), `imp arrow` (L-shaped look-in `R_i`/`R_o`/`R_th`), `kvl loop`.
- **Machine Design styles & involute macros (`styles.tex`):** `center line`, `pitch circle`, `base circle`, `addendum circle`, `dedendum circle`, `clearance circle`, `pressure line`, `dim line`, `ext line`, `rot arrow`, `cut line`, `break edge`, `virtual tooth`, `hatch ring`, `hatch ring alt`, `hatch steel`, `hatch hub`, `hatch housing`, `bom balloon`, plus `invdeg`, `\drawInvoluteTooth`, and `\drawInvoluteSector`.
- **3D & isometric extrusion styles (`styles.tex`):** `iso view`, `axon view`, `iso front face`, `iso top face`, `iso side face`, `iso curved blue`, `iso curved amber`, `iso curved teal`, `iso steel`, `iso brass`, `iso iron`, `iso copper`, `iso cyan`, `iso indigo`, `hidden edge`, `callout line`, `callout dot`, `axis x`, `axis y`, `axis z`, `rot arc 3d`, and `\drawIsoCylinder{z_start}{z_end}{radius}{style}`.
- **Cards:** wrap full-width diagrams in `diagramcard` (Persian titles) or `endiagramcard` (English titles), grid items in `subcard` (Persian titles) or `ensubcard` (English titles), and equations and notes in `engnote`.
- **Infographic & Mind Map Styles (`styles.tex` v3.0):** `eng mindmap`, `branch blue|teal|amber|red|purple|indigo`, `info step`, `info badge num`, `kpi card`, `comparison col`, `flow arrow`, and `callout note`.
- **Pedagogical Boxes, KPI Strips & Solved-Example Helpers (`styles.tex` v2.8 / v3.3):** `visualbox` (*«این شکل / نمودار چی می‌گه؟»*), `insightbox` (*«نکتهٔ پنهان / ظرافت مهندسی»*), `trapbox` (*«تلهٔ مرگبار امتحانی / خطای رایج»*), `erratabox` (*«تذکر اصلاحی روی جزوه / منبع»*), `erratanote` (amber left-border handout errata preserving original value + exact correction), `examtrap` (red/coral Konkoor Arshad traps), `shortcutbox` (teal/green fast inspection & mental-math shortcuts), `resultbox` (*«باکس نتایج نهایی»*), `kpistrip` + `\kpimetric{label}{value}` (horizontal 4–5 metric summary row), `roadmap` + `\roadmapstep{num}{title}` (horizontal step-by-step arrow strip), `examplecard`, and `givenfindgrid` (`\tcblower`-separated *Given*/*Find* side-by-side layout), plus `pgfplots` (`compat=1.18`) and `multicol` for 2-column cheatsheets.
- **Selectable Modern 6-Stop Palettes & Theme Switcher (`\useBookletTheme{...}`):** `styles.tex` defines 4 curated 6-stop color palettes (`1`=deepest title text, `2`=dark accent/frame, `3`=primary brand/header bar, `4`=vivid highlight, `5`=soft border, `6`=light card tint):
  - **Void Purple** (`voidPurple1`..`voidPurple6`): Robotics, ROS 2, Middleware & Advanced Theory (`\useBookletTheme{void}`)
  - **Arctic Ice** (`arcticIce1`..`arcticIce6`): Control Systems, Fluid/Thermal & Standard Engineering (`\useBookletTheme{arctic}`)
  - **Sunset Coral** (`sunsetCoral1`..`sunsetCoral6`): Power Electronics, Warnings, Thermal Stress & Highlights (`\useBookletTheme{coral}`)
  - **Chrome Storm** (`chromeStorm1`..`chromeStorm6`): Mechanical Design, Gears, Bearings & Industrial CAD (`\useBookletTheme{chrome}`)
  - **Theme Selection & Contrast Rules:** Call `\useBookletTheme{...}` in the preamble when the user requests a theme, or pick the most fitting palette for the subject (leaving it unset keeps the default palette). Always use stops `1–3` for text, strokes, and dark headers, and stops `5–6` for card/zone backgrounds — **never** place white text on stops `5–6` or dark text on stops `1–2`.
- Never hard-code colors in `<Topic_Name>.tex`, `diagrams/*.tex` or `icons/*.tex`; add a semantic name to `styles.tex` instead.

---

## 5. Bilingual Persian + English (`xepersian`) Safety
1. `xepersian` is the **absolute last package** (section 1).
2. **Typography, Base Font Size (`10pt`) & `fc-list` Verification (v3.0 / v3.3):**
   - **Font Verification First:** Always run `fc-list :lang=fa family` and `fc-list : family` in the terminal before compiling so `xelatex` never fails with a missing-font error, and document the chosen fallback mapping in the final report.
   - **Base Document & Persian Body Font (`10pt`):** Configure base font size to **`10pt`** (`\documentclass[10pt,a4paper]{article}` and `\renewcommand{\normalsize}{\fontsize{10}{14.5}\selectfont}\normalsize` after `\begin{document}` so `tabular` and `tcolorbox` resets keep `10pt`) for clean, high-density engineering readability, and set `\settextfont` and `\setpersiansansfont` to **Vazir** (fallback: **`Vazirmatn`** if `Vazir` is not installed).
   - **English / Latin Inline Font:** Set `\setlatintextfont` and `\setsansfont` to **Calibri** (fallback: **`Carlito`** or **`DejaVu Sans`** if Calibri is unavailable on Linux/WSL) with `[Scale=MatchLowercase]` so English words embedded in Persian sentences match the x-height and weight of `10pt` Vazir/Vazirmatn text without looking oversized.
   - **Monospace / Code Font:** Set `\setmonofont` for code snippets, terminal commands, ROS 2 topics, and `pic` names to **Consolas** (fallback: **`DejaVu Sans Mono`**) with `[Scale=MatchLowercase]`.
   - **Header / Footer Single-Source Macro:** Use `\setBookletHeaderFooter{Course Title}{Session / Topic}{Instructor}` from `styles.tex` (`fancyhdr` + `lastpage`) in the preamble to print `صفحه \thepage\ از \pageref{LastPage}` cleanly on every page with zero hardcoded footer strings inside body pages.
3. Body, headings and technical explanations are Persian (RTL).
4. Wrap EVERY `tikzpicture` in `\begin{latin} ... \end{latin}`.
5. English card titles MUST use `endiagramcard` and `ensubcard` instead of manual `\lr{...}`: `\begin{endiagramcard}{Closed-Loop Control}`, `\begin{ensubcard}{Control Blocks}` (they automatically wrap the title in `\lr{...}` when `xepersian` is loaded, so parentheses, colons and symbols like `G(s)` or `N:1` are not inverted). Use `diagramcard` and `subcard` only for Persian titles.
6. Persian text inside a TikZ node: `\rl{...}`.
7. Diagram labels are English unless the user asks otherwise.

### 5.0 Mandatory Table of Contents & Page Border (v3.2)
- Every lecture note MUST contain a Persian table of contents (`\tableofcontents`, standard `xepersian` RTL TOC, title `فهرست مطالب`) immediately after the title block. Build with `build.sh` (`latexmk` reruns `xelatex` until stable) so page numbers never show `??`; when calling `xelatex` by hand, run it twice.
- Every PDF page carries the engineering frame from `\enablePageBorder` (outer `zoneBorder` rounded rectangle 0.7 cm from the paper edge + inner `primaryBlue!45` rule, 0.6 pt). Call it once in the preamble after the fonts, and use `bottom=2.1cm` (or `footskip=20pt`) in `geometry` so footer page numbers stay cleanly inside the inner border.

### 5.0.1 Persian RTL Tables with Mixed English Cells (v3.2)
- Do NOT wrap tables inside Persian text in `\begin{latin}`: columns must flow Right-to-Left (first column = rightmost, e.g. `نماد | نام کمیت | واحد SI | واحد US`). Use `tabularx` + `\tablehead` (header `\rowcolor{lightBlue}`) + `booktabs`/`\hline`.
- Every English segment inside a Persian cell goes in `\lr{...}`: `نیروی مماسی (\lr{Transmitted Load})`. Every pure Latin/unit cell goes through `\entcell{...}` (= `\lr{...}`), and a compound unit is ONE `\entcell{N / kN}`, never two cells-worth of fragments (RTL reverses their order): `\entcell{rad/s}`, `\entcell{ft/min}`, `\entcell{lbf}`.

### 5.1 Persian Orthography, ZWNJ & Digit Consistency Audit (added in v2.8)
- Enforce strict Persian ZWNJ (`نیم‌فاصله`) orthography across all prose (`می‌شود`, `تقویت‌کننده`, `برنامه‌نویسی`).
- Use **Persian digits (`۰-۹`)** in Persian narrative prose and section headers, and **English digits (`0-9`)** inside mathematical equations, units, code blocks, and TikZ/`pgfplots` labels.
- **No `\emph`/`\textit` on italic-less Persian fonts & No RTL-reversed math lists:** Avoid `\emph{...}` on Persian prose when the detected Persian font (e.g. `Vazirmatn`) lacks an italic shape (use `\textbf{...}` instead or configure `AutoFakeSlant=0.15`), preventing `Font shape '.../m/it' undefined` warnings. Never write multiple comma-separated `$...$` parameters inline in RTL prose (which reverses their display order); group LTR parameter lists inside `\lr{$P=8,\; V=48\,\mathrm{V}$}` or vertical `itemize` bullets, and end Persian sentences cleanly after words rather than gluing `.` or `؛` onto inline math.

### 5.2 BiDi, Outer-Sep & Optional Media Safety Rules (added in v3.3)
1. **Diagram Padding:** Always set `outer sep=2pt` on diagram labels/nodes and adequate `inner sep` inside `diagramcard` / `endiagramcard` so labels never clip or hug box edges.
2. **Inline BiDi Protection:** Never mix raw English conditionals (e.g., `if v_i < 5 V`), unit slashes (`rad/s`), or parallel symbols (`||`) directly in Persian prose without `\lr{...}` or `$...$`.
3. **Optional Hardware Photos:** Only embed real hardware photographs side-by-side with TikZ schematics if the user explicitly provides the image files.

## 6. Compile and Verify
- Persian/bilingual: `xelatex -synctex=1 -interaction=nonstopmode -file-line-error <Topic_Name>.tex`. English-only or heavy vector documents may use `lualatex` with the same flags. Put `% !TEX program = xelatex` (or `lualatex`) as the first line of `<Topic_Name>.tex`.
- If required tools (`xelatex`, `latexmk`, `pdftoppm`) are not installed, report the exact installation command for the user's OS and stop.
- `./build.sh [xelatex|lualatex] [target.tex]` (e.g., `./build.sh xelatex Gearbox_Design_Notes/Gearbox_Design_Notes.tex` or `./build.sh xelatex tests/test-v25-gearbox.tex`) runs the engine through `latexmk`, writes PDF/PNG outputs to that target folder's `out/` subdirectory, and converts every page with `pdftoppm -r 100 -png`.
- Read the log and fix every `Undefined control sequence`, `Package pgf Error`, `pgfkeys ... do not know the key`, `\endL or \endR problem`, missing/undefined-shape font warning (`Font Warning`), and severe `Overfull \hbox` until the build is clean.
- **Always inspect the PNG yourself (Hard PNG Rejection Checklist):** Inspect every rendered PNG page at high zoom. A diagram FAILS and must be fixed before reporting if: (a) any text/symbol touches or crosses a line, arc, or hatch, (b) any 3D gear shows back-face lines bleeding through the body, (c) any linear dimension sits inside a pitch cone or gear body, or (d) lines are clipped, labels sit outside boxes, or arrows/parentheses are mirrored. Fix with structural changes (`node distance`, `inner sep`, anchors, external `ext line`/`dim line`), never with coordinate hacks.
- Test a single new icon in `tests/test-icon.tex` (`\documentclass[tikz]{standalone}`, same libraries) before using it in a note.
- Loop: edit → build → read log → view PNG → fix (up to 5 rounds) → report.

## 7. Reuse Rule
For every new note or diagram: read `icons_index.md` first (or the header and REGISTRY of `icons.tex`); reuse existing icons; add only missing ones (in the right `icons/<category>.tex`, registered in `icons.tex`, and indexed with `build_catalog.py`); put each large diagram in `diagrams/` and `\input` it.

## 8. Report Format (after each step)
Reply in the user's language (using natural Persian, ZWNJ, and clickable `file://` links when replying in Persian) with these 4 sections:
What was built or changed (files) · problems found and fixed · what is still weak · suggested next step (plus the exact `git reset --hard <tag>` rollback command whenever a Git baseline snapshot was created).

## 9. Constraints
Do not download or use external image files. Do not delete files you did not create. Ask before changing the overall structure. If something is ambiguous, make the best assumption, state it, and continue. In the final report, state only file paths, symbol names, and command outputs actually executed and observed after the last edit.

---

## 10. Multi-Mode Output Profiles & Pedagogical Architecture (added in v2.8)
Support three optional prompt flags (defaulting to `[MODE: DEEP]`):
- **`[MODE: DEEP]` (Default):** Full zero-to-hero study guide featuring a Hero Header Banner, Motivational Hook (*«این جلسه به چه موضوعی می‌پردازد و چه کاربردی در دنیای واقعی دارد؟»*), structured theory sections, `visualbox` walkthroughs below diagrams, `insightbox` / `trapbox` / `erratabox` callouts, **5-Step Solved Examples** (`examplecard` containing: 1. Problem Statement + schematic, 2. Prerequisite Mini-Lesson, 3. `givenfindgrid` Given & Find cards, 4. 4-Step Roadmap, 5. Step-by-Step Solution + `resultbox` + Practical Takeaway), and a final **Golden Exam Summary (*«جمع‌بندی طلایی و مرور سریع شب امتحان»*)** with comparison tables and a problem-solving checklist.
- **`[MODE: CHEATSHEET]`:** Compact 2-page rapid exam reference using `multicol` (`\begin{multicols}{2}`), dense formula matrices, dimensionless correlations, design rules of thumb, and `trapbox` warnings without lengthy narrative prose.
- **`[MODE: QUIZ]`:** Generates the study guide PLUS a standalone `<Topic_Name>/out/flashcards.csv` file (UTF-8 with BOM, `Front,Back,Tags` format ready for direct **Anki** import) covering conceptual Q&A and tricky edge cases.

---

## 11. OneNote-Compatible HTML Export Mode — `[OUTPUT: HTML]` (added in v2.8, automated in v2.9)
When the user explicitly asks for an **HTML output** (so they can copy and paste directly into **Microsoft OneNote** matching the PDF with icons, equations, and diagrams intact):
- **Never hand-write or duplicate `<Topic_Name>.tex` prose inside a bespoke Python script.** Always run the bundled deterministic converter `python3 tex_to_onenote.py <Topic_Name>.tex -o out/<Topic>_OneNote.html` (or `./build.sh xelatex <Topic_Name>.tex --html out/<Topic>_OneNote.html`), which parses `<Topic_Name>.tex` directly and compiles all diagrams (`icons.tex` `\pic` + `pgfplots` + `endiagramcard`/`diagramcard`), display equations (preserving equation numbers), and complex inline formulas (`\frac`, `\sqrt`, `\xrightarrow`, ...) in one 300 DPI XeLaTeX batch without needing Pillow (`PIL`).
- **Strict OneNote Copy-Paste & Parity Rules (enforced by `tex_to_onenote.py`):**
  1. **Inline CSS Only (`style="..."`):** Zero `<style>` blocks, zero external CSS classes, zero client-side JS.
  2. **Table-Based Layout & Dedicated Accent `<td>` Columns:** Use `<table>` (`border-collapse: collapse`) for Hero banners, `givenfindgrid` 50/50 cards, `multicols`, and callouts; render left/right colored accent bars as a real narrow `<td>` column (`width="5"` with `background-color`) instead of `border-right` on `<table>` (which OneNote strips on paste).
  3. **300 DPI Embedded PNG Diagrams & Equations (`data:image/png;base64,...`):** Scale all 300 DPI trimmed PNGs uniformly against the HTML container width (`<= 760px`) so font sizes match across equations and diagrams never overflow.
  4. **HTML Audit Gate before reporting:** Verify `<style>` = 0, `<script>` = 0, `flex`/`grid` = 0, `border-right`/`border-left` on `<table>` = 0, leftover `\commands` = `[]`, and balanced HTML5 tags.

---

## 12. Content Fidelity & Zero-Addition Rule (v3.2)
1. **Preserve 100% of user content:** never omit, summarize away, truncate or drop any formula, table row, definition, note or technical detail the user provided.
2. **Zero unsolicited additions:** do NOT invent or pad the notes with extra sections, extra examples or unrequested explanations. Your job is only to organize, structure, format and visually illustrate the exact material provided, keeping logical flow and coherence. (Mandatory scaffolding such as the title block, `\tableofcontents` and diagram captions is not "extra content".)

## Changelog
- v3.3: (1) Base typography updated to `10pt` (`\fontsize{10}{14.5}`) with centralized `\setBookletHeaderFooter` (`fancyhdr` + `lastpage`: `صفحه X از Y`); (2) added Section 1.2 **Three Generation Modes** (`mode=faithful`, `mode=selfstudy` with Chapter Compass / 7-Step Workshop / 6-Part Figure Anatomy, and `mode=konkur` for Konkoor Arshad high-yield exam prep); (3) added electronics schematic coding styles (`state on`, `state off`, `coupling cap`, `feedback elem`, `rail pos`, `rail neg`, `isolation line`, `wrong x`, `node volt ...`, `pin circle`, `imp arrow`, `kvl loop`) and v3.3 boxes (`erratanote`, `examtrap`, `shortcutbox`, `kpistrip`/`\kpimetric`, `roadmap`/`\roadmapstep`) to `styles.tex`; (4) added 18 electronics & power icons (`bjt npn`, `bjt pnp`, `zener diode`, `triac`, `igbt`, `dep current source`, `dep voltage source`, `ac voltage source`, `dc current source`, `gnd symbol`, `vcc rail`, `vee rail`, `potentiometer`, `transformer`, `optoisolator`, `speaker`, `microphone`, `amp stage`) for **99 verified icons** in `icons_index.md`; (5) added Section 5.2 BiDi, `outer sep=2pt`, and optional hardware photo rules; (6) verified with `tests/test-palettes.tex` and `tests/test-v33-features.tex`.
- v3.2: (1) Section 0/1: shared core lives ONLY in the plugin; every note gets its own content-named folder in the workspace root (no shared `LaTeX/` dump), outputs stay inside it, `build.sh` rewritten to build targets from any folder; (2) new Section 12 Content Fidelity & Zero-Addition Rule; (3) mandatory `\tableofcontents` and `\enablePageBorder` page frame (`eso-pic`, `styles.tex`); (4) RTL mixed-language table rules + `array`/`booktabs`/`tabularx`/`colortbl`, `\entcell`, `\tablehead`; (5) 3D involute spur gear fixed: new `\drawGearThreeD` macro (radial hierarchy, back-to-front painter order, visible-arc-only teeth, hub/keyway/shaft after front face) used by `spur gear 3d`, plus force/rotation arrow placement rules; (6) verified with `Verify_v3_2_Gear_Test`.
- v3.1: comprehensive bug-fix release across HTML export, build tooling, 3D/involute macros, icons, and rules: (1) fixed `tex_to_onenote.py` so `\fontsize{...}{...}\selectfont` / `\renewcommand` / `\ttfamily` never leak text like `11.516`, `resolve_inputs` and `TEXINPUTS` support `../styles`, `../icons`, and `../core/...`, grey `colback` code boxes before `\section` are not misclassified as Hero Banners, and unary/negative exponents like `10^{-3}` render cleanly without extra spaces; (2) fixed `build.sh` `--html` relative output path resolution inside topic folders and `LaTeX/core/` `TEXINPUTS` handling; (3) added `min(1, ...)` `acos` domain guard in `\drawInvoluteTooth`/`\drawInvoluteSector`, dynamic projection-aware silhouette tangent angles in `\drawIsoCylinder`, and English fallback titles when `xepersian` is absent in `styles.tex`; (4) replaced the 7 remaining non-neutral color mixes in `icons.tex` with semantic palette tokens; (5) updated `AGENT_RULES.md` to redefine `\normalsize` for persistent `11.5pt` sizing and use `<Topic_Name>/out/flashcards.csv`.
- v3.0: architectural & visual upgrade for typography, content-driven topic folders, infographics & mind maps: (1) enforced `11.5pt` base size + **Vazir** (`Vazirmatn` fallback) Persian body, **Calibri** (`Carlito`/`DejaVu Sans` fallback) `[Scale=MatchLowercase]` inline Latin, and **Consolas** (`DejaVu Sans Mono` fallback) `[Scale=MatchLowercase]` monospace with mandatory `fc-list` verification in Section 5; (2) upgraded Section 0, Section 1, and `build.sh` to support centralized core libraries (`LaTeX/core/` or `LaTeX/`) paired with topic-named project folders (`LaTeX/<Topic_Name>/<Topic_Name>.tex` + topic `diagrams/`, `data/`, `out/`); (3) added `mindmap`, `trees`, `chains`, `shapes.callouts`, `eng mindmap`, `branch ...`, `info step`, `info badge num`, `kpi card`, `comparison col`, `flow arrow`, and `callout note` to `styles.tex` + Section 3.3 rules in `AGENT_RULES.md`; (4) verified with `Test_v3_Infographic_Mindmap/Test_v3_Infographic_Mindmap.tex`.
- v2.9: bug-fix & OneNote HTML fidelity release: (1) added `tex_to_onenote.py` + `build.sh --html` for deterministic `main.tex` -> OneNote HTML5 conversion (pure-Python 300 DPI trimmed PNG batch for diagrams, icons, `pgfplots`, numbered equations, and complex inline formulas; zero `PIL` dependency; dedicated accent `<td>` bars instead of `<table>` `border-right`); (2) replaced `sidebyside` inside `givenfindgrid` (`styles.tex`) with dual `minipage`s eliminating `\endL or \endR problem`, added `\SepMark{-}` for `۲-۱` Persian subsection numbering, and fixed physical-left `endiagramcard` title alignment under `bidi`/`xepersian`; (3) updated drafting/font/QA rules (PSU/GND $\ge 0.55\text{cm}$ separation, $\ge 8$-slice 3D helix smoothness, `\engiconstroke` + $\ge 5.5\text{pt}$ icon pin labels, no `\emph` on italic-less Persian fonts, LTR parameter lists, and strict log + HTML validation gates).
- v2.8: additive upgrade for pedagogical callouts, analytical plotting, multi-mode output profiles & OneNote-compatible HTML export: (1) loaded `pgfplots` (`compat=1.18`) and `multicol` and appended 7 `tcolorbox` environments (`visualbox`, `insightbox`, `trapbox`, `erratabox`, `resultbox`, `examplecard`, `givenfindgrid`) to `styles.tex`; (2) added Section 1.1 (`pgfplots` analytical curves via Python-generated `LaTeX/data/*.dat` and `LaTeX/code_examples/`), Section 5.1 (Persian ZWNJ & digit consistency audit), Section 10 (`[MODE: DEEP]`, `[MODE: CHEATSHEET]`, `[MODE: QUIZ]` + `out/flashcards.csv`), and Section 11 (`[OUTPUT: HTML]` OneNote-safe inline-CSS, table-layout, 300 DPI base64 PNG & isolated math export); (3) added non-destructive smoke test `tests/test-v28-styles.tex`.
- v2.7: root-cause visual & 3D geometry drafting standards + section-cut helpers: (1) added `cut line`, `break edge`, and `virtual tooth` styles to `styles.tex`; (2) added mandatory **Solid Opaque 3D Body & Back-Face Culling Rule** (no transparent wireframes/`fill opacity < 1` on solid bodies; 3-layer opaque core + front-half teeth $\theta \in [-90^\circ, +90^\circ]$ + front face/hub/shaft), **External Orthographic Dimensioning Rule** (all linear dimensions projected outside via `ext line`/`dim line`/`val label`, keeping interior pitch cones/hatched sections clear for angle arcs), **Staggered Angle-Arc Radii & True Section Bores** ($\Delta r \ge 0.45\text{cm}$ and separate hatched walls around clear central bores), and the **Hard PNG Rejection Checklist** across `AGENT_RULES.md`, `latex-tikz-builder.md`, and `SKILL.md`.
- v2.6: bug-fix release resolving 10 issues across `xepersian`, build tooling, icon library, 2D/3D mechanical diagrams, and docs: (1) replaced undefined `\textpersian{...}` with `\rl{...}` in guidance and fixed Persian `diagramcard`/`subcard` title shaping via `\cardtitlefamily` (`\persiansffamily`) in `styles.tex`; (2) fixed `build.sh` (`TEXINPUTS`, tool availability check, outputs kept strictly in `out/`) and unified `tests/*.tex` root-relative `\input` paths; (3) added `label_lines()` word-wrap row-gap sizing in `build_catalog.py`; (4) replaced fragile `engicon` parser with `expl3` `\regex_match:nVTF` and rolled out `label=`/`scale=` support across all 81 `.pic` definitions in `icons.tex`; (5) added missing `(-top)`/`(-bottom)` pins on 5 bearings and `revolute joint 3d` (plus visible axis stubs), and corrected `internal ring gear` `(-pinionCenter)`; (6) fixed `planetary gearset` ring tooth count ($N_R=26$), planet phasing ($\theta_0=22.5$), and `planetary gearset 3d` painter Z-order; (7) fixed `diagrams/gearbox_assembly.tex` bottom housing clearance, bearing-wall overlap, seal end caps, and BOM legend (`\textbf{n}~` removing `OMS/lmss` font warning); (8) updated `diagrams/planetary_gearbox_3d.tex` Panel A to assemblable $N_S=12, N_P=9, N_R=30$ and added full tooth flanks and outward $+z$ axis in Panel B; (9) added `jump pos` key to `wire jump` and order-independent `min`/`max` z-bounds to `\drawIsoCylinder`; (10) synchronized `AGENT_RULES.md`, `latex-tikz-builder.md`, and `README.md`.
- v2.5: additive upgrade adding `castIron`/`softIron`/`lightIron` palette, `hatch steel`, `hatch hub`, `hatch housing`, `bom balloon`, and `iso iron` to `styles.tex`; added 10 new icons (`internal ring gear`, `planetary gearset`, `planetary gearset 3d`, `gearbox assembly` in Category 10, plus Category 12 `SHAFT & KEY ELEMENTS` with `stepped shaft`, `parallel key`, `woodruff key`, `splined shaft`, `retaining ring`, `oil seal`) to `icons.tex` (81 total across 12 categories); added Section 3.2 (Complete Gearbox & Shaft Assembly Composition) to `AGENT_RULES.md`; added reusable `diagrams/gearbox_assembly.tex`, `diagrams/planetary_gearbox_3d.tex`, and `tests/test-v25-gearbox.tex`.
- v2.4: added Section 0.1 (Git checkpoint & rollback protocol) and `.gitignore`; added `tikz-3dplot`, `3d`, `shadings`, 5 semantic material palettes (`steelBlue`, `brassGold`, `copperOrange`, `aeroCyan`, `deepIndigo`), 3D projection/shading/axis styles (`iso view`, `axon view`, `iso steel`, `iso brass`, `iso copper`, `iso cyan`, `iso indigo`, etc.), and `\drawIsoCylinder` to `styles.tex`; added 13 new 2D/3D ball bearings, roller bearings, and gear icons (`self aligning ball bearing`, `double row ball bearing`, `ball bearing 3d`, `spherical roller bearing`, `needle roller bearing`, `thrust roller bearing`, `roller bearing 3d`, `herringbone gear`, `rack and pinion`, `internal gear`, `worm and wheel`, `spur gear 3d`, `bevel gear 3d`) to `icons.tex` (71 total across 11 categories); added Section 3.1 (3D & Isometric Illustration Rules) and `tests/test-3d-bearings-gears.tex`.
- v2.3: added `patterns` TikZ library, Machine Design line/hatch styles (`center line`, `pitch circle`, `base circle`, `addendum circle`, `dedendum circle`, `clearance circle`, `pressure line`, `dim line`, `ext line`, `rot arrow`, `hatch ring`, `hatch ring alt`), and the parametric involute engine (`invdeg`, `\drawInvoluteTooth`, `\drawInvoluteSector`) to `styles.tex`; added 11 gear and rolling-element bearing icons (`spur gear side`, `helical gear rh`, `helical gear lh`, `bevel gear side`, `worm screw`, `ball bearing`, `angular contact bearing`, `cylindrical roller bearing`, `tapered roller bearing`, `thrust ball bearing`, `bearing symbol`) to `icons.tex` (58 total across 11 categories); added the Mathematical Involute Rule and updated REGISTRY.
- v2.2: adopted the 27-icon `styles.tex`/`icons.tex` built from v2.1 as the base and merged in robotics and network icons (36 total); `styles.tex` now owns package loading and is `\input` before `xepersian`; added green/purple palette, `data link`, `tunnel link`, zone/badge variants; added `-in/-out` anchors to control blocks; documented pin-coordinate convention; added the "no blank lines inside `\tikzset`" rule, the `anchor=center` placement rule, font detection, `\lr{}`/`\rl{}` rules.
- v2.1: single-file `icons.tex`, `anchor=center` rule.
- v2: merged modular architecture with the engineering icon inventory.