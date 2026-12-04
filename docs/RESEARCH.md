# Decisions and evidence

## 2026-12-04 — A measured code-mode case runner

The user requested a Blender counterpart to their existing `davinci-codemode`.
Its actual Skill and Python runner were read: a trusted `run(app, project, out,
check)` case, measured readback, fresh output, artifact hashes and a JSON verdict.
Blender execution remains outside this delivery's authorized scope. We implement
the analogous contract as `run(bpy, scene, out, check)` and retain the existing
modeling research routes rather than adding a parallel encyclopedia or MCP server.

### Implementation decisions

- Keep the existing project path `skills/blender`; expose its Skill name as
  `blender-codemode`. The ChatGPT personal Skill is a distribution of this project
  source, not an independently edited knowledge owner.
- Add `scripts/run.py` for existing-session, in-process and explicit Blender CLI
  use. The runner does not launch, kill, restart or attach to Blender processes.
  It binds the expected file/optional active scene before executing case code.
- Reuse `session.submit` and the existing main-thread queue. The only queue API
  extension is an optional fresh request ID, which the runner records before
  submission so a caller can recover the same receipt after losing its wait.
- Keep worker-owned `result.json` separate from host-owned `dispatch.json`.
  A timeout never replaces the worker's result. A completed case cannot hide a
  subsequent transport failure. `--result` reads only; it never replays a case.
- Preserve measured checks, source hash, version, elapsed time and nonempty owned
  artifacts with SHA-256. At least one check is necessary for pass; catching a
  failed check cannot turn the run into pass. This is a reporting contract for
  trusted Python, not a sandbox, rollback layer or proof of visual quality.
- Add `examples/codemode_box.py`: editable GN dimensions, fresh evaluated-mesh
  measurements before/after a width edit, and candidate copy saving. It does not
  reset existing scene content. Reuse `gn.py` rather than inventing another setter.

### Verification and remaining scope

`python -B experiments/check_codemode.py` runs 8 focused stdlib checks using fake
bpy identity metadata and the actual file queue with a controlled consumer:
measured result/hash; file/scene rejection before top-level case import; failed
and swallowed checks; zero-check rejection; artifact boundary/reserved files;
fresh-output preservation; timeout followed by the original result without replay;
and transport error overriding case-level pass. All 8 passed. Skill frontmatter,
Python syntax and portable local links also passed. No Blender was launched.

The official CLI, save-copy and evaluated-mesh semantics are linked with their
retrieval scope in [batch execution](../skills/blender/references/batch_execution.md).
The new GN case, real Blender timer/process integration and target-version
compatibility are unexecuted; existing historical Blender evidence below does not
qualify them. The runner checks only what its cases actually measure.


## 2026-12-03 — Routing-first modeling knowledge, without Blender execution

The requested deliverable was source-backed modeling knowledge and routing:
code-mode-style authoring, Geometry Nodes-oriented methods, and the reasoning for
different model families. Blender execution was explicitly outside this task.
The existing Skill began by inspecting a runtime, which made research and script
planning look dependent on a host. The entry now separates research, unexecuted
code/graph design, read-only scene inspection and scene modification before that
production loop.

### Decisions

- Route by intended use/view, future edits, deformation, repetition and preserved
  relationships. Object families help find references but do not determine the
  representation alone. Unfamiliar subjects lead to focused research.
- Prefer GN for reusable relationships and controls; allow authored mesh/curve/
  sculpt sources, modular kits and procedural wrappers. Python can author a GN
  graph. A fully generated model or a new execution service is not the goal.
- Keep a small root Skill and seven on-demand references: [router](../skills/blender/references/modeling_router.md),
  [GN patterns](../skills/blender/references/geometry_nodes_patterns.md),
  [built world](../skills/blender/references/modeling_built_world.md),
  [nature](../skills/blender/references/modeling_nature.md),
  [organic](../skills/blender/references/modeling_organic.md),
  [code mode](../skills/blender/references/codemode.md), and
  [method research](../skills/blender/references/research_methods.md).
