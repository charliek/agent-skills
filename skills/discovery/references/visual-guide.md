# Discovery Visual Guide (Nord · All Sans · Sun/Moon)

Discovery Parcels share the same calm, high-contrast reading system as `/gauntlet-html` so every architectural brief feels cohesive and comfortable to read.

## Typography & Reading Ergonomics
- **All Sans:** `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif` for headings and prose; `ui-monospace, "SF Mono", Menlo, Consolas, monospace` for paths, code, and section indices.
- **Comfortable size:** `17.5px / 1.7` body base inside an `880px` reading column (`max-width: 72ch` for lede paragraphs).
- **High-contrast ink:**
  - Nord Light: `--bg: #eceff4`, `--surface: #f8fafc`, `--ink: #11161f`, `--ink-soft: #364152`, `--primary: #3e6b89`, `--alt: #b35a44`, `--rule: #d8dee9`.
  - Nord Dark: `--bg: #242933`, `--surface: #2e3440`, `--ink: #f5f7fb`, `--ink-soft: #ccd6e4`, `--primary: #88c0d0`, `--alt: #d08770`, `--rule: #434c5e`.
- **Theme toggle:** Inline SVG **Sun / Moon icon** button in the sticky masthead (`data-mode="auto" | "light" | "dark"`), respecting `prefers-color-scheme` on first load.

## Diagram Standards
- **Pipeline / Architecture Diagrams:**
  - Uppercase muted lane headers (`PRODUCERS`, `CONTRACT`, `RUNTIME`, `CONSUMERS`).
  - Three semantic node tiers:
    1. **Neutral existing components:** solid 1.5px dark-ink border (`var(--diag-node-border)`) on `var(--diag-node-bg)`.
    2. **Core contract / central engine:** solid 1.75px `var(--primary)` border on `var(--primary-bg)`.
    3. **Proposed / changed / gap paths:** dashed 1.75px `var(--alt)` border on `var(--alt-bg)` with dashed `var(--alt)` orthogonal arrows.
  - Optional bottom **foundation / invariants** band for shared infrastructure or guarantees.
- **Sequence Diagrams:**
  - Top participant boxes, vertical lifelines, horizontal solid/dashed arrows with bold numbered steps (`1`, `2`, `3`...), and right-side self-loop arrows for local steps.
- Every SVG must use `var(--...)` CSS variables (never hardcoded hex fills/strokes) so Light and Dark modes stay crisp automatically, with explicit `viewBox` and generous text padding so labels never clip or collide.

## Multi-Page Navigation
For multi-page discovery Parcels:
- Keep `index.html` as the Executive Summary + System Overview diagram + links to deep-dive pages.
- Include a compact sticky masthead with page links on the left and the Sun/Moon icon toggle on the right.
- Keep every page self-contained with relative links (`./architecture.html`, `./risks.html`) so `parcel publish <dir> --slug <repo>/<slug> --private --kind discovery` serves cleanly without external CDNs.
