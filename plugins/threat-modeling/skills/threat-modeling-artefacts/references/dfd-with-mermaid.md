# Reference — DFDs with Mermaid

Mermaid is the default DFD notation for this skill because it is text, version-controllable, renders almost everywhere, and is easy to diff in a pull request. PlantUML and draw.io are noted as alternatives below.

## Why Mermaid by default

- Text source — diffs cleanly, lives in the same repo as the TM document.
- Renders in GitHub, GitLab, Notion, Confluence, VSCode preview, and most static-site generators.
- Pandoc with `mermaid-filter` renders Mermaid inline in DOCX and PDF.
- No proprietary file format.
- Free.

Trade-offs:
- Layout is auto — fine for small DFDs (up to about 20 nodes), gets crowded beyond that.
- Subgraph nesting beyond two levels is awkward.
- Not as visually polished as a draw.io diagram.

For DFDs with more than 20 nodes, prefer multiple linked diagrams (one per major component) over one large diagram.

## Element conventions

DFDs have five element types plus trust boundaries. Mermaid's flowchart syntax maps to them like this:

| DFD element | Mermaid notation | Visual |
|---|---|---|
| External entity | `id[Name]` | Rectangle |
| Process | `id((Name))` | Circle |
| Data store | `id[(Name)]` | Cylinder |
| Data flow | `A -- label --> B` | Labelled arrow |
| Trust boundary | `subgraph "Boundary name"` ... `end` | Subgraph block, optionally styled |

Each DFD element gets an ID prefix to keep them visually distinct:

- `ext_*` — external entities (e.g. `ext_user`, `ext_bureau`).
- `proc_*` — processes (e.g. `proc_api`, `proc_workflow`).
- `store_*` — data stores (e.g. `store_appdb`, `store_audit`).

Trust boundaries are named after what they separate, not after the protocol — *"Public internet → Acme VPC"* not *"TLS boundary"*.

## Minimal example

```mermaid
flowchart TB
  subgraph "Public internet"
    ext_broker[Broker firm]
    ext_bureau[Credit bureau]
  end

  subgraph "Acme VPC — public subnets"
    proc_api((Partner API))
  end

  subgraph "Acme VPC — private subnets"
    proc_workflow((Application workflow))
    store_appdb[(Applications DB)]
  end

  ext_broker -- "OAuth 2.0 + applications POST" --> proc_api
  proc_api -- "validate, persist" --> proc_workflow
  proc_workflow -- "insert / select" --> store_appdb
  proc_workflow -- "POST verification request" --> ext_bureau
  ext_bureau -- "signed webhook callback" --> proc_api
```

This produces a DFD with three trust boundaries (public internet, public subnet, private subnet), external entities for the broker and bureau, processes for the API and workflow, and a data store for the applications database.

## Trust boundaries

Trust boundaries are the most important element of the DFD. They are drawn as `subgraph` blocks. Style them with a different stroke if the renderer supports it:

```mermaid
flowchart TB
  subgraph public ["Public internet"]
    ext_broker[Broker firm]
  end
  subgraph vpc ["Acme VPC"]
    proc_api((Partner API))
  end

  ext_broker -- OAuth --> proc_api

  style public stroke-dasharray: 5 5,stroke:#888
  style vpc stroke-dasharray: 5 5,stroke:#0070c0
```

Stroke styling helps a reader see boundaries at a glance. It is optional — pandoc renders the dashed strokes when the Mermaid version supports it, and degrades to solid otherwise.

## Labelling data flows

Every flow crossing a trust boundary gets a label that describes:
- What auth is in place.
- What data type is being moved.
- Direction.

Use the format `"protocol/auth + data type"`, e.g.:
- `"OAuth 2.0 + applications POST"`
- `"signed webhook + verification response"`
- `"mTLS + applicant query"`

For flows that don't cross boundaries (within a single trust zone), labelling is less critical — describe the function.

## Where to put `?` for unknowns

In a first-cut DFD (kickoff pack stage), use `?` to mark unknown protocols, auth, or flows:

```mermaid
flowchart LR
  ext_broker[Broker] -- "? auth ?" --> proc_api((Partner API))
```

