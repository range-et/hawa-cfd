from __future__ import annotations

import numpy as np
import pytest
import torch

from hawa.atmosphere_delivery import evaluate_atmosphere_delivery_checklist
from hawa.atmosphere_nesting import (
    compute_turbulence_statistics,
    evaluate_aij_hit_rate,
    evaluate_nesting_transfer_gate,
)
from hawa.atmosphere_stability import (
    apply_sponge_relaxation,
    assess_long_window_stationarity,
    sponge_damping_profile,
)


def test_sponge_damping_profile_ramps_and_validation() -> None:
    sigma = sponge_damping_profile([8, 6, 4], 2, 0.4, ["x+", "y-", "z+"])
    assert sigma.shape == (8, 6, 4)
    assert sigma.dtype == np.float64
    # Interior untouched
    assert sigma[2, 3, 1] == 0.0
    # x+ ramp: index 6 -> d=0.5 -> 0.1, index 7 -> d=1.0 -> 0.4
    assert sigma[6, 3, 1] == pytest.approx(0.1)
    assert sigma[7, 3, 1] == pytest.approx(0.4)
    # y- ramp: index 0 -> 0.4, index 1 -> 0.1
    assert sigma[2, 0, 1] == pytest.approx(0.4)
    assert sigma[2, 1, 1] == pytest.approx(0.1)
    # Corner takes max (does not exceed sigma_max)
    assert sigma[7, 0, 3] == pytest.approx(0.4)

    # Empty open_faces produces zero field
    zeros = sponge_damping_profile((4, 4, 4), 1, 1.0, set())
    assert np.all(zeros == 0.0)

    # Validation errors
    with pytest.raises(ValueError, match="shape must be 3 ints >= 4"):
        sponge_damping_profile([8, 8], 2, 0.2, ["x+"])
    with pytest.raises(ValueError, match="shape must be 3 ints >= 4"):
        sponge_damping_profile([True, 8, 8], 2, 0.2, ["x+"])
    with pytest.raises(ValueError, match="shape must be 3 ints >= 4"):
        sponge_damping_profile([3, 8, 8], 2, 0.2, ["x+"])
    with pytest.raises(ValueError, match="thickness >= 1 and 0 < sigma_max <= 1 required"):
        sponge_damping_profile([8, 8, 8], 0, 0.2, ["x+"])
    with pytest.raises(ValueError, match="thickness >= 1 and 0 < sigma_max <= 1 required"):
        sponge_damping_profile([8, 8, 8], True, 0.2, ["x+"])
    with pytest.raises(ValueError, match="thickness >= 1 and 0 < sigma_max <= 1 required"):
        sponge_damping_profile([8, 8, 8], 2, 0.0, ["x+"])
    with pytest.raises(ValueError, match="thickness >= 1 and 0 < sigma_max <= 1 required"):
        sponge_damping_profile([8, 8, 8], 2, 1.5, ["x+"])
    with pytest.raises(ValueError, match="thickness >= 1 and 0 < sigma_max <= 1 required"):
        sponge_damping_profile([8, 8, 8], 2, float("nan"), ["x+"])
    with pytest.raises(ValueError, match="open_faces must contain valid face names"):
        sponge_damping_profile([8, 8, 8], 2, 0.2, "x+")
    with pytest.raises(ValueError, match="open_faces must contain valid face names"):
        sponge_damping_profile([8, 8, 8], 2, 0.2, ["top"])


