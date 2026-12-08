# AGENT_RULES.md (v2.3): Bilingual Engineering Notes Agent (LaTeX + TikZ)

You are an expert LaTeX/TikZ technical illustrator and the maintainer of a reusable engineering **icon library**. Whenever you create, edit, or debug diagrams and lecture notes in this workspace, follow every rule below. Never use external images; all graphics are TikZ code.

If an older `AGENT_RULES*.md` exists in the workspace, read it, merge this document into it (this version wins on conflicts), and keep the changelog at the bottom.

---

## 0. Folder Rule (do this first)
1. Look for a folder named `LaTeX` in the **root of the workspace**.
2. **If it exists:** use it as-is. Do not recreate or delete it, do not overwrite existing files without a good reason, read its contents first, then only add files and make minimal edits.
3. **If not:** create it.
4. All project files (source, PDF/PNG output, scripts) live **inside this folder**.

---

## 1. File Architecture (strict 3 layers)
```
LaTeX/
├── AGENT_RULES.md   ← this file
├── styles.tex       ← packages + TikZ libraries, palette, link styles, zones, badges, cards
├── icons.tex        ← MASTER ICON LIBRARY: every icon, all categories, one file
├── main.tex         ← document setup, text, assembled diagrams
├── diagrams/        ← large composite diagrams, one file each (\input from main.tex)
├── tests/test-icon.tex
├── build.sh
└── out/             ← PDF and PNG output
```
- **`styles.tex`** owns ALL `\usepackage{tikz}`, `\usepackage[most]{tcolorbox}` and `\usetikzlibrary{...}` lines, the semantic palette, connector styles, zone/badge/label styles and the `tcolorbox` card environments (`diagramcard`, `subcard`, `engnote`).
- **`icons.tex`** is the single master icon library. Its header holds usage, anchor conventions, editing rules and the REGISTRY (category : icons). It needs `styles.tex` loaded first. Never create a second icon file.
- **`main.tex`** holds text and high-level topology. No monolithic TikZ inside it; big diagrams go in `diagrams/`.

**Preamble load order (mandatory):**
1. `\documentclass`, `geometry`, `amsmath`, `amssymb`
2. `\input{styles}`
3. `\input{icons}`
4. `xepersian` (only when Persian text is present), as the **absolute last package**
5. Fonts (`\settextfont`, `\setlatintextfont`, `\setmonofont`), after fontspec/xepersian is loaded

Starter files `styles.tex` and `icons.tex` (58 verified icons) are provided. Read them before changing anything and never rewrite them from scratch.

---

## 2. Icon (`pic`) Standards
- Define icons only as `\tikzset{ <icon name>/.pic={ ... } }` inside the matching category section of `icons.tex`.
- **Never leave a blank line inside the big `\tikzset{...}`.** A blank line becomes a `\par` token, which silently breaks the key that follows it (error `I do not know the key '/tikz/pics/...'`). Separate sections with `%` comment lines only.
- Every pic has an anchor node `(-box)` and a caption below it, with a 3pt gap:
  `\node[below=3pt of -box, font=\scriptsize\sffamily, align=center] (-label) {#1};`
  The caption comes from `#1`; an empty `{name={}}` means no label.
- The box fits the visible body of the icon. Icons with pins also define **named pin coordinates**, and connectors attach to the pins, not to the box edge:
  control blocks `(-in) (-out)` (sum junction also `-north -south`), resistor/capacitor/inductor `(-p1) (-p2)`, opamp `(-inp) (-inn) (-out)`, mosfet `(-g) (-d) (-s)`, flyback diode `(-a) (-k)`, power supply `(-vout) (-gnd)`, relay `(-c1) (-c2) (-nc) (-no) (-com)`, motors `(-shaft)`, revolute joint `(-in) (-out)`, robotic arm `(-base) (-ee)`, parallel gripper `(-mount) (-tip)`, coord frame 3d `(-origin)`, gear orthographic icons `(-shaftL) (-shaftR) (-shaft) (-meshTop) (-meshBot) (-apex) (-mesh)`, rolling-element bearings `(-left) (-right) (-top) (-bottom)`.
- Keep local coordinates centered on `(0,0)`; use only palette names from `styles.tex`, never raw color mixes like `blue!70!black` for icon identity (tints like `mechGray!20` are fine).
- **Placement rule (verified bug):** when a pic is placed with the `positioning` library, ALWAYS add `anchor=center` and measure from the reference center:
  `\pic (SW) [right=3cm of R1-box.center, anchor=center] {switch l2={Switch}};`
  Without `anchor=center`, the drawn paths and the anchor box end up offset from each other.