This makes missing information visible. The kickoff workshop turns each `?` into an action item.

## Validating Mermaid

The `validate_mermaid.py` script does static checks on Mermaid blocks:
- Balanced ` ```mermaid ` and ` ``` ` fences.
- Recognised diagram type (`flowchart`, `graph`, etc.).
- Balanced subgraph / end pairs.
- No undefined node IDs in edges.

It does **not** render the diagram and so does **not** catch grammar-level bugs (invalid shape syntax, malformed labels). Rendering is the definitive check. For visual validation, view the diagram in a Mermaid-capable preview, or run `prerender_mermaid.py` (which will fail loudly on grammar errors).

Run:
```
python scripts/validate_mermaid.py path/to/file.md
```

## Rendering Mermaid into DOCX / PDF

Pandoc on its own embeds Mermaid blocks as fenced code, not as rendered diagrams. To embed diagrams as images inside a DOCX or PDF, run `prerender_mermaid.py` first to convert each Mermaid block to a PNG and substitute an image reference, then run `render_to_docx.py` (or `render_to_pdf.py`) on the result.

Example:
```
python scripts/prerender_mermaid.py threat-model.md --output tm-rendered.md
python scripts/render_to_docx.py tm-rendered.md --output threat-model.docx
```

`prerender_mermaid.py` auto-detects `mmdc` on PATH or falls back to `npx -p @mermaid-js/mermaid-cli mmdc`. Mermaid CLI v10+ uses puppeteer-core against a system Chrome or Edge install.

## Common Mermaid syntax mistakes

Three errors that look right in a casual read and that the lenient mermaid.live preview accepts but the strict mermaid-cli parser rejects:

| Wrong | Right | Why |
|---|---|---|
| `id(([Label]))` | `id([Label])` | Double-parens-around-brackets is not a valid shape. `([...])` is the stadium shape; `((...))` is the circle. Pick one. |
| `id[([Label])]` | `id[(Label)]` | Cylinder shape is `[(...)]`. Nesting `[(`, `[`, `])`, `]` is invalid. |
| `subgraph mygraph "My label"` | `subgraph mygraph ["My label"]` | The label needs square brackets when used alongside an ID. |

If `render_to_docx.py` rejects a Mermaid block, run `prerender_mermaid.py` directly on the same input — its error output points to the line and gives the offending token.

## When Mermaid is not enough

- **Deep nesting or large diagrams** — split into multiple diagrams. The TM document can carry one top-level DFD plus per-component diagrams.
- **Visually polished diagrams for external audiences** — draw.io (mxgraph / `.drawio` files) is a common choice; the source file is XML and lives in the repo.
- **Standardised UML notation** — PlantUML offers component, sequence, and deployment diagrams that Mermaid doesn't cover as well.

## PlantUML as alternative

For orgs already using PlantUML, the same elements map similarly:

```plantuml
@startuml
actor Broker
[Partner API] as API
database "Applications DB" as DB

Broker -down-> API : OAuth 2.0
API -down-> DB
@enduml
```

PlantUML requires a renderer (Java + Graphviz, or the online server). Less universal than Mermaid. Use when the team already has it.

## draw.io as alternative

draw.io produces polished diagrams and supports a fuller notation. Trade-off: the source is XML; less diff-friendly. Use when the deliverable is going to a non-technical reviewer who values visual polish.

If using draw.io, embed the rendered PNG or SVG in the threat model document and check the `.drawio` source into the repo alongside it.

## Customisation points

- **Element prefix convention** — `ext_*`, `proc_*`, `store_*` is the default. Some orgs use `e_*`, `p_*`, `s_*` or unprefixed IDs.
- **Trust boundary style** — dashed stroke is the default; some orgs prefer coloured fills.
- **Labelling format** — `"protocol/auth + data type"` is the default; some prefer a longer description.

## See also

- DFD scaffold template: `assets/templates/dfd-mermaid.md`.
- Mermaid syntax reference: `mermaid.js.org/syntax/flowchart.html`.
- Trust boundary content (analytical): `threat-modeling/references/stride.md` §3, or `analytical-fallback.md` §DFD.
- Mermaid validator: `scripts/validate_mermaid.py`.