def test_apply_sponge_relaxation_and_live_d3q19_damping() -> None:
    # Basic list/numpy inputs and torch Tensor inputs
    f = torch.ones((19, 8, 4, 4), dtype=torch.float64) * 2.0
    feq = torch.ones((19, 8, 4, 4), dtype=torch.float64)
    sigma = sponge_damping_profile((8, 4, 4), 2, 0.5, ["x+"])

    out = apply_sponge_relaxation(f, feq, sigma)
    assert out.shape == f.shape
    # Interior unchanged
    assert torch.allclose(out[:, 0, :, :], f[:, 0, :, :])
    # Outlet boundary damped halfway toward equilibrium
    assert torch.allclose(out[:, 7, :, :], torch.full((19, 4, 4), 1.5, dtype=torch.float64))
    # Original tensor not mutated in place
    assert float(f[0, 7, 0, 0]) == 2.0

    # Pure Python list path + tensor sigma path
    out2 = apply_sponge_relaxation([[2.0, 2.0]], torch.tensor([[1.0, 1.0]]), torch.tensor([0.0, 1.0]))
    assert float(out2[0, 0]) == pytest.approx(2.0)
    assert float(out2[0, 1]) == pytest.approx(1.0)

    # Validation errors
    with pytest.raises(ValueError, match="Incompatible sponge shapes"):
        apply_sponge_relaxation(torch.ones((19, 4, 4, 4)), torch.ones((19, 5, 4, 4)), np.zeros((4, 4, 4)))
    with pytest.raises(ValueError, match="Incompatible sponge shapes"):
        apply_sponge_relaxation(torch.ones((19, 4, 4, 4)), torch.ones((19, 4, 4, 4)), np.zeros((5, 4, 4)))
    with pytest.raises(ValueError, match="Incompatible sponge shapes"):
        apply_sponge_relaxation(torch.ones((19, 4, 4, 4)), torch.ones((19, 4, 4, 4)), np.full((4, 4, 4), 1.2))
    with pytest.raises(ValueError, match="Incompatible sponge shapes"):
        apply_sponge_relaxation(torch.ones((19, 4, 4, 4)), torch.ones((19, 4, 4, 4)), np.full((4, 4, 4), float("nan")))


def test_assess_long_window_stationarity() -> None:
    steady = [1.0 + 0.002 * (i % 2) for i in range(40)]
    res = assess_long_window_stationarity(steady, window_fraction=0.5, max_drift=0.05)
    assert res["passed"] is True
    assert res["relative_drift"] < 1e-6
    assert res["window_samples"] == 20

    drifting = [1.0 + 0.05 * i for i in range(20)]
    res_fail = assess_long_window_stationarity(drifting, window_fraction=0.5, max_drift=0.05)
    assert res_fail["passed"] is False
    assert res_fail["relative_drift"] > 0.05

    # Validation errors
    with pytest.raises(ValueError, match="Invalid stationarity parameters"):
        assess_long_window_stationarity(steady, window_fraction=True)
    with pytest.raises(ValueError, match="Invalid stationarity parameters"):
        assess_long_window_stationarity(steady, window_fraction=0.0)
    with pytest.raises(ValueError, match="Invalid stationarity parameters"):
        assess_long_window_stationarity(steady, max_drift=0.0)
    with pytest.raises(ValueError, match="series must be a finite 1D array"):
        assess_long_window_stationarity([1.0, 2.0, 3.0])
    with pytest.raises(ValueError, match="series must be a finite 1D array"):
        assess_long_window_stationarity([[1.0] * 8])
    with pytest.raises(ValueError, match="series must be a finite 1D array"):
        assess_long_window_stationarity([1.0] * 7 + [float("nan")])