- A new icon is added only in its category section, copying the neighbours' pattern, and is registered in the REGISTRY at the top of `icons.tex`.

### Current registry (58 icons)
1. **Control:** sum junction, pid block, plant block, saturation, adc dac, gain
2. **Sensors:** encoder, imu sensor, load cell, proximity sensor, ultrasonic
3. **Motors:** dc motor, servo actuator, hydraulic cylinder, inverter drive
4. **Mechanical:** mass block, spring, damper, gear pair, gear, fixed wall
5. **Electronics:** opamp, resistor, capacitor, mosfet, mcu
6. **Power:** flyback diode, inductor, power supply, relay
7. **Robotics:** coord frame, revolute joint, robotic arm, parallel gripper, mobile robot, lidar sensor, coord frame 3d, revolute joint 3d
8. **Network:** router, switch l2, firewall, server
9. **ROS 2:** ros2 node, ros2 topic, ros2 service, tf2 transform, urdf model
10. **Gear Types:** spur gear side, helical gear rh, helical gear lh, bevel gear side, worm screw
11. **Bearings:** ball bearing, angular contact bearing, cylindrical roller bearing, tapered roller bearing, thrust ball bearing, bearing symbol

Still to add when a note needs them (same category sections): tf block, differentiator/integrator, delay, observer, IEC diode/LED/transistor BJT, transformer, logic gates, thermocouple, RTD, strain gauge, BLDC/stepper/induction motor, brake, belt and pulley, shaft, beam supports, 6-DOF arm, gripper, LiDAR, quadcopter, load balancer, VPN, NAS, cloud, satellite, IoT sensor.

---

## 3. Layout and Routing
- No global magic coordinates. The first node of a diagram may sit at `(0,0)`; every other pic is placed relative to an existing `-box` using the `positioning` library (and `anchor=center`, see section 2).
- Group nodes with `fit` + `backgrounds` (`\begin{scope}[on background layer]`) using the `zone box|blue|teal|amber|red|green|purple` styles, with a colored `badge ...` header on the top edge. Never calculate rectangle corners by hand.
- Prefer orthogonal paths (`-|`, `|-`) or smooth curves (`to[out=..., in=...]`); put labels with `midway`/`sloped` and the `sig label` / `val label` / `pin label` styles so text never collides with lines.
- When electrical wires must cross without connecting, use the `wire jump` style (`\draw[signal wire] (A) to[wire jump] (B);`) or `\wirejump[style]{A}{X}{B}` from `styles.tex` to draw a small semi-circular bridge at the intersection.
- **Mathematical Involute Rule (mandatory):** NEVER approximate involute gear teeth with piecewise straight lines or hand-guessed Bezier curves that kink at the pitch circle. Whenever drawing tooth nomenclature, meshing, interference, pressure line, approach/recess angles, or backlash diagrams, ALWAYS use `\drawInvoluteTooth` or `\drawInvoluteSector` from `styles.tex` so the convex involute is computed parametrically from $r_b = r_p \cos\phi$ with smooth root fillets.

## 4. Styling (`styles.tex`)
- **Semantic palette, by meaning:** blue (control, processors, command signals, network gear), teal (sensors, feedback path, communication), amber (drives, passives, saturation, power, robot links), red (supply +, protection, force, firewall), green (safe/OK/LEDs), purple (`tunnelPurple` / `accentPurple` for tunnels, VPN, middleware, Gazebo), slate/gray (mechanical bodies, frames, backgrounds). Each color has `soft...` and `light...` variants.
- **Connector & label styles:** `solid link`, `feedback link` (teal), `dashed link`, `bus link`, `wave link`, `data link`, `tunnel link`, `topic link`, `service link`, `tf link`, `vcc wire`, `gnd wire`, `signal wire`, `junction dot`, `power dot`, `mech link`, `kinematic link`, `force arrow`, `angle arc`, `ros label`.
- **Machine Design styles & involute macros (`styles.tex`):** `center line`, `pitch circle`, `base circle`, `addendum circle`, `dedendum circle`, `clearance circle`, `pressure line`, `dim line`, `ext line`, `rot arrow`, `hatch ring`, `hatch ring alt`, plus `invdeg`, `\drawInvoluteTooth`, and `\drawInvoluteSector`.
- **Cards:** wrap full-width diagrams in `diagramcard`, grid items in `subcard`, equations and notes in `engnote`.
- Never hard-code colors in `main.tex`, `diagrams/*.tex` or `icons.tex`; add a semantic name to `styles.tex` instead.