- Family guides retain source representation, GN responsibility, construction
  reasoning, semantic controls, failure/switch conditions and proposed checks.
  Asset-specific source and measured transfer still belong in knowledge cards.
- Reuse existing runtime, authoring and asset helpers. This change adds no Python
  program, native asset, package, server, global Skill registration or host setting.

### Source and evidence scope

Parallel research covered built environments/products, nature/organic/deformation,
and code authoring/Agent Skill prior art. Primary sources included versioned
Blender Manual/API text, Blender Studio, original procedural-modeling papers,
maintainer documentation and original repositories. Each reference maps URLs and
observed versions to supported claims. Source counts were not a completion gate.

Direct opens of the Blender documentation failed in this research environment.
Specific primary text was available through search extraction; those records say
so and do not claim full-page access. Papers/maintainer pages that were opened are
distinguished from extracted text. Videos were not watched; lecture titles do not
support reconstructed recipes. Mutable `latest/current/main/dev` documents do not
establish the user's runtime or latest stable release.

Recipes are original design synthesis, not tested node graphs. In particular,
instance spacing does not prove asset non-intersection, source topology does not
prove deformation quality, and fixed seeds do not guarantee identity through
arbitrary topology changes. GN can assist retopology; it is not categorically
excluded from organic work. Exact sockets and performance remain target-specific.

[PRIOR_ART.md](PRIOR_ART.md) now records NodeCue's archive and its narrow maintainer
comparison, preserving the historical adoption reason without importing its full
workflow. Code mode contributes API discovery, composed operations and compact
results; Cloudflare's sandbox/performance properties are not Blender guarantees.
No new third-party code was copied.

### Verification of this documentation change

The bundled Skill validator passed. Relative document links and Markdown fences
were checked, and `git diff --check` found no whitespace errors. Two fresh
consumers were given realistic briefs without expected routes: an approximately
200-house moving-camera street with a close-up entrance, and an expressive
character with editable hair, moving knit cloth and an unfamiliar accessory.
Both stayed in design mode and selected useful source/GN/deformation boundaries.
The first needed only the built-world and GN guides after the root Skill. The
second used organic, router, GN and research references, leaving the unfamiliar
geometry and unimplemented cloth-detail attachment explicit rather than claiming
them solved. A separate fresh agent then answered a headphone-product brief as a
normal task, without a review prompt or expected route. It separated authored
surfaces, parametric holes/band, soft pads, close-up connectors and product variants,
and kept unspecified dimensions and runtime behavior explicit. These checks cover
routing behavior, not modeling quality or runtime APIs.

Earlier production entries below retain their original evidence and scope. They
do not qualify the new research recipes as executed.

## 2026-09-14 — Compounding asset and method knowledge

The native-only discovery decision below was sufficient for names and Asset Browser
use, but could not find parts/relations or retain cross-asset methods without
opening Blender. This delivery adds **11 portable JSON cards** beside the existing
library: 9 asset cards and 2 method cards. Skill prose owns the workflow; native
Blender owns editable assets; cards own growing structural meaning and evidence.
The bundled cards are seeds, not the global destination for all future production.
Explicit project/private roots support growth without publishing local data.

Luna researched native metadata, sidecars, SQLite FTS and embeddings, plus Blender
structure inspection. Astra chose sidecars and standard-library lexical retrieval:
no external dependency, service, generated index or synchronization job. Native-only
metadata cannot naturally express method evidence; SQLite/vectors would currently
cost more than their demonstrated benefit. Future indexes can be disposable caches
over these editable cards. Search normalizes text, uses curated structural English/
Japanese terms and Japanese bigrams, and exposes matching terms/coverage. It does
not infer compatibility, translate arbitrary paraphrases or solve structural graphs.

Each search result retains its exact root and card. A relative asset locator,
native ID/version and SHA-256 distinguish meaning from source identity; changed
bytes fail resolution before append. Hash invalidation is deliberately file-wide.
Knowledge revisions change independently; updates preserve the caller's full card
and reject an obsolete expected revision. This supports one writer per library,
not concurrent database transactions. Public availability is not a new license;
private roots and rights/evidence stay explicitly scoped.

