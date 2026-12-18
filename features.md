# Hawa built features and history

This is the running inventory of implemented capabilities and completed work.
Open bugs, remaining work and ideas live in [GitHub Issues](https://github.com/range-et/hawa-cfd/issues); future
direction lives in the [roadmap](docs/roadmap.md). Maintainers, agents and the user
can edit this file. Add evidence and limits when updating a capability.

Inventory established November 9, 2026 from existing repository documentation.
“Built” means an implementation exists within the linked scope. It does not mean
released, physically validated or verified on every platform. Linked reports
record historical checks on particular builds; this inventory is not a fresh
test run. Review and verification records cited below without a link were moved
to a private maintainer archive on 2026-11-11; they remain in this repository's
git history at commit cc407cc. See the release review for distribution
claims and the [coverage matrix](examples/grasshopper/VERIFICATION.md) for required
example checks.

## Final MVP review repairs (November 25, 2026)

PR #135's review exposed a field-capture/cleanup race and a 2D OpenFOAM handoff
that flattened Z-dependent parabolic inlets. Cleanup now respects the session
capture lock while preserving device-lock order; 2D handoff rejects the profile
and directs the caller to a resolved 3D mesh. Focused regressions pass on Python
3.9/3.12. Fresh complete verification passes 2,991 Python tests (87 skipped),
159 C# state contracts and strict headless coverage, with refreshed mutation
policies and matrix. The [combined review](docs/review-mvp-integration.md) retains
the live-host, provenance and qualification limits.

## Combined MVP headless verification (November 24, 2026)

The local integration of PRs #128–#134 passes 2,985 Python tests (87 skipped),
159 C# state contracts and strict headless function coverage after repairing a
review-discovered synchronous/asynchronous close lock inversion. The committed
matrix is freshly measured and the repaired development package passes build,
source inclusion and archive checks. Live Rhino acceptance, broader qualification
and release remain open; no installed-build acceptance is claimed.
[Combined evidence and limits](docs/review-mvp-integration.md).

## Retained poll timer repair (November 24, 2026)

PR #130 now retains the UI timer throughout a drain, including when one due
component completes and cancels its poll while another component is skipped.
The skipped component retries at its original delay; the timer is disposed once
all requests finish. Deterministic clock-driven contracts reproduce the old
timer-loss path and verify retry, deadline and cleanup behavior. This is
headless scheduling evidence, not proof of the original Rhino trigger or a
live multi-candidate completion. [#122](https://github.com/range-et/hawa-cfd/issues/122)
remains open. [Review](docs/review-poll-retry.md).

## Concave curved-wall fallback (#78, November 23, 2026)

Stationary curved-wall links with `q < 0.5` whose second site behind the fluid
node is solid (concave corners, one-cell gaps, midpoint rounding) now use
standard halfway bounce-back on that link instead of refusing the whole case.
Other links keep the unchanged Bouzidi interpolation; the fallback count is
recorded on `simulation.wall_fallback_links`. Headless regressions cover an
L-shape at dx 0.1/0.05/0.025, the `q = 0.49999999999999983` overlapping-box case,
solid-isolated rest equilibrium and CPU/MPS agreement; 156 linked C# contracts
and CPU/MPS device smoke (5/5 each) pass. Those fallback links are first order;
no accuracy qualification or live Rhino check is claimed. A November 24 test-only
follow-up retains the mean-speed assertion and adds full fluid velocity/pressure
comparisons under the existing CPU/accelerator field policy; both pass for the
40-step L-shape fixture. The failed pure-relative diagnostic and exact limits
remain in the [follow-up review](docs/review-concave-wall-fields.md).

## Boundary tick contrast follow-up (November 24, 2026)

The shared annotation renderer uses four separated, white-haloed strokes for
open/outlet ticks, preserving their inward-normal endpoints and distinction from
pressure ticks and velocity arrows. Fresh installed-host checks reproduced the
faint/invisible tick on examples 22/08 with computed fields. The revised renderer
passes 2,846 Python tests and 155 C# contracts, the strict headless coverage gate
and a development build; revised live acceptance remains pending, so
[#108](https://github.com/range-et/hawa-cfd/issues/108) stays open. No solver or
release claim. [Review and current evidence](docs/review-boundary-tick-legibility.md).

## OpenFOAM v2606 cross-solver verification — Slice 1 controls (November 23, 2026)

Added a headless physical-case handoff schema (`hawa-openfoam-case-1`,
[JSON Schema](docs/schemas/openfoam-case-bundle.schema.json)), atomic OpenFOAM
v2606 case generator, `checkMesh`/probe parsers (`src/hawa/openfoam.py`), and a
shared-probe control comparison runner (`scripts/compare_openfoam_controls.py`).
Measured locally on macOS arm64 against externally installed OpenFOAM v2606
(`darwin64ClangDPInt32Opt`, `simpleFoam`) with Hawa on CPU:

- **Control 07 (laminar 2D Poiseuille channel, $\text{Re}=20$, `WindFlow` + `hawa-nee-v1`):**
  all three grids (`ny = 10, 20, 40`) passed `checkMesh`, converged in OpenFOAM,
  settled in Hawa, and converged monotonically toward the analytic velocity profile
  and pressure gradient (`u_L2`: `2.348% -> 0.694% -> 0.283%`; `dp_Linf`:
  `7.446% -> 2.128% -> 0.964%`). Resolved grids `ny = 20, 40` pass `< 2%` velocity
  and `< 5%` pressure-drop gates (`ny = 40` `dp/dx = -0.12356` Hawa vs `-0.12238`
  OpenFOAM vs `-0.12250` Pa/m analytic).
- **Control 06 (lid-driven 2D cavity, $\text{Re}=10$, `Cavity2D`, diagnostic):**
  `u_L2` drops `5.532% -> 3.959% -> 2.511%` across `n=32 Ma=0.05`, `n=64 Ma=0.05`,
  and `n=64 Ma=0.015`, diagnosing BGK $\tau$ growth at fixed Mach (`0.777 -> 1.054`)
  and `Cavity2D`'s $1/n$ bounce-back/lid wall offset (`y_max = 1 - 1/n`).

This is bounded CPU cross-solver verification (not experimental validation or a
plugin release). MPS/CUDA runs, curved/complex geometries (Slices 2–4: Sphere 14,
Cylinder 16, Canopy 22 / Hull 10), and independent numerical review remain open in
[#126](https://github.com/range-et/hawa-cfd/issues/126) and
[#127](https://github.com/range-et/hawa-cfd/issues/127).
[Scope](docs/openfoam-verification-scope.md),
[review](docs/review-openfoam-controls.md),
[evidence JSON](docs/verification-openfoam-controls.json).

The November 24 [PR review follow-up](docs/review-openfoam-pr128-followup.md)
hardens laminar capability rejection, accepted defaults, single-use run output,
matched sample times, finite measurements, pressure-gradient gating and source/run
provenance. Generated interpolation and physical/dictionary contract tests expand
assertion evidence. The earlier numerical report remains historical; new mutation
results and 486 unresolved assertion gaps are recorded separately in that review.
Fresh CPU Channel 07 ny20/40 comparisons pass the unchanged velocity/pressure
limits plus explicit gradient acceptance ([evidence](docs/verification-openfoam-review-controls.json)).
This is bounded verification, not complete-testing or release qualification.


## November development buildlog and video publication (November 18, 2026)

The [dated buildlog](site/build-log/2026-11.html) gathers merged native data,
CSV, wing-study and reliability work with source-specific evidence and open
qualification limits. The homepage and journal index point to it; earlier logs
remain available. The existing 57-second native wing video is
[published on YouTube](https://youtu.be/xTUaspfebHw). This is a documentation/media
publication, not a new plugin release or fresh solver qualification.
[Publication review](docs/review-november-buildlog.md).

## Expanded wing-flow presentation (November 18, 2026)

Seven fresh Mac CPU angle cases (−9° through +9° at 3° spacing) passed the
unchanged stationarity screen in three bounded native studies. Surrounding-flow
captures show spatial speed slices and a domain-truncated speed isosurface;
native comparison charts use the actual batch means. The final batch required
an unchanged-input repoll to publish completed outputs: automatic publication
remains an open defect in [#122](https://github.com/range-et/hawa-cfd/issues/122).
The shipped two-angle GH archive is unchanged; numerical qualification in #40
remains open. The 57-second video passed decoded-frame review by the media
agent and independent final review by the parent agent.
[Evidence and limits](docs/review-wing-flow-video.md).

## Implemented capabilities

| Capability | Current scope and important limits | Guide and evidence |
| --- | --- | --- |
| Function inventory and coverage ratchet | Syntax inventory of first-party Python and plugin C#, actual Python function-entry evidence, and instrumented .NET state contracts. Rejects new/changed untested functions, lost coverage and stale reports. Historical and host-only gaps remain HAWA-026; execution does not establish assertion quality. | [Function policy](docs/function-testing.md), [matrix](docs/function-test-matrix.md) |
| Embedded Python/PyTorch LBM | Runs inside Rhino's Python 3.9 environment with pinned dependencies. CPU/MPS evidence exists. Headless Windows CUDA acceptance passes on merged main (#46/#47/#12); clean Windows Rhino installation and lifecycle with CUDA remain open in #61. | [Native guide](docs/native-v0.5.md), backport |
| Native geometry and case setup | Selected closed meshes/solid Breps, editable physical domain/fluid settings and one shared case per document. | [Native guide](docs/native-v0.5.md), [full review](docs/review-full-v0.5.md) |
| Native panel and GH live binding | Shared settings, direct/computed input ownership, revisions, stale-result handling, undo and saved idle cases. Public operations support agent workflows. | [Architecture](docs/architecture-v0.5.md), [agent operations](docs/agents/native-prototype.md), [state coverage](examples/grasshopper/VERIFICATION.md) |
| Background work and cooperative lifecycle | Preparation, solve/query jobs, pause/resume/cancel and cleanup; legacy failed-close retry has a scoped follow-up record. | [Cleanup review](docs/review-cleanup-v0.5.md), [architecture](docs/architecture-v0.5.md) |
| Field visualization | Scalar slices, vectors, streamlines, snapshot planes/contours/isosurfaces, surface sampling and legends. Native/GH capabilities differ; integrated movable vector slices remain HAWA-007. | [Plugin guide](docs/plugin.md), [node catalogue](docs/node-catalog-v0.5.md) |
| Numerical CSV interchange | Fields, ordered probes and retained moving-body loads with units, masks, time and capture provenance. Existing Checkpoint archives/default NPZ remain compatible. Bounded Mac CPU host readback and PR #119 Windows headless CUDA export checks pass; #35 closed after PR #119 merged; release qualification remains separate. | [Contract](docs/numerical-export.md), [completion review](docs/review-export-completion.md) |
| Dynamic native controls and checkpoint data | Setup/View edits apply directly; Run remains explicit. Save data captures a bounded stationary native checkpoint. Import validates before replacement and restores paused for viewing or explicit continuation. Imported physics is read-only; `.3dm` reopen requires data re-import. Bounded Mac CPU host checks and Windows headless CUDA exact continuation pass; Windows UI and release are not claimed. | [Data contract](docs/native-data.md), [host evidence](docs/verification-export-completion-host.json), [CUDA evidence](docs/verification-pr119-windows-cuda-2026-11-17.json) |
| Record and playback | Field snapshots, physical-time metadata and playback within documented formats and limits. Particles and time-dependent pathlines were removed (see history, November 12, 2026). | [GH examples](examples/grasshopper/README.md), [0.4 report](docs/release-notes-v0.4.0.md) |
| Asynchronous design search | Completed-candidate objectives, best-result history and cooperative controls. Hull geometry is an example recipe, not a public hull-construction service. | [GH examples (example 10)](examples/grasshopper/README.md), [node boundary](docs/node-catalog-v0.5.md) |
| CPU stationary mesh study bridge | Bounded asynchronous mesh rotation/voxelization, sequential measured cases, selected immutable field and integrated load/probe histories. Headless CPU lifecycle/identity tests and ten coarse Mac Grasshopper lifecycle phases pass. The exact-double seam/queued repairs pass 155 linked contracts plus native serializer and ten-phase lifecycle checks on the newly installed assembly. Two fine-grid cases and the video retain the earlier assembly provenance; exact default-mesh payload equality supports their scoped reuse. Numerical qualification remains open. Pressure colours are not local face forces. | [Bridge contract](docs/stationary-study.md), [measurement contract](docs/measurement-contract-v1.md) |
| Local airfoil and wing tools | Offline coordinates/NACA generation, supplied local polars and attached-flow lifting line. Bundled polar is synthetic format data; no viscous/stall CFD claim. | [Plugin guide](docs/plugin.md), [release limits](docs/release-notes-v0.4.0.md) |
| Curved stationary walls and fixed refinement | Experimental curved links and one fixed 2:1 BGK patch with explicit unsupported combinations. Multiple-region refinement remains HAWA-009. | [0.4 numerical evidence](docs/release-notes-v0.4.0.md), [coverage](examples/grasshopper/VERIFICATION.md) |
| Prescribed rigid motion and cycle objectives | Translation/rotation/oscillation, raw loads and complete-cycle search. No force-driven body response, free surface, buoyancy or validated propeller prediction. | [Motion guide](docs/moving-surfaces-v0.4.md), [motion evidence](docs/verification-motion-v0.4.json) |
| Result quality and offline inlet transfer | Bounded Mach/density/finite-state quality policy and v1 mapped X− velocity series, with source identity and coverage checks. Not convergence or atmospheric validation. | [Transfer guide](docs/boundary-transfer.md), [gate record](docs/boundary-transfer-review.md) |
| Shared boundary foundation | Physical patch schema plus bounded LBM NEE wall/slip/velocity/open reconstruction; corrected closure is explicitly versioned. Full reversing/cropped/atmospheric capability is not established. | [Boundary guide](docs/general-boundaries.md), [gate record](docs/general-boundaries-review.md) |
| Experimental neutral flow | Shifted-population regularized SGS with molecular-air input viscosity (FP32 storage does not represent molecular dissipation at 0.1–10 m; runtime `dissipation_storage` diagnostic, [#13](https://github.com/range-et/hawa-cfd/issues/13)), sampled/filtered planar rough-floor stress and restart state. External mode adds halo-classified cropped buildings, side/top velocity or open faces, pressure reference and measured link mass budget. Pressure-backflow open faces now pass a pressure-driven reversal test; open faces of both boundary methods reflect acoustic pulses and fail the declared vortex-exit criterion ([HAWA-004 record](docs/boundary-reflection-review.md)). Analytic wall, convected-disturbance, stationary-channel and scoped CPU/MPS/Rhino checks pass. Full atmospheric accuracy and nesting qualification remain open. | [Coupling review](docs/neutral-coupling-review.md), [verification](docs/verification-neutral-coupling.json); HAWA-003/004/011 in [GitHub Issues](https://github.com/range-et/hawa-cfd/issues) |
| Device smoke gate | Five short existing cases (compatibility engine, KBC collision, neutral precursor, moving sphere, curved-wall channel) compared with a CPU FP64 reference under a committed bitwise/bounded policy, with a per-run manifest. The CPU mode runs in CI. CUDA (RTX 5070 Ti) and MPS (M3 Max) each passed 5/5 on merged main `71625aa`, so #57 is complete; other devices are not qualified. | [Gate guide](docs/device-smoke.md), [#57](https://github.com/range-et/hawa-cfd/issues/57) |
| Compatibility and example coverage gate | G6 enumerates 102,615 finite contract rows, rejects incomplete/stale evidence and audits public nodes against GH workflows. Fresh Mac CPU/MPS integration passes 100,125 rows with zero failures and 2,490 CUDA rows blocked. PR #119's Windows CUDA evidence remains historical for its source; the new CPU-only stationary study guards accelerator requests. Arbitrary graphs and continuous inputs are not exhaustively enumerated. | [G6 guide](docs/compatibility-matrix.md), [current Mac report](docs/verification-wing-gh-compatibility.json), [historical Windows report](docs/verification-pr119-windows-cuda-2026-11-17.json) |
| Boundary assignment annotations (display only) | Ephemeral viewport labels for accepted faces: IDs/types, inlet and prescribed-velocity arrows, inward normal ticks for pressure (solid) and open/outlet (dotted) faces labelled "open/pressure reference" or "open, extrapolated", wall/slip labels and periodic pair lines. Native: with a case and Domain wireframe on; hidden while a result is outdated. GH: Case and Boundary Set, only while selected. No picking, editing, baked geometry or physics change. Arrows show direction only. Labels sit off the face centre and draw without depth testing; GH annotations draw in Rhino's foreground after GH preview meshes. Live-checked on macOS (#38, #108): native on cbcd81c, GH on 9d6f4c5; the native outlet tick is faint at domain-fit zoom and some labels nearly touch. | [History](#november-13-2026--boundary-assignment-annotations-38-partial), [coverage](examples/grasshopper/VERIFICATION.md) |
| OpenFOAM physical-case handoff & control verification (headless) | Versioned SI bundle (`hawa-openfoam-case-1`), atomic OpenFOAM v2606 dictionary generator, `checkMesh`/probe parsers, and shared-probe velocity/$\Delta p$/gradient comparator (`src/hawa/openfoam.py`). Built and CPU-verified for Cartesian laminar controls (Channel 07 passes resolved `< 2%` velocity / `< 5%` $\Delta p$ gates across `ny = 20, 40`; Cavity 06 recorded as diagnostic). Unsupported physics fail closed. No public GH node or bundled OpenFOAM runtime; MPS/CUDA and Slices 2–4 (Sphere 14, Cylinder 16, complex body) remain open in [#126](https://github.com/range-et/hawa-cfd/issues/126) and [#127](https://github.com/range-et/hawa-cfd/issues/127). | [Scope](docs/openfoam-verification-scope.md), [review](docs/review-openfoam-controls.md), [evidence](docs/verification-openfoam-controls.json) |

## Headless testing expansion (November 9, 2026)

First-party Python now has measured 365/365 functions and 6,164/6,164 executable
lines covered; linked C# contracts cover 152/152 functions and 1,618/1,618 lines.
The fresh native suite passed 1,419 Python tests (82 skipped) and 67 C# contracts.
CI adds strict headless coverage and four-module mutation checks (358/398 killed,
40 explicitly reviewed survivors). Stationarity failure reporting, failed-resume history preservation and source
palette packaging were repaired. [Review and limits](docs/review-headless-quality.md).

GitHub #28 and #45 remain open: 590 host-dependent C# functions are unmeasured,
mutation scope is bounded, and no fresh Rhino acceptance or physical qualification
is claimed. The [local example review](docs/local-rhino-acceptance.md) records all
supported workflows, numbers and images for maintainer acceptance.

## Atmospheric transfer development (November 9, 2026)

Fresh November 16 CPU triage at `21bd205` reproduces the remaining qualification
gap: the short same-grid window has 14.02% RMS error (10% maximum), denser capture
does not repair it, and a longer window fails reference stationarity at 27.65%
(5% maximum). A diagnostic downstream-domain extension reduces RMS error to
10.17%, still failing. No solver change or atmospheric qualification is claimed;
#21/#26/#27 remain open. [Evidence and next experiment](docs/review-atmospheric-triage-2026-11-16.md).

BoundarySeries v2 now carries timed multi-face velocity, gauge pressure, kinetic
strain, initial fields, geometry hashes and absolute source time. Neutral
recordings include the stress data required for LBM reconstruction. Spatial
roughness and Flow Statistics operations have GH components. Boundary Patch adds
an explicit pressure-derived backflow option; old archives retain velocity mode.
These changes are **built and under verification**, not a completed release.

The first 12,000-step AIJ Case I comparison (4 cells/H, CPU, measured mean inlet)
passed its bounded checks, but later runs fail qualification: the current 40,000-step
4-cells/H run has 64.84% streamwise hit rate (66% required). The older 8-cells/H
run has 75.82% hit rate but 5.44% stationarity change (5% maximum). Resolved TKE is
poorly reproduced. The current 60,000-step 6-cells/H MPS run passes its bounded mean-velocity/stationarity checks (72.53% hits, 1.83% change), but TKE relative L2 error is 95.26%. Longer same-grid nesting also misses mean/RMS and stationarity
limits; the 2:1 comparison misses mean/RMS limits. These are retained failures, not
validated atmospheric results. [Contract and evidence scope](docs/atmospheric-nesting-implementation.md).

The development views accept several same-time frames, use the finest containing
domain and trim slice faces at halfway solid boundaries. Reconstructed display
colours remain separate from raw samples. Example 33 demonstrates three imported
uniform grids and a shared height-controlled slice. Host and lifecycle checks pass within the recorded scope. These changes are
not released.

## Transfer/display repairs verified locally

- **HAWA-023 closed:** disjoint bodies in a shared building list are excluded
  conservatively; cropped/intersecting bodies retain local and halo classification.
  The three-stage CPU/MPS workflow and archive checks pass.
- **HAWA-024 closed for the declared snapshot views:** same-time multi-frame
  sampling, finest ownership, disjoint-gap clipping and halfway-wall plane trimming
  pass the field matrix and live GH checks. Legacy live views retain their contracts;
  curved-link/derivative reconstruction remains explicitly outside this repair.
- **HAWA-025 closed:** retained UI polling reaches completion through intervening
  solutions and pause/resume. Saved enabled graphs reopen idle. Disposal and failed
  cleanup recovery leave zero jobs/sessions/workers/refreshes across five legacy
  component families with the native timer disabled.

Evidence: [transfer review](docs/neutral-transfer-review.md),
[machine record](docs/verification-neutral-transfer.json). The atmospheric
qualification failures remain open in HAWA-021/022; these repairs do not close them.

## History


### November 17, 2026 — CPU measurement foundation (#40, partial)

Added isolated stationary body force/torque collection, strict SI pressure/load
analysis, a poll-driven sweep controller and an example-only blended-wing mesh
recipe. The collector preserves original populations in a bounded five-step
CPU control; manufactured measurements exercise candidate identity and plot
gaps. These are internal, headless building blocks, not a completed wind-tunnel
workflow. Existing solver/service routes and #35 export work are unchanged.
The follow-up now runs fresh real CPU sessions through a private sweep executor,
voxelizes each rotated wing, captures pressure/load histories at the same solver
phase, and returns attributed plot data with cooperative cleanup. Both demo
angles passed the declared window/stationarity diagnostic at synthetic viscosity;
this is not physical wing validation. [Real headless evidence](docs/review-real-headless-sweeps.md),
[run guide](docs/headless-wing-sweeps.md). The follow-up predeclared grid/domain
sensitivity screen failed despite accepted stationarity; see the
[CPU validation follow-up](docs/review-cpu-sweep-validation.md). Public runtime/export adapters, GH graphs,
device and physical qualification remain open. No Rhino, GPU, install, package or release claim. [Frozen contract](docs/measurement-contract-v1.md),
[combined review](docs/review-measurement-foundation.md).
Mutation review additionally reproduced and repaired ambient tensor-device
leakage in the direct CPU collector ([#120](https://github.com/range-et/hawa-cfd/issues/120)).
Explicit CPU allocation now survives a non-computing meta-device trap in focused
regressions; this is allocation isolation, not accelerator qualification or release.

### November 17, 2026 — Numerical exports and native checkpoint workflow (#35 / HAWA-033)

PR #119 completes ordered probe and retained moving-load CSV, native paused or
completed result export, automatic Setup/View edits, and checkpoint Save/Import
for paused viewing and explicit continuation. Existing Checkpoint archives and
default NPZ remain compatible. Mac host readback/lifecycle, strict measured
coverage and reviewed mutation gates pass. Independent Windows CUDA verification
on the frozen candidate passes2,251 suite tests,5/5 device smoke and all2,490
CUDA G6 rows, including exact checkpoint continuation. Original work is preserved
and Windows Rhino stayed closed. Final merge checks are recorded on PR #119.
This is bounded implementation verification, not a release, Windows UI acceptance
or physical qualification; #34 baking remains separate.
[Completion review](docs/review-export-completion.md) and
[Windows evidence](docs/verification-pr119-windows-cuda-2026-11-17.json).


### November 17, 2026 — Windows verification portability (#117)

PR candidate `0e219a9` now passes the fresh Windows headless rerun: 1,973 tests
(92 explicit platform/tool skips), 91 CUDA cases with no CUDA skips, all five
CPU-FP64 device smoke comparisons, and all 2,449 CUDA G6 rows. LF checkout
attributes and portable verification paths preserve exact-byte policy hashing;
solver code and tolerances are unchanged. Mac supplied the implementation and
measured/mutation evidence; Windows independently ran this acceptance. No Windows
Rhino operation, merged-main qualification or release is claimed.
[Review and evidence](docs/review-windows-verification-portability.md).

### November 13, 2026 — Boundary assignment annotations (#38, partial)

Built and live-checked once, not released. One shared `BoundaryAnnotations`
model draws accepted boundary assignments in the native `NativePreview` conduit
and in the selected Grasshopper Case and Boundary Set components. It is display
only: no face picking, no editor change, no document geometry and no physics or
default change. Case and Boundary Set moved unchanged into a linked file, and
`NativePreview.cs` is now linked, so StateContracts executes their draw hooks
against recording doubles. The doubles prove glyph positions, labels and
selection gating. They do not prove legibility, label overlap or redraw timing.

Live check, Rhino 8.37 on macOS 27.0.1, branch build a5bdef2, loaded hashes
matched, one run each:

- **Native 22:** six labels at the offset domain, the Y periodic pair line, the
  Y± → wall edit removing the pair, and the Domain wireframe toggle hiding all
  annotations all PASS. The inlet arrow and the outlet tick were not visible at
  that framing.
- **GH 25 and 08:** a real canvas click alone redraws the viewport. Selected
  components show their labels and glyphs; unselected ones show none.
- **Limit:** labels are depth-tested, so the opaque Plane Field mesh hides or
  cuts some of them. Both legibility gaps are tracked in #108.

Follow-up the same day (#108): label dots moved a quarter-extent off the face
centre and draw without depth testing. Native 22 on cbcd81c then showed the inlet
arrow and outlet tick (faint at domain-fit zoom). GH draws all preview wires
before all meshes (decompiled Grasshopper 8.25), so selected Case/Boundary Set
annotations now draw in a DisplayConduit foreground keyed by viewport Id; a
pipeline-keyed attempt (87a64f3) drew nothing live and was replaced. On 9d6f4c5
GH 25 and 08 showed every label, arrow and tick over the Plane Field. Native code
is identical between cbcd81c and 9d6f4c5.

Not checked: Windows, outdated-result hiding in the live host, and save/reopen.

### November 13, 2026 — Isosurface crack line closed on float32 frames (#81, partial)

Built, not released. On the merged seam weld (4fa2a35), example 11 still showed
60 naked loops, including a crack across the wake at z≈1.0. A headless replay of
the captured frame matched the live mesh exactly. The cause was float32 interpolation.
Each cell computed a shared edge crossing separately, giving points up to
about 1e-6 lattice units apart, and refined cells truncated the crossings they
copied from coarse neighbours. The isosurface now interpolates in float64; the
sampled values are unchanged. Live in Rhino 8.37 on macOS 27.0.1 (MPS, branch
build 8fbf485), example 11 has 3 naked loops, down from 60. All 3 are on the
domain floor, inlet and solid walls; 0 crack vertices remain inside the wake, down from 43.
Not checked: the composed multi-frame isosurface with float32 input.

### November 12, 2026 — Isosurface seams welded without T-junctions (#81, partial)

Built, not released. Live acceptance of example 11 found 201 naked loops in the
isosurface. A headless reproduction showed these were T-junctions, not gaps: a
cell refined beside a masked node meets its neighbour, which is drawn from its
corners, on the same surface, but puts extra vertices on the shared edges.
Triangles are now split at those vertices after marching, for single and
composed frames. Interior T-junction edges go to 0 (previously 572, 738 and 1082
on a 33×17×17 block case at strides 1, 2 and 3), and the area stays the same.
On a 96³ sphere case the split adds about 1 s at stride 1 and 0.6 s at stride 2.
Not done: the live Rhino re-check of example 11.

### November 12, 2026 — Particles and pathlines removed (owner decision)

The owner descoped particles. Removed: Python `recording.pathlines` and its
100,000-point budget, the `recording`/`particles` query, and the GH Particles
tool. Old definitions still open, because a hidden Particles stub keeps the
original GUID and parameters, and it reports only that the tool was removed.
Example 32 is a translation-and-recording example now; its Particles node is
removed during the live acceptance re-save. The particle work recorded in #82,
#93 and #96 below was never verified and is no longer a capability.
Particle-method solver research (#22) is closed as descoped on the same
decision. Static streamlines, Flow Display, field planes and isosurfaces are kept.

### November 12, 2026 — GH field views draw what was not simulated (#81, #82, partial)

Built, not released. These views moved into `FieldViewComponents.cs`, which the
GH host harness measures in full:
- GH Plane Field draws the merged plane classes. Fluid faces are coloured.
  Solid, invalid and no-data pieces are black ("not simulated", as on Slice) on
  their own vertex copies, for single and composed frames.
- GH Surface Field keeps every face and draws faces with an invalid sample black.
  Its label counts those faces.
- GH Flow Display skips seeds with fewer than two traced points. Each remaining
  path keeps its per-seed colours, and points with no valid colour sample are black.
- GH Particles outputs final positions only for particles whose `alive` flag is true.

Not done: a live Rhino check.

### November 11, 2026 — GH Slice key and GH Vectors alignment (#29, #81, partial)

Built, not released, measured in the GH host harness:
- GH Slice adds a remark on every result: "Black = not simulated (solid or
  no-data nodes)". The remark names the actual wall mode (interpolated at link
  crossings, or voxel halfway between nodes) and the cell size. It warns that
  colours within about one cell of a surface depend on that wall mode and
  resolution. The mesh output description carries the same key.
- GH Vectors keeps one entry per input point, with null where the sample is not
  simulated, so Lines stays index-aligned with Points, Pressure and Valid.

Not done: the native panel caveat, the #81 Plane Field and Surface Field
classes, and a live Rhino check.

### November 11, 2026 — Grasshopper host harness and GH status truth (#74, partial)

Built, not released. StateContracts now links five GH source files (`Runtime.cs`,
the new `FieldTools.cs`, `ResultsComponents.cs`, `SolveComponents.cs`,
`AnimationComponents.cs`) against GH/Rhino doubles. Every function and line in
those files is measured with asserting tests ([policy](docs/function-testing.md)).
The GH side of #74:
- A component whose required input disappears replaces its old status with
  "waiting for input". A failure shows "failed".
- After a document switch the label reads "cancelled: document inactive", with
  the reason as a remark.
- Record names the inputs that changed when it restarts. After a document
  switch it says how to resume.
- Solve shows "queued: waiting for the device" before its session exists.
- Plane Field, Isosurface, Flow Display and Surface Field warn when a wired
  child delivered no frame or a frame is wired twice.

Not done: CaseHub's queued state and the native panel (they must change
together) and a live Rhino check of these transitions.

### November 11, 2026 — batched CUDA and MPS round on merged main `71625aa`

One CUDA host (Windows 11, RTX 5070 Ti, driver 621.14, torch 2.8.0+cu128) and one
MPS host (M3 Max, macOS 27.0.1, torch 2.8.0) ran the #52/#53 commands on merge
commit `71625aa`, which contains #63 (#11), #65 (#13), #64 (#57) and #66 (#14).
Fresh checkouts, no tolerance or policy edits; binaries stay on the hosts by SHA-256.
- Device smoke gate (#57): 5/5 on CUDA and on MPS; the MPS KBC case is now bitwise.
  #57 is complete.
- HAWA-001 KBC repair (#11): the original 50-step PorousMedium criteria pass on CUDA
  and MPS (MPS f 3.3e-7, u 1.3e-5, p 1.4e-4), with 16/16 examples on both. #11 is complete.
- HAWA-046 actual-device assertions (#48): MPS cases pass on `71625aa`; the CUDA part
  passed on merged `239d644`. #48 is complete.
- HAWA-003 precision diagnostic (#13): no false "resolved" result on either device;
  device rows report indeterminate arithmetic, as designed. #13 is closed as
  re-scoped: FP32 molecular-viscosity neutral flow is not qualified, and
  double-float storage moved to #51.
- HAWA-004 boundary reflection (#14): CUDA matches every CPU FP64 decision within
  bounds. On MPS all 9 decisions match, but the C1-S FP32 mass budget residual is
  3.35e-6 lu against its declared 1e-6 lu bound (CPU FP32 6.3e-7), so C1-S is not
  qualified on MPS. #14 is closed under its approved re-scope; the failing rows and
  this MPS residual are in #60.
[CUDA results](https://github.com/range-et/hawa-cfd/issues/57#issuecomment-6786203542),
[MPS results](https://github.com/range-et/hawa-cfd/issues/14#issuecomment-6786793399).

### November 11, 2026 — motion payload schemas with pydantic (#68, first migration)

Built, not released. `motion.py` validates the moving-body, motion and Motion
Evaluate payloads through pydantic 2.13.5 models (unversioned v0, validate only,
so case hashes are unchanged). Unknown keys, and numeric strings and booleans in
float fields, are now rejected, and invalid metric or axis values fail before an
evaluation runs. A guard refuses any other pydantic already loaded in Rhino's
shared interpreter. Behaviour tests cover every declared
constraint through the public entry points; tests enforce the four advisory rules
and a checked-in JSON Schema snapshot ([docs](docs/payload-schemas.md)). Rhino
installation of pydantic on macOS/Windows and the local Rhino acceptance are
recorded separately on the PR; other payloads are not converted.

### November 11, 2026 — mutation studies on mutmut 3.7.0 (#67)

Developer tooling only; no solver or numerical change. All 8 mutation studies
were regenerated on mutmut 3.7.0 with changed-line scope and fail-closed result
checks ([#67](https://github.com/range-et/hawa-cfd/issues/67), PR
[#84](https://github.com/range-et/hawa-cfd/pull/84), merged at `cc407cc`).
The runtime-admission mutation job on GitHub dropped from 11–15 min to about
1m45s, and a full CI run now takes about 7.5 min with `functions` as the critical
path. Accepted limits: the boundary reflection study still takes about 10–13 min
locally on 2 vCPU, `production_python` tests cannot kill mutants on 3.12, and the
39 unresolved survivors are tracked in
[#85](https://github.com/range-et/hawa-cfd/issues/85). Measurements:
[#67 record](https://github.com/range-et/hawa-cfd/issues/67#issuecomment-6789438865).

### November 11, 2026 — Python 3.12 developer environment (Phase 0 for #67/#68)

Production stays Python 3.9. `pyproject.toml` now accepts Python 3.9–3.12 so a
`.venv-dev` (3.12) can install Hawa editable for tooling (ruff, mutmut 3.7.0 in a
`tools` dependency group); `.venv` (3.9) remains the gate environment. uv.lock
covers both, and `requirements/rhino-py39.txt` re-exports byte-identically for 3.9.
A test ties the Rhino `# requirements:` headers to the project pins. New CI jobs
run ruff's 3.9 syntax guard, the Rhino export check and the full headless suite on
3.12 (production-only entry points skipped). Developer tooling only; no solver or
Rhino change, not released.

### November 10, 2026 — HAWA-004 boundary reflection measurements (partial)

Added an enlarged-domain/analytic harness with criteria committed before the
first run: acoustic and vortex reflection, oblique corners, pressure-driven
reversal and a cropped-body cut face, for shifted external and NEE open faces.
Repaired pressure-backflow outgoing faces, which could not pass through zero
normal speed (reversal error 3.07 → 0.0042 m/s). C1 corners, R1 reversal and the
attached K1-S cut face pass on CPU. Acoustic reflection (≈1), vortex exit
(0.22 / 0.53) and backflow vortices fail. The default-face reversal defect is
[#55](https://github.com/range-et/hawa-cfd/issues/55); a vortex leaving through an open/open corner
(C2, 1.24) and the other failing reflection rows are collected in
[#60](https://github.com/range-et/hawa-cfd/issues/60). MPS FP32 rows are queued
in #53; a pre-merge CUDA check on one RTX 5070 Ti was within all declared bounds. The approved re-scope moves the
failing rows to #60; HAWA-004 closes after merge and qualifying device runs.
[Criteria, results and limits](docs/boundary-reflection-review.md).

### November 10, 2026 — headless Windows CUDA acceptance on merged main

[PR #56](https://github.com/range-et/hawa-cfd/pull/56) fixed Windows path separators in
the function gate, the G6 example contract and three test assertions. The full
Windows CUDA acceptance runbook then passed on
merged main `285d961` (Windows 11, RTX 5070 Ti, driver 621.14, torch 2.8.0+cu128,
Python 3.9.25):
- Suite: 1419 passed, 0 failed in each of three runs, with all 86 CUDA cases executed.
- Upstream: 750 passed.
- CPU/CPU64/CUDA core parity passed; examples 16/16; benchmarks 13/13.
- Function gate and 67 state contracts passed.
- G6: 100,010 passed, 0 failed, with 2,449 MPS rows blocked.

This closed HAWA-044/045 (#46/#47). HAWA-002 (#12) was re-scoped and closed, and
clean Windows Rhino installation (including embedded CUDA PyTorch), native UI and
docking, and lifecycle moved to #61. HAWA-001's KBC repair (#11) also passed its
CUDA regression on branch `b66cb59`; its MPS qualification is pending in #53.
This is headless development evidence, not an installed or released claim.
[Manifest and results](https://github.com/range-et/hawa-cfd/issues/46#issuecomment-6780599636).

### November 10, 2026 — HAWA-001 KBC repair candidate (#11)

Devices without FP64 (MPS) now evaluate KBC with FP32 hi/lo intermediates
(TwoSum/TwoProduct, exact moment split, one rounding); CPU/CUDA keep their FP64
path. On identical inputs MPS reproduces the rounded CPU output bitwise. The
original 512-square/50-step PorousMedium CPU/MPS comparison passes on one M3 Max
(f 3.3e-7, u 1.3e-5, p 1.4e-4) and all 16 upstream examples keep CPU/MPS parity.
The MPS collision costs about 7x plain FP32. A CUDA regression run (#52, one
RTX 5070 Ti) passed the same criteria with output unchanged from main.
Merged to main through [PR #63](https://github.com/range-et/hawa-cfd/pull/63) (`8eec667`),
not released; #11 stays open for the batched MPS round (#53) on the merged commit.
[Repair record](docs/review-porous-kbc-repair.md).

### November 10, 2026 — GitHub backlog migration

Migrated all 38 active HAWA entries to GitHub Issues with evidence, acceptance
criteria, execution surfaces and dependencies. Existing IDs are preserved;
new work uses GitHub issue numbers. Retired the Markdown backlog, updated agent
instructions and added intake/PR templates. Published titles, bodies and labels
were checked against the migration payloads with no missing or duplicate entries.
This closes no product issues and adds no solver capability.
[Migration crosswalk and verification](docs/github-issue-migration.md).

### November 9, 2026 — merged Python issue closeout

[PR #6](https://github.com/range-et/hawa-cfd/pull/6) merged into main at
`bd8e624`, including refinement PR #7. The following scoped defects are closed
in development, not claimed installed or released:

- **HAWA-048 / HAWA-051 closed:** atomic immutable-field NPZ writes preserve old
  output on failure; both writers support long valid destination filenames.
  Fault-injection/round-trip controls and 35 focused native/Docker checks passed.
  Export review.
- **HAWA-049 / HAWA-052 closed:** refinement alignment is independent of world
  origin and invalid patch topology fails before solver allocation. Combined
  gate: 852 passed, 82 hardware skips, 33 contracts; CPU G6: 97,561 passed,
  4,898 device-blocked. Host/pre-Job validation remains HAWA-028.
  Domain review.
- **HAWA-050 closed:** pinned Python 3.9 CI provisioning and synchronized test
  dependency lock pass hosted checks and locked-sync verification.
  CI review.
- **HAWA-053 closed:** imported rough-wall filter history survives reset;
  repeated CPU replays match exactly.
- **HAWA-054 closed:** exterior-boundary workspace is included before allocation;
  large-case rejection and valid controls pass. The conservative estimate is not
  an OS memory limit.
- **HAWA-055 closed:** corresponding source includes verification inputs; exact
  package checks pass and packaged source collects 892 tests. Legacy example 09
  remains excluded. The last three repairs share the integration review:
  810 passed, 82 hardware skips, 33 contracts before the refinement merge.

These are recorded checks, not new test runs during this documentation closeout.
HAWA-001 numerical parity, broader HAWA-026 coverage, HAWA-028 host validation,
and Windows CUDA acceptance under HAWA-002/044–046 remain open. PR #8 is still
open; PR #9 merged into the study integration branch after #6 and is not yet in
main. Neither is counted as closing its umbrella issue.

### November 9 2026 HAWA-001 diagnostic increment

Added a bounded repeated-cell KBC diagnostic with exact FP32 inputs, actual
device/stage/stabilizer evidence and unchanged population criteria. Original
512-square/50-step CPU/MPS parity still fails; an improved but still-failing
scratch candidate was rejected. No production or vendor repair is claimed.
Diagnosis and limits. Review follow-up
HAWA-056/057 adds actual loaded-source validation and partial failure evidence.
HAWA-001 remains open.

### November 17 2026 fixed refinement admission (#30 / HAWA-028)

Fixed 2:1 refinement now checks existing case/relationship metadata before Job
creation. Cold refinement requires explicit initialization through the existing
Runtime node; Refined Solve identifies rejecting source/component objects, submits
through a background task, and retains cleanup ownership across cancellation and
removal. Independent/composed overlap and offline transfer rules are unchanged;
solid/interface checks still require constructed grids. Focused Python tests
(96 passed, four CUDA skips; CPU and MPS exercised), 127 headless contracts and a
development package pass. Fresh cold/warm Rhino lifecycle and zero-resource
teardown pass; CPU/MPS finite compatibility passes with CUDA unavailable. Full
measured and reviewed mutation gates pass. The separate Windows headless rerun
passes its full suite, CUDA smoke and all CUDA G6 rows. The remaining #30
acceptance scope is verified; final gates and merge are tracked in
[PR #116](https://github.com/range-et/hawa-cfd/pull/116). This is not a release or
Windows-host claim. [Scoped review](docs/review-refinement-admission.md).

### November 9 2026 domain relationship contracts (HAWA-028 partial / HAWA-052 candidate)

Independent Python state and intentional view overlap now have explicit relation
controls. A shared refinement bounds check preserves existing topology criteria
while rejecting unsupported patches before solver allocation, with fine/parent
indices in diagnostics. HAWA-049 alignment checks remain unchanged. Focused CPU
checks pass (82 native and Docker CPU tests). Final function gate: 852 passed,
82 skips, 33 state contracts, zero ratchet failures; matrices refreshed. Linux
CPU G6 and its combined checker pass with 4,898 MPS/CUDA rows explicitly blocked;
development packaging passes. HAWA-028 stays open for host/pre-Job workflow and
HAWA-052 remains an integration candidate.
Contract inventory and evidence.

### November 9 2026 airfoil dispatcher coverage (HAWA-026 tranche)

Added 23 public airfoil-dispatch cases with independent routing, invalid-input,
metadata, degree-unit and length-scaling assertions. Native/Linux focused suites
pass 29 cases; seven seeded faults are detected. After rebasing onto integration `588bffd`, the combined gate passes 899 tests,
with 83 hardware skips, 33 state contracts and zero ratchet failures. Promoted only
the freshly measured dispatcher baseline entry; no production behavior changed.
HAWA-026 remains open for other coverage debt; this is not physical validation or
a release. Review and limits.

### November 9 2026 HAWA-021/022 diagnostic harness (C1)

Added frozen-reference preparation/replay, strict source/frame/configuration
identity, explicit analysis windows and partial-scope reporting to the Python
nesting study. Fixed numerical criteria remain unchanged; HAWA-021/022 stay open.
No solver or host behavior changed. Original C1 checks: 32 focused tests, 656 suite
passes, 32 CUDA skips, 33 state contracts and zero function-gate failures. The
real bounded CPU run and replay retain the same RMS failure; see the C1 review.

PR #5 review additionally hardens malformed descriptor failures, records selected
source/child backends and exercises actual ratio-2 fine-reference replay with
nonzero warmup. A later damaged-archive finding is repaired with explicit ZIP,
DEFLATE and EOF failure reporting and refreshed-hash regression cases. Fresh
measurements are recorded in the C1 review.
### November 9 2026 long export filename review repair (HAWA-051 candidate)

Both Python NPZ writers now use bounded temporary prefixes, so valid long
basenames do not fail solely because an atomic-write suffix is appended. Four
new/overwrite regressions reproduced the failure before repair. Final combined
verification after incorporating PR #4: 35 focused tests on native and constrained
Linux CPU, 671 full native passes, 32 CUDA skips, 33 state contracts and zero
coverage failures. Matrices refreshed; no schema, solver or C# change.
HAWA-051 and the enclosing HAWA-048 PR remain pending integration.
Review follow-up.


### November 9 2026 immutable-frame export repair candidate (HAWA-048)

Implemented atomic NPZ publication for immutable-frame saves, complementing the
existing session-export repair. Observed cancellation and failed compression/IO
preserve earlier output and clean temporary files. Focused CPU tests: 31 passed
natively and in constrained Linux Docker. Full native gate: 637 passed, 32 CUDA
skips, 33 state contracts, zero coverage failures; matrices and development ZIP
checked. HAWA-048 remains open pending integration.
No format, solver, C# or installed-plugin change. Review.

### November 9 2026 refinement placement repair candidate (HAWA-049)

The Python refinement preflight now uses its existing absolute origin tolerance
without a translation-dependent relative allowance. Misaligned patches reject
before solver construction and report expected/received origins. Thirty new
regression cases plus the existing focused domain tests pass on CPU (58 passed,
four device cases deliberately deselected). Full measured gate passes with 654
Python tests, 32 CUDA skips and 33 state contracts; matrices are refreshed and
checked. Development build and ZIP integrity pass. Fresh Docker CPU G6 records
97,561 passes, zero failures and 4,898 unavailable MPS/CUDA rows, accounting for
all 102,459 expected rows with unchanged source. The combined checker links this
Linux matrix to the native suite/contract evidence without claiming a full GPU
matrix pass. Integration review remains pending; this is not a completed release
or closed issue. Review.


### November 9 2026 parent/child documentation (HAWA-034 partial)

Added a general [parent/child domain guide](docs/parent-child-domains.md), linked
from the GH user guide, example 33 instructions and roadmap. It distinguishes
separate recorded transfer, restricted coupled refinement and composed views,
with actual sample counts, spacing, time and ownership rules. Historical numerical
failures remain explicit. Example files are unchanged; canvas presentation and
live review remain open under HAWA-034. Documentation review.


### November 9 2026 CUDA blocker repairs in separate candidate

The isolated CUDA integration candidate repairs HAWA-044/045/046 and resolves
all 17 PR coverage blockers. Fresh local evidence: 700 tests passed, 82 device
skips, 33 state contracts, zero function-gate failures; current G6 source/evidence
recheck passes and development assemblies build. This code is not merged into
this checkout or published. See repair review
and Windows acceptance handoff. The original
main-checkout export increment is separate; CUDA and clean-host release remain
unverified.


### November 9 2026 atomic raw-result export

**HAWA-047 closed for Python export failure paths:** capture/compression failures
previously truncated an existing NPZ result. Exports now write a temporary sibling
and replace only after completion, preserving raw arrays and metadata. Ten focused
CPU tests and the full 624-pass/32-CUDA-skip suite pass; 33 state contracts pass,
and the function matrix is refreshed with no ratchet failures. No host install,
Windows check or release. HAWA-033 remains in progress for broader export UX/CSV;
baking is still HAWA-032. Review.

### November 9 2026 CUDA PR integration review

Reviewed PR #2 in an isolated no-commit combination with current source. Found
HAWA-044/045 evidence-validation defects and HAWA-046 MPS test alias failure.
After the local alias fix, 668 tests and 33 state contracts pass; 82 tests skip,
the function gate has 17 untested new/changed functions, and the original bounded
CPU/MPS PorousMedium comparison still fails. Local G6 also passes 100,010 rows with 2,449 unavailable-CUDA rows blocked.
PR remains unmerged, with no CUDA rerun or installed-candidate claim. Review and merge prerequisites.

### November 9 2026 CUDA PR planning follow-up

Linked existing PR #2’s headless CUDA evidence and numerical repairs into
HAWA-001/002/006 and the execution plan. Replaced duplicate CPU/CUDA investigation
with PR review/integration and current-source device checks. The PR is open;
reported branch results are not merged, independently reproduced or installed-host
qualification. Scope and remaining work.

### November 9 2026 issue execution planning

Classified all 35 open issues by isolated Python/C# work, device requirements and
live Rhino/GH acceptance; proposed a bounded worker/PR pilot and serial host
queue for user review. This is a plan, not implemented sandbox infrastructure or
completed verification. Plan and
documentation review.

### November 9 2026 user-notes intake

Reconciled user feedback into HAWA-027–043 and existing open issues, with
provisional verification/workflow/research groupings for later triage. Missing
cells and overlap validation remain unreproduced hypotheses; HAWA-024’s scoped
repair remains closed. No implementation or runtime checks were performed.
Documentation review.

### November 9 2026 function testing gate

Added the source/signature/test matrix, coverage.py call evidence, Roslyn C#
inventory and Coverlet state-contract measurement. The ratchet rejects new or
changed untested functions, lost coverage and stale committed reports; PR CI uses
the base commit's baseline. Local evidence: 614 Python passes, 32 CUDA skips and
33 state-contract passes. Existing debt remains HAWA-026. No solver or host
behavior changed; hosted CI and the long numerical gates were not run for this
increment. [Review](docs/review-function-testing.md).

### November 9 2026 compatibility gate

- **HAWA-019 closed for finite compatibility coverage:** executable G6 products,
  independent accept/reject rules, exact evidence checks and enum/node drift tests.
  97,418 expected results, zero failures, 1,873 CUDA rows blocked. 575 Python tests
  and 33 state contracts pass locally. [Scope and evidence](docs/compatibility-matrix.md).
- Added annotated **31** (tunnel/probes/checkpoints) and **32** (translation/recorded
  particles); both run in Rhino. All 52 public nodes now appear in 30 idle GH
  definitions with no archive errors. This is not a fresh simulation of every old
  example or exhaustive arbitrary-graph coverage.
- **HAWA-020 closed:** matrix-discovered 2D streamline broadcasting failure repaired
  in immutable and legacy field paths; all field product rows and planar-seed
  regressions pass. No numerical tolerance was relaxed.


### November 9 2026 neutral coupling and failed-gate repairs

- **HAWA-016 closed for the startup/settling test:** preserved the failed 24³
  startup result, diagnosed absent initial turbulent stress, added sampled/filtered
  wall reference and verified analytic wall/drive identities. A 200k-step CPU
  rough-channel run passes the unchanged 2%/5%/5% settling criteria; the coarse
  log-law metric has one independent probe. Atmospheric model qualification remains
  HAWA-003/011. [Evidence](docs/neutral-coupling-review.md).
- **HAWA-017 closed:** convective outgoing reconstruction reduces the enlarged-domain
  shear-pulse error from 18.28% to 2.34% (10% limit). Rough/open corner corrections
  preserve mass and applied tangential impulse. Cropped-body halo ownership and
  CPU/MPS regressions pass.
- **HAWA-018 closed:** old precursor archives load six original inputs and append
  three defaults without missing-chunk warnings. Parameter GUIDs and source wires
  survive, and examples 28–30 save/reopen correctly.
- Added annotated **example 30**. Live Rhino: MPS 1000 steps, CPU recovery 400,
  pause, invalid-input withholding/recovery and close during run. Examples 28–29
  still run. Development bundle only; Windows/CUDA and full atmospheric validation
  remain unverified.

### November 9 2026 project tracking established

Added the open-work and implemented-capability registers, linked them from the
entry documentation, and established maintenance rules in `AGENTS.md`. This is a
documentation change, with no solver, runtime, GH archive or release change.
See the documentation review.

### Earlier completed work retained as evidence

These are a concise index of existing records, not newly verified completions:

- 0.4 closeout: frozen experimental feature baseline,
  bundled source/licences and supported examples; numerical limits remain.
- [0.5 native work](docs/review-full-v0.5.md): selected geometry, shared state and
  native/GH workflows; read the later cleanup follow-up before treating its old
  cleanup finding as current.
- [Legacy GH cleanup repair](docs/review-cleanup-v0.5.md): retained retry ownership
  and fault-injection coverage close that finding for the recorded host/build.
- [Boundary foundation repairs](docs/general-boundaries-review.md): mapped/curved
  composition, slip-edge and incoming/wall findings have scoped repairs and
  regressions. Broader boundary qualification remains open as HAWA-004.

## Recording completed work

Keep this inventory concise and update existing rows before adding overlapping
ones. Add dated history for meaningful completions, preserving the `HAWA-NNN` ID
when closing an issue. Include what changed, affected scope/version, actual
checks/device, omissions, remaining limits and a link to the review or report.
Distinguish implemented, locally verified, packaged and publicly released states.
Create newly discovered follow-up work in GitHub Issues and reference its GitHub
number. Preserve legacy HAWA IDs; do not allocate new ones.


### November 9 2026 combined Python / CUDA integration candidate

The merged study branch and remote main now combine with the missing strict CUDA
evidence-runner repairs. Fresh local verification: 806 suite passes, 82 device
skips, 33 contracts, zero coverage failures; 97,561 CPU G6 passes with 4,898 GPU
rows blocked; development package checks pass. This candidate is not an installed
release. Integration review. HAWA-001 and
atmospheric qualification remain unresolved; Windows acceptance stays separate.


### Integration review repairs (November 9, 2026)

HAWA-053 preserves imported wall-filter state on reset; HAWA-054 includes exterior
matrix/link preparation in the conservative preflight budget; HAWA-055 includes
verification tools/configuration/docs/examples in the source bundle. The coverage
test dependency is now in uv.lock. Fresh combined gate: 810 passes/82 skips,
33 contracts, no ratchet failures; actual bundled source collects all 892 tests.
These repairs are merged into main through PR #6; they do not establish Windows/host
qualification. Evidence.


### November 16 2026 — Opt-in native startup (#31 / HAWA-029)

The native command and panel now inspect existing state without creating the
block demonstration. An empty document shows a setup prompt; Select bodies and
Block preset remain explicit actions. Saved schema-1/schema-2 cases and explicit
GH creation retain their existing contracts. Production panel/command callbacks
are linked into automated C# contracts with event-capable host doubles.
[Review and verification scope](docs/review-panel-startup.md). PR review fixes make
first explicit presets a native saveable document change on Mac and validate
selected geometry/domain before publishing a case. The development candidate is
built and installed for Rhino 8.37 Mac verification: startup, rejected selection,
saved-case restoration, live GH binding/state and CPU/MPS selected-geometry
smoke checks passed. This is not merged or released; remaining acceptance and
platform omissions stay explicit under [issue #31](https://github.com/range-et/hawa-cfd/issues/31).

The requested follow-up adds top-level **Show preview / Hide preview** buttons.
They toggle native overlays while preserving the saved case and active solver;
hidden overlays no longer contribute to viewport extents. Visibility is persisted
with the existing view settings. This follow-up is built with 108 passing C#
contracts. The installed Rhino 8.37 Mac build passes live hide/show, saved hidden
restore and independent annotation-toggle checks; the user model reopened with
matching object IDs and settings.

Native annotations and legends now render in the foreground after field meshes,
with an independent **Annotations and legend** switch in View. Missing flags in
older archives default to visible. Drawing-order/visibility contracts pass;
CPU 30-step field captures verify native labels above the mesh. Broader 22/25/08
legibility remains under [#108](https://github.com/range-et/hawa-cfd/issues/108).

### November 16 2026 — Obstacle admission candidate (#83)

A shared background preflight now checks obstacle topology and bounded transverse
self-intersections in Geometry, Moving Body and native preparation; Geometry
Check reports the same result and explicit unsupported-geometry limits. Domain
structure/clearance checks precede GH voxelization and native case budget checks
precede preparation. No automatic geometry repair or thin-feature qualification.
Separate bodies and hollow/cropped cases retain their documented contracts.
Dedicated adapter source files enable measured headless tests for preparation,
replacement, cancellation and disposal. This is a local development candidate;
measured headless checks and bounded live GH/native CPU fixtures passed on the
combined development candidate. Remaining examples/lifecycle/release gates and
actual evidence are in the [review record](docs/review-obstacle-preflight.md).
Not merged or released; #83 remains open for its explicitly recorded remainder.

### November 16 2026 — Sequential host acceptance pilot (#39, partial)

Built a poll-driven developer control plane and Rhino MCP adapter for isolated
copies of examples 31/32. Requests have fresh run/sequence identities, explicit
scratch-document opt-in, deadlines and durable owned-document recovery. Failures
route through cooperative disposal and fresh resource audits. This is tooling,
not a completed full-gallery pass. After external Mac window/filter recovery,
two fresh CPU 31/32 runs and active cancellation reached zero owned resources;
four captures were inspected. Original examples are unchanged. [Guide](docs/host-acceptance-pilot.md)
and [review](docs/review-host-acceptance-pilot.md). Not released.

### November 16 2026 — Sampled quality provenance (#98, development)

The development report retains the quantity, value, threshold, step and time
behind sticky warning/rejection status, plus sampled Mach/density peaks. A
headless CPU/MPS reproduction identifies example 08's step-5 density transient
(about 5.197%) despite recovered final values. The native panel now includes
human-readable reasons; legacy checkpoint provenance remains explicitly unknown.
Live CPU example 08 and a native selected-body case retain the exact warning
after 300 steps; checkpoint round-trip and native warning wrapping inspected.
No solver/threshold change or physical-validation claim. Final combined measured
suites and CPU/MPS compatibility gate pass locally; CUDA remains blocked.
Not merged to main or released.
[Review and scope](docs/review-quality-provenance.md).

## November 16, 2026 — bounded numerical CSV export (#35, partial)

HAWA-033 now includes an opt-in instantaneous field CSV contract through the
existing Checkpoint action and Python export operation. Metadata and raw valid
values are captured together; independent tests cover units/positions, quoting,
mask validity, round-trip precision and failed/cancelled atomic writes. Legacy
NPZ and saved node contracts stay compatible. Fresh Rhino CPU field CSV/NPZ
readback matches every valid value and mask exactly within the
[reviewed scope](docs/review-numerical-export.md). No released or broader host
claim. Probe/load tables and wider native/installed UX remain open
on [#35](https://github.com/range-et/hawa-cfd/issues/35); baking is #34.

### November 16 2026 — Parent/child canvas roles (HAWA-034 / #36)

Example 33 now names its outer parent, local child/next parent and finer child
in group headings and guide panels. All 102 object identities, 92 functional
archive objects, wires and parameter values are preserved. A fresh Rhino CPU
copy completed three recordings and two boundary captures, with shared views
at 1.5 m and 9 m; owned resources returned to zero. No solver qualification or
release claim. [Review](docs/review-parent-child-canvas.md) and
[machine evidence](docs/verification-parent-child-canvas.json).

## November 17, 2026 — worker assertions and sensitivity diagnosis (#40)

CPU worker/collector mutation controls now pass the exact reviewed 1,757-mutant
policy (1,564 kills, 193 reviewed survivors). Fresh merged-main CPU suites and
measured coverage pass. Eight controlled wing runs identify strong vertical-face
and body-sampling sensitivity; the original grid/domain gate remains failed.
[Review and limits](docs/review-worker-and-wing-diagnosis.md).

## November 17, 2026 — saved wing-sweep viewing example (#40 partial)

The CPU/headless wing workflow now has a runnable saved HTML example with
identified CL/CD plots, candidate-linked mesh/load/probe/field views and escaped
provenance. A real two-angle CPU run is included; rejected points leave gaps.
Focused Python 3.9/3.12 tests and figure inspection pass. This is a viewing
artifact, not a checkpoint, public GH workflow, CSV integration or physical
qualification; #40 remains open. [Example](examples/headless-wing/README.md),
[review and limits](docs/review-wing-report-example.md).

## November 17, 2026 — finer wing resource admission (#40 partial)

The explicit CPU collector/recipe now admits up to 500000 cells per case while
retaining its existing aggregate sweep budgets. The requested 499041-cell wing
pilot used about 615 MiB peak RSS, with 0.123 s pause acknowledgement and 0.187 s
cancel/drain; no owned workers/sessions remained. Exact-cap and preallocation
rejection tests pass. The report now selects 10 mm cells by default, with an
explicit 25 mm `--coarse` option and matched physical averaging windows. Both fine-grid cases and matched-time coarse comparisons completed with
usable windows and zero resources after cleanup. The lift refinement screen
still fails (absolute CL changes 0.12780/0.11503 against 0.02); numerical
qualification remains open in #40. The original coarse report is preserved.
[Protocol](docs/wing-fine-report-protocol.md),
[pilot](docs/verification-wing-fine-preflight.json),
[fine-run evidence](docs/verification-wing-fine-report.json).
## November17,2026 — importable native workflow example

Example34 adds an idle Rhino document, a real CPU60-step checkpoint and a
walkthrough for dynamic viewing, field/probe CSV, explicit continuation and
Save data. Mac Rhino import/export/resume and exact same-machine CPU replay
passed. This is workflow evidence, not numerical qualification or a new release.
[Example](examples/native-prototype/34-save-import-resume.md) ·
[Review](docs/review-workflow-examples.md).

### November 24, 2026 — MPS teardown review repair (#76 partial)

Completed-job close now uses asynchronous session cleanup, and async control
captures its reply before released tensors become inaccessible. Deterministic
regressions cover cleanup ownership, failed-pause retry and immediate completion.
Live Rhino paused-memory acceptance remains open; this is not a release claim.
[Review and measured scope](docs/review-mps-cleanup-followup.md).

### November 24, 2026 — Capture admission review repair (#75 partial)

Capture submission checks budget estimates without compiling full-grid boundary
links. Both capture formats write to their validated expanded paths, and existing
dangling links fail before parent data is sampled. CPU round-trip and refusal
regressions pass; live example 33 acceptance remains open.
[Review and measured scope](docs/review-admission-followup.md).

### December 13, 2026 — v0.6 development build log and Windows CUDA / OpenFOAM evidence (#144–#148)

Merged headless Bouzidi mesh links (`#140`), CLI and STL/OBJ import (`#143`),
the quantitative validation suite (`#139`), MRT and Van Driest SGS modules
(`#141`, `#142`), physical case adapters (`#20`), slice/refinement/bootstrap/
atmosphere gates (`#16`–`#19`, `#21`, `#26`, `#27`), Auto solver defaults
(`#37`), Monad Dark and Light `HawaPanel` styling, onboarding examples 36
and 37, and `src/hawa/dispatch_v06.py` (`PR #148`). Headless Python and C#
coverage passed at 100% across 1,402 covered functions. On `main` commit
`080fe8a` (Windows, NVIDIA GeForce GTX 1050, `torch 2.7.1+cu118`): live
Rhino 8 `CUDA:0` runs completed 200/200 steps on examples 36 and 37 (`#18`),
the official CUDA device smoke gate passed 5/5, `mrt-v1` (`rel_u_diff 2.42e-6`)
and `vandriest-v1` (`rel_u_diff 1.04e-5`) passed CPU-vs-CUDA parity (`#141`,
`#142`), and a shared 3D laminar Poiseuille channel matched OpenFOAM 2606
`simpleFoam` within `0.19%` centerline and `0.79%` L2 profile difference
(`#20`). Evidence comments were attached to `#18`, `#20`, `#141`, and `#142`.
Apple Silicon MPS qualification, macOS Rhino 8 host checks, and C#/GH runtime
wiring to `dispatch_v06_json` remain open.
[v0.6 build log](docs/build-log-v0.6.md).

### December 17, 2026 — Slate v0.2.0 upgrade and 17 compiled reusable Flows (#153)

Pinned `"slateToolVersion": "0.2.0"` in `slate/slate.json` with Jev
(`typesafe/jev-1.14`) enabled, authored 17 pure multi-atom Flows under
`slate/flows/hawa/flows/`, and compiled them into `src/hawa/flows.py` without
modifying `src/hawa/plugin.py`. Added full positive, failure, and invalid-input
tests in `tests/test_flows.py` (84/84 statements, 100% coverage; 1,419 covered
headless functions across the repository; 8/8 CI checks passed and Greptile
approved). [v0.6 build log](docs/build-log-v0.6.md).

### December 16, 2026 — Apple Silicon MPS qualification, paused-poll fix (`#76`), and `0.6.0` packaging (`PR #150`)

Merged `PR #150` (`CaseHub.Tick()` now stops 5 Hz `status` polling once a
session settles in `paused`/`completed`/`ready`/`failed`/`cancelled`, and
`CaseHub.Run()` clears stale `StatusData` on resume; 165/165 C#
`StateContracts` and 1,402/1,402 strict headless covered functions passed).
Verified headless Apple Silicon MPS on M3 Max (`080fe8a`, Python 3.9.25,
`torch 2.8.0`, `overlapping-jobs=0`): `scripts/device_smoke.py --device mps`
passed 5/5 (`1m 24s`), `mrt-v1` (`rel_u_diff 1.741e-6`) and `vandriest-v1`
(`rel_u_diff 7.470e-6`) passed CPU-vs-MPS parity (`#141`, `#142`), and
`pytest -k mps` passed 114 tests (1 skipped, 0 failed). Bumped package version
and build defaults to `0.6.0` (`pyproject.toml`, `plugin/*/*.csproj`,
`scripts/build_plugin.py`). Live macOS Rhino 8 paused-RSS/onboarding checks and
`EmbeddedRuntime.cs` wiring to `dispatch_v06_json` remain open.
