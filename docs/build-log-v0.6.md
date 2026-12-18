# Hawa v0.6 Development Build Log

Date: December 13, 2026.

Hawa remains an experimental embedded CFD plugin for Rhino 8 and Grasshopper. This page records the code, interfaces, tests, and example files merged on `main` since v0.5 (`PR #144` through `PR #153`).

## Summary of Changes

1. Headless sub-grid Bouzidi wall link generation from closed triangle meshes (`#140`, `src/hawa/mesh_links.py`).
2. Headless STL and OBJ mesh import plus a general CLI case runner (`#143`, `src/hawa/mesh_io.py`, `src/hawa/case_cli.py`, `hawa-case`).
3. Standalone quantitative validation suite for Poiseuille flow, Ghia lid-driven cavity, and cylinder drag and Strouhal extraction (`#139`, `src/hawa/validation.py`).
4. Orthogonal D3Q19 MRT collision and Van Driest wall-damped Smagorinsky SGS modules (`#141`, `#142`, `src/hawa/mrt_collision.py`, `src/hawa/sgs_damped.py`).
5. Solver-agnostic SI physical case schema, LBM and OpenFOAM adapters, and shared probe comparison (`#20`, `src/hawa/physical_case.py`).
6. Headless vector slice sampling, fixed-legend normalization, refinement topology checks, bootstrap diagnostics, and onboarding specs (`#17`, `#19`, `#16`, `#18`).
7. Neutral atmosphere sponge damping, long-window stationarity, AIJ hit-rate nesting gate, and fail-closed delivery checklist (`#27`, `#26`, `#21`).
8. Shared `Auto` solver policy, `Air` and `Water` fluid presets, and Monad Dark and Light panel styling (`#37`).
9. Auto-enabled curved walls, viewport vector rendering, refinement summaries, and two annotated Grasshopper onboarding examples (`#17`, `#18`, `#19`, `#16`).
10. Slate v0.2.0 tooling pin (`slate/slate.json`) and 17 reusable compiled Flows (`PR #153`, `slate/flows/hawa/flows/`, `src/hawa/flows.py`).

## Native Rhino Panel (Monad Theme and Auto Defaults)

The native Rhino panel (`plugin/Hawa.Rhino/HawaPanel.cs`) reads tokens from the upstream `design-tokens/` submodule (`range-et/monad_system`) through `plugin/Hawa.Shared/MonadTheme.cs`.

- Controls use monochrome neutral ink on Carbon Ground (`#0D0D0C`) in dark mode or Warm Paper (`#F4F2EC`) in light mode.
- Status lines use five signal colors only: Information, Warning, Start, End, and Alert.
- Cards and notices use flat hairline borders with no left-edge accent bars.
- The Setup tab displays **Fluid preset** (`air`, `water`, `custom`) and the plain-language **Auto** solver summary above the fold.
- Domain coordinates, raw viscosity, density, Mach number, manual collision override, and six-face boundaries sit inside a collapsed **Advanced domain, solver and boundaries** expander.

![Monad Dark HawaPanel Setup tab with Fluid preset, Auto solver summary, and collapsed Advanced expander](captures/v06/01-monad-panel-setup.png)

The View tab adds **Vector arrows**, **Vector projection** (`in-plane` or `3d`), and a **Panel theme** (`dark` or `light`) selector.

![Monad Dark HawaPanel View tab with field display, Vector arrows, and theme controls](captures/v06/02-monad-panel-view.png)

## Live Rhino 8 Viewport Results

### Auto Solver on Block Starter (100 Steps, CPU)

Running the block starter with `collision = auto`, `cell = 0.5 m`, and `speed = 2.0 m/s` completed 100 of 100 steps on CPU (`t = 0.5774 s`, `Quality: within-tested-envelope`).

![Live Rhino 8 viewport displaying 100-step Auto CFD speed slice around the block starter](captures/v06/03-auto-block-cfd.jpg)

### Auto Curved Walls on Selected Sphere (80 Steps, CPU)

