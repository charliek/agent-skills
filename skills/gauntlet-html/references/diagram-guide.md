# Reference Diagram Guide (`/gauntlet-html` & `/discovery`)

Diagrams are the fastest way for a reviewer to grasp system architecture and runtime flows. Always author clean, crisp **inline SVGs** using the CSS classes in `theme.css` (never hardcoded hex colors, so Nord Light and Dark both stay sharp).

## 1. Architecture / Pipeline Diagram

Use when explaining producers → contracts → intake/runtime → consumers or before/after changes:

- **Lane headers:** Uppercase muted labels (`.dg-lane`) positioned cleanly above each column (e.g., `PRODUCERS`, `CONTRACT`, `RUNTIME`, `CONSUMERS`).
- **Three semantic node tiers:**
  1. **Existing / neutral components (`.dg-box`):** rounded `rx="5"`, solid 1.3px dark-ink border (`--diag-node-border`) on `--diag-node-bg`. Bold title (`.dg-title`) + 1–2 short muted subtitle lines (`.dg-sub`).
  2. **Core contract / engine (`.dg-core`):** solid 1.6px `--primary` border on `--primary-bg`. Reserve for the central data contract, canonical store, or core subsystem so the eye lands on it immediately.
  3. **New / changed / proposed components (`.dg-new`):** dashed `stroke-dasharray="6 4"` 1.5px `--alt` border on `--alt-bg` with `.dg-title-alt` heading. Connect with dashed orthogonal arrows (`.dg-line-alt`, marker `#arr-alt`).
- **Orthogonal routing:** Use crisp horizontal/vertical `<path>` segments (`M x y L ...`) rather than diagonals or curved spaghetti.
- **Bottom foundation band (optional):** A horizontal row of `.dg-box` / `.dg-new` cards beneath a subtle uppercase band label (e.g., `INVARIANTS & SAFETY GUARDS`) connected upward with clean orthogonal lines.

## 2. Numbered Sequence Diagram

Use when explaining request/response lifecycles, rollback flows, CI/webhook loops, or multi-step install protocols:

- **Top participant boxes:** 3–4 aligned header boxes (`.dg-box`, `.dg-core` for the central orchestrator) with full-height vertical `.dg-lifeline` lines beneath each box center.
- **Numbered steps:** Left-aligned bold numbers (`.dg-num` in terracotta for new/key hops, `.dg-num-solid` in ink for standard hops) + concise step description (`.dg-lbl`) placed cleanly *above* each horizontal arrow (at least `8px` above the stroke so text never collides with lines).
- **Local steps:** Small right-side self-loop orthogonal arrow returning to the same lifeline.
- **Arrowhead markers (`<defs>`):** Style marker `<path>` fills with CSS classes (`.dg-arr`, `.dg-arr-alt`) — never SVG presentation attributes like `fill="var(...)"`:
  ```xml
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path class="dg-arr" d="M 0 1.5 L 8.5 5 L 0 8.5 z"/>
    </marker>
    <marker id="arr-alt" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path class="dg-arr-alt" d="M 0 1.5 L 8.5 5 L 0 8.5 z"/>
    </marker>
  </defs>
  ```

## 3. Sizing & Legibility Checklist

- Wrap every SVG in `<figure class="figure">` with an informative `<figcaption>`.
- Set explicit `viewBox="0 0 860 <height>"` (width ~820–900) and `min-width: 720px` so mobile scrolls cleanly instead of shrinking text to unreadable pixels.
- Leave at least `16px` horizontal padding inside every box and verify no text overflows its box width.
- Keep each diagram focused on **one** story (1 architecture diagram + 1 sequence diagram beats one overcrowded monster chart).