`assets.inspect` reads authored hierarchy, modifiers, GN inputs/topology, materials,
mesh/UV counts and basic rig/key/driver metadata from staged IDs. All 9 native assets
were inspected on Blender 5.2.1 LTS. A live failure caught legacy modifier ID-property
access; typed 5.2 RNA input readback is used now. The report intentionally stops
short of full dependency closure, weights, nested graphs or deformation intent.
Deep analysis is pulled by a real reuse question; facts, trials and inferred
principles remain distinct in cards. No external model/tutorial was acquired here.

`experiments/learn_and_reuse.py` demonstrates the whole loop, with build and reopen
runs in fresh factory processes. Evidence is `artifacts/evidence.json:knowledge_reuse`
and `artifacts/knowledge-reuse.png` (visually inspected, source-path metadata removed
without changing pixels):

- English structural and unspaced Japanese queries retrieve shelf and method cards.
- Two independent native shelf appends become a **1.4 × 0.5 × 0.65 m** low stand
  (7 instances) and **0.85 × 0.34 × 1.9 m** tall rack (10), both floor aligned.
- The stand is captured into a separate local library plus a card, the card is
  revised with measured evidence, and its new Japanese alias finds it immediately.
- A separate process reopens the saved scene, edits stand levels, then discovers,
  appends and edits the captured asset while the other copies remain unchanged.
- At Height=0.4 and Levels=12, measured board spacing is **0.022273 m**, below
  **0.035 m** thickness: overlap is real. The method retains the derived equation
  `(Height - 0.155)/(Levels - 1)` and the need for positive useful clearance.
- Three shipped cards were deepened with these measured uses/limits. Native source
  bytes were unchanged. Variants of one source demonstrate its parameter range,
  not independent proof of a universal shelf/room grammar. The rigid-pivot method
  remains a candidate transfer beyond this lamp; cable pose-following is absent.

Host checks passed for bilingual/partial/no-match retrieval, scoped private cards,
portable relocation, missing/changed assets, malformed/duplicate cards and stale
revision writes. An independent read-only Skill forward-test found the shelf, GN
and method from a Japanese production request and resolved both native locators.
It exposed missing broad method aliases (added) and the need to explain search-only
CLI versus Python writes and targeted text search for limits (documented). Long
natural-language queries have low lexical coverage; focused structure terms work.
The stock Skill validator still fails to start because
PyYAML is absent; no dependency was installed for it. Source syntax and local Skill
links are checked separately. Existing Blender windows and saved preferences remain
untouched; the local trial scene can include factory resources and is not published.