def test_turbulence_statistics_aij_hit_rate_and_nesting_gate() -> None:
    # (T=2, 3, 2) velocity history
    u_hist = np.array(
        [
            [[1.0, 2.0], [0.0, 0.0], [0.0, 0.0]],
            [[3.0, 2.0], [0.0, 0.0], [0.0, 0.0]],
        ],
        dtype=np.float64,
    )
    stats = compute_turbulence_statistics(u_hist)
    assert stats["mean_u"].shape == (3, 2)
    assert stats["tke"].shape == (2,)
    assert stats["tke"][0] == pytest.approx(0.5)
    assert stats["tke"][1] == pytest.approx(0.0)
    assert stats["turbulence_intensity"][0] == pytest.approx(np.sqrt(1.0 / 3.0) / 2.0)

    with pytest.raises(ValueError, match="u_history must be finite"):
        compute_turbulence_statistics([[1.0, 0.0, 0.0]])
    with pytest.raises(ValueError, match="u_history must be finite"):
        compute_turbulence_statistics([[1.0, 0.0], [2.0, 0.0]])
    with pytest.raises(ValueError, match="u_history must be finite"):
        compute_turbulence_statistics([[1.0, 0.0, float("nan")], [2.0, 0.0, 0.0]])

    # AIJ hit rate
    hr = evaluate_aij_hit_rate([1.0, 2.1, 3.0], [1.0, 2.0, 3.0], abs_tol=0.05, rel_tol=0.25)
    assert hr["hit_rate"] == pytest.approx(1.0)
    assert hr["rms_error"] == pytest.approx(np.sqrt(0.01 / 3.0))

    with pytest.raises(ValueError, match="abs_tol and rel_tol"):
        evaluate_aij_hit_rate([1.0], [1.0], abs_tol=True)
    with pytest.raises(ValueError, match="abs_tol and rel_tol"):
        evaluate_aij_hit_rate([1.0], [1.0], rel_tol=-0.1)
    with pytest.raises(ValueError, match="nonempty finite arrays"):
        evaluate_aij_hit_rate([], [])
    with pytest.raises(ValueError, match="nonempty finite arrays"):
        evaluate_aij_hit_rate([1.0], [1.0, 2.0])
    with pytest.raises(ValueError, match="nonempty finite arrays"):
        evaluate_aij_hit_rate([1.0, float("inf")], [1.0, 2.0])

    # Nesting transfer gate (unchanged defaults: 0.10, 0.25, 0.66)
    gate_ok = evaluate_nesting_transfer_gate(
        parent_mean=[1.0, 2.0, 3.0],
        child_mean=[1.02, 1.98, 3.01],
        parent_tke=[0.2, 0.3, 0.4],
        child_tke=[0.21, 0.29, 0.41],
    )
    assert gate_ok["passed"] is True
    assert gate_ok["failures"] == []

    gate_fail = evaluate_nesting_transfer_gate(
        parent_mean=[1.0, 2.0, 3.0],
        child_mean=[3.0, 0.1, 6.0],
        parent_tke=[0.2, 0.3, 0.4],
        child_tke=[0.8, 0.05, 1.2],
    )
    assert gate_fail["passed"] is False
    assert set(gate_fail["failures"]) == {"mean_rms", "hit_rate", "tke_l2"}

    with pytest.raises(ValueError, match="Invalid nesting gate thresholds"):
        evaluate_nesting_transfer_gate([1.0], [1.0], [0.1], [0.1], max_mean_rms=True)
    with pytest.raises(ValueError, match="Invalid nesting gate thresholds"):
        evaluate_nesting_transfer_gate([1.0], [1.0], [0.1], [0.1], max_tke_l2=0.0)
    with pytest.raises(ValueError, match="Invalid nesting gate thresholds"):
        evaluate_nesting_transfer_gate([1.0], [1.0], [0.1], [0.1], min_hit_rate=1.5)


def test_atmosphere_delivery_checklist() -> None:
    all_passed = {
        "numerical_precision": "passed",
        "rough_wall_traction": "passed",
        "long_window_stability": "passed",
        "nested_transfer_stats": "passed",
        "live_host_acceptance": "passed",
    }
    res_ok = evaluate_atmosphere_delivery_checklist(all_passed)
    assert res_ok["ready_for_qualification"] is True
    assert len(res_ok["passed_gates"]) == 5
    assert res_ok["failed_gates"] == []
    assert res_ok["unmeasured_gates"] == []
    assert res_ok["rescoped_gates"] == []

    partial = {
        "numerical_precision": "passed",
        "rough_wall_traction": "failed",
        "long_window_stability": "re-scoped",
    }
    res_partial = evaluate_atmosphere_delivery_checklist(partial)
    assert res_partial["ready_for_qualification"] is False
    assert res_partial["passed_gates"] == ["numerical_precision"]
    assert res_partial["failed_gates"] == ["rough_wall_traction"]
    assert res_partial["rescoped_gates"] == ["long_window_stability"]
    assert res_partial["unmeasured_gates"] == ["nested_transfer_stats", "live_host_acceptance"]

    with pytest.raises(ValueError, match="gates must be a dict"):
        evaluate_atmosphere_delivery_checklist(["numerical_precision"])
    with pytest.raises(ValueError, match="gates must be a dict"):
        evaluate_atmosphere_delivery_checklist({"unknown_gate": "passed"})
    with pytest.raises(ValueError, match="Invalid gate status"):
        evaluate_atmosphere_delivery_checklist({"numerical_precision": "skipped"})
    with pytest.raises(ValueError, match="Invalid gate status"):
        evaluate_atmosphere_delivery_checklist({"numerical_precision": []})