Selecting closed Rhino meshes or solid Breps in `HawaPanel` automatically enables `curved_walls = true` (`plugin/Hawa.Rhino/NativeSelection.cs`). A 1.2 m sphere ran 80 of 80 steps on CPU with `collision = auto` and displayed a smooth clipped circular wall boundary (`Clipped boundary · stationary wall speed = 0`).

![Live Rhino 8 viewport displaying 80-step curved-wall sphere CFD speed slice with clipped circular boundary](captures/v06/04-curved-sphere-bouzidi.jpg)

## Grasshopper Integration and Onboarding Examples

### Auto Solver Canvas Badge

`CaseComponent` (`plugin/Hawa.Grasshopper/BoundaryPreviewComponents.cs`) resolves `collision = auto` from domain spacing, inlet speed, and fluid viscosity. The component displays the selected model directly under the node (`auto → smagorinsky-v1` or `auto → regularized`).

![Grasshopper canvas displaying Hawa Domain, Hawa Physics, and Hawa Case with auto to smagorinsky-v1 badge](captures/v06/05-gh-auto-case-badge.png)

### Example 36: Drone Part in Air (`examples/grasshopper/36-drone-part-air-auto.gh`)

This definition models a stationary airframe block in air (`20 C`, `U = 5.0 m/s`, `dx = 0.1 m`) using standard Grasshopper box and mesh geometry with `Run = false` on open. Limits: no spinning rotors, no aeroelastic deformation, and no wind-tunnel validation claim.

![Grasshopper onboarding example 36 for a stationary drone body in air](captures/v06/06-gh-example-36-drone-air.png)

### Example 37: Submerged Rudder in Water (`examples/grasshopper/37-submerged-rudder-water-auto.gh`)

This definition models a fully submerged rudder block in water (`20 C`, `U = 2.0 m/s`, `dx = 0.2 m`) using standard Grasshopper box and mesh geometry with `Run = false` on open. Limits: no free surface, no cavitation, and no towing-tank validation claim.

![Grasshopper onboarding example 37 for a submerged rudder in water](captures/v06/07-gh-example-37-rudder-water.png)

## Verification Evidence and Open Limits

- **Headless Python and C# coverage:** `functions` CI passed at 100% headless function and line coverage across 1,419 covered functions (`PR #146`, `PR #147`, `PR #148`, `PR #153`).
- **Automated suites:** Python 3.9, Python 3.12 (2,936+ tests), Ruff 3.9 syntax guard, CPU smoke against FP64 reference, `cli mutations`, and `runtime-admission mutations` all passed on `main` (`080fe8a`).
- **Live Rhino 8 checks (`#18`):** Verified Monad Dark `HawaPanel`, a 100-step Auto block run, and an 80-step curved-wall sphere run on Windows Rhino 8. Verified `Run = true` completion on `CUDA:0` for both onboarding examples:
  - `36-drone-part-air-auto.gh`: resolved `auto → smagorinsky-v1`, completed 200 of 200 steps in `2.27 s`, `within-tested-envelope`, relative mass change `0.00135`, zero errors.
  - `37-submerged-rudder-water-auto.gh`: resolved `auto → smagorinsky-v1`, completed 200 of 200 steps in `2.30 s`, `within-tested-envelope`, relative mass change `-0.000146`, zero errors.
- **Windows CUDA qualification (`#141`, `#142`, `#57`):** Ran on commit `080fe8a` with an NVIDIA GeForce GTX 1050 (4096 MiB, SM 6.1, driver `528.79`, Python 3.9.25, `torch 2.7.1+cu118`):
  - Official device smoke gate (`scripts/device_smoke.py --device cuda`): 5 of 5 cases passed (`engine-2d`, `kbc-near-equilibrium`, `neutral-shifted-regularized`, `moving-sphere`, `curved-wall-channel`) in `1m 33s`.
  - `mrt-v1` CPU versus CUDA parity (`12 × 8 × 8`, 20 steps, bounded `rtol <= 3e-4`): `rel_u_diff = 2.42e-6`, `max_abs_u_diff = 2.86e-6`, `max_abs_p_diff = 1.17e-4` (pass).
  - `vandriest-v1` CPU versus CUDA parity (`12 × 8 × 8`, 20 steps, bounded `rtol <= 3e-4`): `rel_u_diff = 1.04e-5`, `max_abs_u_diff = 1.30e-5`, `max_abs_p_diff = 3.50e-4` (pass).