References that informed this choice: [SQLite FTS5](https://www.sqlite.org/fts5.html),
[native asset metadata](https://docs.blender.org/api/5.2/bpy.types.AssetMetaData.html),
[library load/write](https://docs.blender.org/api/5.2/bpy.types.BlendDataLibraries.html),
[GN modifier inputs](https://docs.blender.org/api/5.2/bpy.types.NodesModifier.html),
[evaluated instances](https://docs.blender.org/api/5.2/bpy.types.DepsgraphObjectInstance.html).

## Continuing production and native assets

The Skill is deliberately not permanently complete. Subsequent production should
reuse/adapt existing assets and methods, investigate failures or better approaches,
and retain improvements only when they improve actual work. User feedback is a
signal about the result; Astra remains responsible for technical diagnosis and
live observation → decision → edit → observation. GOAL and Skill now say this
explicitly; current taxonomy and architecture are revisable.

In the preceding native-library delivery, Blender storage won over a separate manifest/database: the Asset Browser
already handles catalogs, tags, descriptions and previews, while bpy can discover
marked IDs without importing the scene. The small `scripts/assets.py` helper adds
discovery, independent append and registration for a dedicated process. Registration
is a preferences entry, not a transient registry: disable preference auto-save
before adding it and never manually save that process's preferences. No global
Skill registration or preferences save was performed.

`skills/blender/assets/library/starter-v1.blend` contains **9 assets / 4 catalogs**:
lamp collection, shelf object, shelf and radial-fastener GN groups, and five lamp
materials. All have 256 px custom previews, native descriptions/license/source
information, stable custom identity/version and generator Text pointers. The lamp's
new placement Empty preserves its internal pivots. Both GN groups enable Modifier
usage. Shelf swatches now also drive Principled Base Color for material renders.
Original example assets/scripts remain intact. Native graphs need no Python to
evaluate; re-executing source Texts uses the bundled Skill helpers.

Actual production evidence is in `artifacts/asset-reuse.png` and
the `asset_library` section of `artifacts/evidence.json`; reproduction is in
`experiments/build_asset_library.py` and `experiments/reuse_assets.py`.

- Astra visually inspected all previews, the reused assembly render and the native
  Asset Browser showing nine assets in Furniture, Generators, Lighting and Materials.
- Two appended lamps share no objects. Changing one head by 0.12 radians moved a
  bulb surface point 0.02339 m without changing the other head. Cable and hierarchy survive.
- Shelf preset has 11 instances; changing to four levels gives eight, at measured
  1.4 × 0.5 × 1.2 m bounds and floor Z=0. Lamp placement rests on the top board.
- Separately appended shelf/fastener generators give seven and ten instances;
  original shelf and lamp fasteners remain eight and six. Appended brass is independent.
- A separate factory-startup process reopened the **614,539-byte** library: all nine
  previews, catalog references and source Texts survive; no cameras, lights, floor,
  external images, linked libraries, sounds or clips. Reopened reuse-scene shelf
  controls still yield ten instances at six levels; lamp placement/pivots/cable survive.

Trials exposed two practical details: file loading temporarily clears the timer's
window context (edits now start in the following request), and Blender 5.2 can retain
an unused Library ID after append. Check actual linked ID dependencies, not just
Library record count; the owned reuse example removes empty records before saving.
Blender auto-save preferences is enabled by default, so omitting `save_userpref`
alone is insufficient for temporary registration.

Limits remain visible on each asset: fixed-radius fastener ring, static cable,
untextured shelf placeholder materials and no joinery; extreme shelf height/level
combinations can overlap boards. No third-party acquisition was needed here, and
the configured legacy User Library path was absent. Acquired resources can use
explicit private/project library roots; retain license evidence and permitted-use
limits rather than treating a public download as permission to redistribute.
External texture packing is documented, not claimed as exercised by these texture-free assets.

Research sources: [native libraries](https://docs.blender.org/manual/en/5.2/files/asset_libraries/introduction.html),
[Asset Browser](https://docs.blender.org/manual/en/5.2/editors/asset_browser.html),
[library read/write API](https://docs.blender.org/api/5.2/bpy.types.BlendDataLibraries.html).
Luna researched alternatives and API pitfalls; Astra owned extraction and live reuse.
The stock Skill validator was invoked again but still cannot run without PyYAML;
no dependency was installed for that check.

The original branch contained research documents only. Implementation was built
against actual local capability: Windows Blender **5.2.1 LTS**, bpy/Python 3.13,
NumPy, Cycles CPU and Workbench; host Python 3.12 with Pillow/NumPy; direct Windows
screenshots and keyboard input through `@oai/sky`. No Blender MCP was exposed in
this session. Two pre-existing Blender windows were left untouched; trials used
new dedicated sessions. Luna Max workers researched independently; Astra operated
Blender, implemented the Skill and made the final choices.

## Alternatives investigated

| Question | Compared | Adopted and why |
|---|---|---|
| Execution | GUI-only, installed MCP, subprocess per edit, live bpy | Existing direct channel first; small main-thread file queue when absent. No network/add-on setup; ~0.1 s polling. GUI remains available. |
| Perception | RGB critique, threshold segmentation, learned correspondence, renderer truth | Direct reasoning and deliberate crops; exact model-side rays/projection/identity. Classical masks are not semantic recognition. |
| Fitting | PnP, differentiable renderers, finite differences | Bounded finite differences over native controls; analytic landmark projection avoids rerendering every optimizer step. |
| Active views | Fixed turntable, information-gain planning, feature visibility | Rank a few cameras for the uncertain feature. Larger information models didn't earn their cost. |
| Authoring | All-GN, Python rebuild, native constraints, hybrid | Native pivots/curves/profile meshes for lamp; GN for repetition and derived dimensions. |
| Reuse | Complete stacks vs small components | NodeCue probe unchanged with MIT notice; original helpers where integration/dependency costs outweighed reuse. |

## Prior-art findings

- [ifBars/blender-agent-studio](https://github.com/ifBars/blender-agent-studio): MIT;
  strong bounded processes, camera fitting, evidence and asset inspection. Its
  broader validator/SceneIR stack was unnecessary for these trials.
- [RobLe3/cc-blender-skill](https://github.com/RobLe3/cc-blender-skill): MIT;
  useful masks/contours/correspondence recipes. Thresholding/watershed is not
  semantic recognition; bounding-box reports do not establish registration.
- [CheshireJCat/create-3d-model-skill](https://github.com/CheshireJCat/create-3d-model-skill):
  MIT with derivative provenance; useful discoverable entrypoint and staged detail.
- [NodeCue](https://github.com/nodecue/blender-node-skills): MIT; live mode/socket
  probing is reused. Fixed commit, hash and license are in bundled provenance.
- [dream-loop](https://github.com/achimala/dream-loop): MIT; critique and stall
  handling transfer. Generated images are art direction, not geometric truth.
- [EZ_Blender](https://github.com/Aztech-Lab/EZ_Blender) and
  [world-builder](https://github.com/Top3d-ai/world-builder): examined contrary
  multi-agent/world-building approaches. No clear reusable root license found;
  no code copied. Their service/architecture requirements were not adopted.

## Adjacent fields that changed the design

[Visual servoing](https://hal.inria.fr/inria-00350283) suggests correcting a small
parameter vector from feature error, instead of rebuilding an entire object.
[EPnP](https://imagine.enpc.fr/~lepetitv/pdfs/lepetit_ijcv08.pdf) is a calibrated-camera
alternative for known noncoplanar landmarks. Joint camera/shape fitting has gauge
freedoms; the implementation separates blocks and reports local rank.
[Single View Metrology](https://ora.ox.ac.uk/objects/uuid%3A9b99df78-df75-49a9-a1b8-1b38e1b173a8)
and [PAniC-3D](https://openaccess.thecvf.com/content/CVPR2023/papers/Chen_PAniC-3D_Stylized_Single-View_3D_Reconstruction_From_Portraits_of_Anime_Characters_CVPR_2023_paper.pdf)
reinforce why projection evidence and stylization priors matter.

[Active reconstruction](https://rpg.ifi.uzh.ch/docs/ICRA16_Isler.pdf) motivates
observing the feature whose visibility resolves uncertainty. This implementation
uses a few visibility queries, not a robotics planner.
[Onshape Mate Connectors](https://cad.onshape.com/help/Content/Assembly/assembly_mate_connector.htm)
and [ROS tf2](https://docs.ros.org/en/galactic/Concepts/About-Tf2.html) motivate named
local frames and acyclic attachment trees. [OpenUSD instancing](https://openusd.org/dev/api/_usd__page__scenegraph_instancing.html)
reinforces prototype/instance separation. These are independently implemented
ideas; no paper text or implementation code was copied.

Blender-specific authorities include the [5.2 Python changes](https://developer.blender.org/docs/release_notes/5.2/python_api/),
[dependency graph API](https://docs.blender.org/api/5.2/bpy.types.Depsgraph.html),
[projection API](https://docs.blender.org/api/5.2/bpy_extras.object_utils.html) and
[main-thread timer guidance](https://docs.blender.org/api/current/bpy.app.timers.html).

## What actually passed

### Main finding: use known 3D state as perception

The useful change is not a larger RGB critique pipeline. On the model side,
Blender already knows the geometry, transforms and source relationships. A camera
pixel becomes a ray through evaluated geometry; its nearest hit identifies the
source part, world position and surface normal. Reprojecting that hit checks the
pixel/3D convention. This also works for unexpanded GN instances by transforming
the ray into each instance's local frame. That information can localize a repair
without asking vision to infer the same surface from highlights or shadows.

The same geometry answers which candidate view exposes an uncertain feature.
Analytic landmark projection then supplies a cheap error signal for bounded
camera/parameter corrections. This connects observation to editable source
controls, rather than repeatedly replacing a whole model from a screenshot.

Exactness belongs to the **current model and evaluated geometry**, not to the
reference image or its unseen side. A wrong model yields precisely described
wrong geometry. Appearance, renderer-only effects and semantic correspondence
still require visual judgment and appropriate renderer evidence. Persistent
instance IDs and evaluated face indexes are temporary observations, not a durable
semantic naming system. These distinctions belong in future Astra's reasoning,
not only in a benchmark disclaimer.

### Measured results

Evidence is in `artifacts/evidence.json` and the adjacent images/`.blend`.

- Created an articulated enamel/brass lamp with an inner shade wall, 3 native
  pivots, Bezier cable and 6 GN fastener instances. Inspected hero and bulb close-up.
- Corrected degenerate poles and closed shell necks. All **28** tested closed
  authored mesh parts had zero nonmanifold edges and zero degenerate faces.
- With synthetic known correspondences, corrected orthographic framing from
  **59.31 px RMS to 0.000082 px**, and joint angles from **27.60 px to 0.00045 px**.
  Near-exact results reflect a controlled same-model experiment, not photo accuracy.
- Front/top had 0/4 visible bulb points, side/below 3/4. The chosen side close-up
  exposed the bulb and inner shade.
- Changed shelf Width/Height/Levels; evaluated 7 boards + 4 posts as **11 instances**,
  width 1.55 m, height 1.8 m and floor-aligned minimum Z, without realization.
- Pixel → evaluated surface → pixel passed with perspective, lens shift and
  nonsquare aspect, below 1e-5 normalized error.
- Reopened the saved `.blend`: camera links, source Texts, curves, pivots and live
  GN controls survived. Changing levels 3 → 7 yielded 7 → 11 instances.
- Checked render-setting restoration, unchanged camera identity/object count,
  colors and failure-path restoration. A wrong-file request was rejected before
  its marker write. Timed-out rendering completed under the original request ID.

Live trials caught obsolete Workbench properties, transient instance RNA wrappers,
reused GN temporary Object addresses and accidental camera ID duplication during
property snapshots. These were repaired and affected behavior retested. Camera
preservation was caught by reopening, not by inspecting a successful render.
An independent read-only Skill review led to explicit material-sharing guidance,
literal GN input semantics and fresh-image verification after rendering.

Python syntax compilation passed. The stock Skill validator was invoked but could
not run because PyYAML is absent from both Python runtimes; frontmatter and linked
resources were inspected directly. No dependency was installed just for that check.

## Limits

### Repository publication

The public example file contains only the two generated scenes and their exact
generator Texts, with a fresh default workspace and project-relative file-browser
directories. It is 184,555 bytes. A separate factory-startup Blender process
reopened it and confirmed no external asset paths, linked libraries, packed
reference images, movie clips or sounds; both camera links and GN level changes
remained functional. Publication evidence is appended to `artifacts/evidence.json`.
PNG text/EXIF metadata, including render-source paths, was removed without changing
decoded pixels; color metadata was preserved.
Local session queues, logs, backups and machine-specific evidence paths are not
part of the commit. Reproduction writes into the session's experiment directory,
so it does not overwrite the published example.

### Capability limits

Correspondences/shape controls are chosen by Astra. Arbitrary photo reconstruction,
learned segmentation, transparent/volumetric visibility, collision resolution and
production character deformation are not validated capabilities. Good silhouettes
do not certify 3D truth. SurfaceProbe follows viewport geometry, which can differ
from render-only modifiers/displacement/visibility. Trusted Python execution has
no rollback or arbitrary-script interruption. Only Blender 5.2.1 on this Windows
host was exercised; older API fallback needs its own runtime probe.
