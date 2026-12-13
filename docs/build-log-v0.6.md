# Hawa v0.6 Development Build Log

Date: December 13, 2026.

Hawa remains an experimental embedded CFD plugin for Rhino 8 and Grasshopper. This page records the code, interfaces, tests, and example files merged on `main` since v0.5 (`PR #144`, `PR #145`, `PR #146`, and `PR #147`).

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

- **Headless Python and C# coverage:** `functions` CI passed at 100% headless function and line coverage across 1,397 covered functions (`PR #146`, `PR #147`).
- **Automated suites:** Python 3.9, Python 3.12 (2,936+ tests), Ruff 3.9 syntax guard, CPU smoke against FP64 reference, `cli mutations`, and `runtime-admission mutations` all passed on `main`.
- **Live Rhino 8 checks:** Verified Monad Dark `HawaPanel` and a 100-step Auto block run on Windows Rhino 8. Verified an 80-step curved-wall sphere run and Grasshopper loading of examples 36 and 37.

### Open Qualification Gaps (Not Complete)

1. `src/hawa/plugin.py` remains pinned by four historical mutation policy files (`native-data`, `numerical-export`, `status-truth`, `validity-foundation`). Wiring `mrt-v1`, `vandriest-v1`, and slice velocity `vectors` into `plugin.py` requires refreshing those four mutation studies on Linux.
2. CUDA and Apple MPS device qualification runs remain open for `#141`, `#142`, `#27`, `#26`, and `#21`.
3. External OpenFOAM solver execution remains open for `#20`.
4. Live Rhino acceptance of example 36 and example 37 `Run = true` completion remains open for `#18`.