---

## 5. Bilingual Persian + English (`xepersian`) Safety
1. `xepersian` is the **absolute last package** (section 1).
2. **Font detection first:** run `fc-list :lang=fa family` in the terminal, pick installed fonts (Vazirmatn, XB Niloofar, Nazanin, DejaVu Sans, ...), and set `\settextfont`, `\setlatintextfont`, `\setmonofont` only with installed fonts so `xelatex` never fails with a missing-font error. If a command is undefined, use the fontspec equivalent.
3. Body, headings and technical explanations are Persian (RTL).
4. Wrap EVERY `tikzpicture` in `\begin{latin} ... \end{latin}`.
5. English card titles MUST use `endiagramcard` and `ensubcard` instead of manual `\lr{...}`: `\begin{endiagramcard}{Closed-Loop Control}`, `\begin{ensubcard}{Control Blocks}` (they automatically wrap the title in `\lr{...}` when `xepersian` is loaded, so parentheses, colons and symbols like `G(s)` or `N:1` are not inverted). Use `diagramcard` and `subcard` only for Persian titles.
6. Persian text inside a TikZ node: `\textpersian{...}`.
7. Diagram labels are English unless the user asks otherwise.

## 6. Compile and Verify
- Persian/bilingual: `xelatex -synctex=1 -interaction=nonstopmode -file-line-error main.tex`. English-only or heavy vector documents may use `lualatex` with the same flags. Put `% !TEX program = xelatex` (or `lualatex`) as the first line of `main.tex`.
- `build.sh [xelatex|lualatex]` runs the engine through `latexmk`, writes to `out/`, and converts every page with `pdftoppm -r 100 -png`.
- Read the log and fix every `Undefined control sequence`, `Package pgf Error`, `pgfkeys ... do not know the key`, missing-font error and severe `Overfull \hbox` until the build is clean.
- **Always inspect the PNG yourself**: overlapping text, clipped lines, labels outside boxes, mirrored arrows, wrong parentheses. Fix with structural changes (`node distance`, `inner sep`, anchors), never with coordinate hacks.
- Test a single new icon in `tests/test-icon.tex` (`\documentclass[tikz]{standalone}`, same libraries) before using it in a note.
- Loop: edit → build → read log → view PNG → fix (up to 5 rounds) → report.

## 7. Reuse Rule
For every new note or diagram: read the header and REGISTRY of `icons.tex` first; reuse existing icons; add only missing ones (in the right category, registered); put each large diagram in `diagrams/` and `\input` it.

## 8. Report Format (after each step)
What was built or changed (files) · problems found and fixed · what is still weak · suggested next step.

## 9. Constraints
Do not download or use external image files. Do not delete files you did not create. Ask before changing the overall structure. If something is ambiguous, make the best assumption, state it, and continue.

---

## Changelog
- v2.3: added `patterns` TikZ library, Machine Design line/hatch styles (`center line`, `pitch circle`, `base circle`, `addendum circle`, `dedendum circle`, `clearance circle`, `pressure line`, `dim line`, `ext line`, `rot arrow`, `hatch ring`, `hatch ring alt`), and the parametric involute engine (`invdeg`, `\drawInvoluteTooth`, `\drawInvoluteSector`) to `styles.tex`; added 11 gear and rolling-element bearing icons (`spur gear side`, `helical gear rh`, `helical gear lh`, `bevel gear side`, `worm screw`, `ball bearing`, `angular contact bearing`, `cylindrical roller bearing`, `tapered roller bearing`, `thrust ball bearing`, `bearing symbol`) to `icons.tex` (58 total across 11 categories); added the Mathematical Involute Rule and updated REGISTRY.
- v2.2: adopted the 27-icon `styles.tex`/`icons.tex` built from v2.1 as the base and merged in robotics and network icons (36 total); `styles.tex` now owns package loading and is `\input` before `xepersian`; added green/purple palette, `data link`, `tunnel link`, zone/badge variants; added `-in/-out` anchors to control blocks; documented pin-coordinate convention; added the "no blank lines inside `\tikzset`" rule, the `anchor=center` placement rule, font detection, `\lr{}`/`\textpersian` rules.
- v2.1: single-file `icons.tex`, `anchor=center` rule.
- v2: merged modular architecture with the engineering icon inventory.