- **External OpenFOAM comparison (`#20`):** Ran one shared 3D laminar plane-Poiseuille channel (`2.0 × 0.2 × 0.8 m`, `dx = 0.05 m`, `U_mean = 1.0 m/s`, `U_peak = 1.5 m/s`, `nu = 0.05 m²/s`, `Re_H = 16`):
  - Hawa LBM (`hawa-nee-v1` and `mrt-v1`, GTX 1050 CUDA, 2,500 steps): centerline `u_x = 1.4907 m/s`, L2 error versus analytic `1.37%`, `within-tested-envelope`.
  - OpenFOAM 2606 (`simpleFoam` laminar, WSL2 Ubuntu, 500 iterations): centerline `u_x = 1.4879 m/s`, L2 error versus analytic `0.81%`.
  - Cross-solver agreement (Hawa LBM CUDA versus OpenFOAM 2606): centerline relative difference `0.19%`, 7-probe vertical profile L2 relative difference `0.79%`.
- **Apple Silicon macOS MPS qualification (`#141`, `#142`, `#76`):** Ran on commit `080fe8a` (macOS Apple Silicon M3 Max, Python 3.9.25, `torch 2.8.0`, `overlapping-jobs=0`):
  - Official device smoke gate (`scripts/device_smoke.py --device mps`): 5 of 5 cases passed (`engine-2d`, `kbc-near-equilibrium`, `neutral-shifted-regularized`, `moving-sphere`, `curved-wall-channel`) in `1m 24s`.
  - `mrt-v1` CPU versus MPS parity (`12 × 8 × 8`, 20 steps, bounded `rtol <= 3e-4`): `rel_u_diff = 1.741e-6`, `max_abs_u_diff = 6.322e-6`, `max_abs_p_diff = 4.671e-4` (pass).
  - `vandriest-v1` CPU versus MPS parity (`12 × 8 × 8`, 20 steps, bounded `rtol <= 3e-4`): `rel_u_diff = 7.470e-6`, `max_abs_u_diff = 2.313e-5`, `max_abs_p_diff = 1.402e-3` (pass).
  - MPS-filtered pytest suite (`pytest -k mps`): 114 passed, 1 skipped (`test_couette_moving_reflection_matches_analytic_profile[mps]`), 0 failed (`1m 54s`).
  - Paused RSS / teardown (`#76`, `PR #150`): Headless `64 × 48 × 32` MPS sampling recorded flat RSS (`308.9 MB`, `0.1–0.2%` CPU) while paused and 93% driver memory release (`146.7 → 10.7 MB`) on `close`. `PR #150` stopped `CaseHub.Tick()` from issuing 5 Hz `status` calls on settled `paused`/`completed` sessions (165/165 C# `StateContracts` passed).
- **Issue evidence links:** Recorded fresh verification comments on GitHub issues `#18`, `#20`, `#141`, and `#142`.

### Open Qualification Gaps (Not Complete)

1. `src/hawa/dispatch_v06.py` runs `mrt-v1`, `vandriest-v1`, and atomic slice velocity `vectors` on live `Session` objects without breaking the four historical `plugin.py` mutation policy hashes. Wiring `EmbeddedRuntime.cs` to call `dispatch_v06_json` remains open as a host-layer update.
2. Live macOS Rhino 8 host checks (including live paused-RSS confirmation for `#76` and onboarding examples `#18`) and atmospheric nesting/turbulence qualification (`#27`, `#26`, `#21`) remain open.
3. C# and Grasshopper runtime solver-switch lifecycle remains open for `#20`.
