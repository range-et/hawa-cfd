"""Regression tests for #75: early admission, output path validation, and actionable messages."""
from pathlib import Path
import os
import stat

import numpy as np
import pytest

from hawa.admission import (
    check_capture_budget,
    preflight_job,
    validate_new_output_dir,
    validate_new_output_file,
)
from hawa.boundary_data import capture as capture_v1
from hawa.boundary_series import capture as capture_v2, validate_attachment
from hawa.jobs import dispatch_job
from hawa.plugin import check_case
from hawa.refinement import check_refinement


def _basic_spec(shape=(8, 6, 6), memory_limit_mb=1024):
    return {
        "shape": list(shape),
        "dx": 0.1,
        "speed": 1.0,
        "viscosity": 0.01,
        "density": 1.225,
        "mach": 0.05,
        "collision": "bgk",
        "memory_limit_mb": memory_limit_mb,
    }


def _neutral_external_spec(shape=(12, 12, 12), memory_limit_mb=1024):
    patches = [
        {"id": "x-", "face": "x-", "condition": {"type": "velocity", "velocity": [5.0, 0.0, 0.0], "profile": "neutral"}},
        {"id": "x+", "face": "x+", "condition": {"type": "open", "velocity": [0.0, 0.0, 0.0], "pressure_pa": 0.0, "profile": "neutral", "backflow_mode": "velocity"}},
        {"id": "y-", "face": "y-", "condition": {"type": "open", "velocity": [5.0, 0.0, 0.0], "pressure_pa": 0.0, "profile": "neutral", "backflow_mode": "velocity"}},
        {"id": "y+", "face": "y+", "condition": {"type": "open", "velocity": [5.0, 0.0, 0.0], "pressure_pa": 0.0, "profile": "neutral", "backflow_mode": "velocity"}},
        {"id": "z-", "face": "z-", "condition": {"type": "wall", "velocity": [0.0, 0.0, 0.0]}},
        {"id": "z+", "face": "z+", "condition": {"type": "slip"}},
    ]
    return {
        "shape": list(shape),
        "dx": 0.5,
        "speed": 5.0,
        "viscosity": 1.5e-5,
        "density": 1.225,
        "mach": 0.05,
        "collision": "shifted-regularized-sgs-v1",
        "boundaries": ["periodic", "periodic", "periodic", "periodic", "wall", "slip"],
        "boundary_set": {"schema": 1, "patches": patches},
        "boundary_method": "shifted-links-v1",
        "neutral_precursor": {
            "schema": 1,
            "experimental": True,
            "mode": "external",
            "reference_height_m": 2.0,
            "roughness_length_m": 0.01,
            "smagorinsky_constant": 0.17,
            "perturbation_fraction": 0.02,
        },
        "memory_limit_mb": memory_limit_mb,
    }


def test_check_case_reports_full_estimate_with_series_reserve():
    v1_report = check_case(_basic_spec())
    assert v1_report["memory_limit_mb"] == 1024
    assert v1_report["series_reserve_mb"] == 64
    assert v1_report["estimated_peak_with_series_mb"] == pytest.approx(v1_report["estimated_peak_mb"] + 64)

    v2_report = check_case(_neutral_external_spec())
    assert v2_report["memory_limit_mb"] == 1024
    assert v2_report["series_reserve_mb"] == 512
    assert v2_report["estimated_peak_with_series_mb"] == pytest.approx(v2_report["estimated_peak_mb"] + 512)


def test_budget_refusal_messages_name_budget_and_settings():
    from hawa.cases import CASES
    example_name = next(iter(CASES))
    with pytest.raises(ValueError) as exc_example:
        check_case({"example": example_name, "size": 128, "memory_limit_mb": 1})
    msg = str(exc_example.value)
    assert "1 MiB" in msg
    assert "case memory budget" in msg
    assert "memory_limit_mb" in msg

    with pytest.raises(ValueError) as exc_case:
        check_case(_basic_spec(shape=(40, 40, 40), memory_limit_mb=10))
    msg = str(exc_case.value)
    assert "10 MiB" in msg
    assert "case budget" in msg
    assert "dx" in msg
    assert "memory_limit_mb" in msg

    coarse = _basic_spec(shape=(20, 20, 20), memory_limit_mb=8)
    fine = _basic_spec(shape=(20, 20, 20), memory_limit_mb=8)
    fine["dx"] = 0.05
    fine["refinement_lower"] = [4, 4, 4]
    fine["refinement_upper"] = [13, 13, 13]
    fine["origin"] = [0.4, 0.4, 0.4]
    with pytest.raises(ValueError) as exc_ref:
        check_refinement({"case": coarse, "fine_case": fine, "steps": 10})
    msg = str(exc_ref.value)
    assert "8 MiB" in msg
    assert "Combined coarse/fine memory" in msg
    assert "memory_limit_mb" in msg


def test_capture_refuses_over_budget_before_reading_manifest(tmp_path):
    missing_manifest = tmp_path / "never_opened_manifest.json"
    out_v1 = tmp_path / "v1.npz"
    spec_v1 = _basic_spec(shape=(10, 10, 10), memory_limit_mb=32)
    with pytest.raises(ValueError) as exc_v1:
        capture_v1(missing_manifest, spec_v1, out_v1)
    assert "64 MiB boundary series reserve" in str(exc_v1.value)
    assert "32 MiB case budget" in str(exc_v1.value)
    assert "memory_limit_mb" in str(exc_v1.value)

    out_v2 = tmp_path / "v2.npz"
    spec_v2 = _neutral_external_spec(shape=(12, 12, 12), memory_limit_mb=256)
    with pytest.raises(ValueError) as exc_v2:
        capture_v2(missing_manifest, spec_v2, out_v2)
    assert "512 MiB boundary series reserve" in str(exc_v2.value)
    assert "256 MiB case budget" in str(exc_v2.value)
    assert "memory_limit_mb" in str(exc_v2.value)

    # Already-attached spec does not double-count reserve
    spec_ok = _basic_spec(shape=(8, 6, 6), memory_limit_mb=1024)
    assert check_capture_budget(spec_ok, 64)["valid"] is True


def test_validate_new_output_file_and_dir_reject_bad_paths_cleanly(tmp_path):
    with pytest.raises(ValueError, match="Choose an output file path"):
        validate_new_output_file("   ")

    existing = tmp_path / "exists.npz"
    existing.write_bytes(b"data")
    with pytest.raises(ValueError, match="Output file already exists"):
        validate_new_output_file(existing)

    missing_dir = tmp_path / "no_such_dir" / "out.npz"
    with pytest.raises(ValueError, match="Output folder does not exist"):
        validate_new_output_file(missing_dir)

    ro_dir = tmp_path / "readonly"
    ro_dir.mkdir()
    ro_dir.chmod(stat.S_IRUSR | stat.S_IXUSR)
    try:
        if not os.access(str(ro_dir), os.W_OK):
            with pytest.raises(ValueError, match="Output folder is not writable"):
                validate_new_output_file(ro_dir / "out.npz")
            with pytest.raises(ValueError, match="Output folder parent is not writable"):
                validate_new_output_dir(ro_dir / "nested" / "run_dir")
    finally:
        ro_dir.chmod(stat.S_IRWXU)

    with pytest.raises(ValueError, match="Choose an output folder path"):
        validate_new_output_dir("")

    existing_dir = tmp_path / "existing_dir"
    existing_dir.mkdir()
    with pytest.raises(ValueError, match="Output folder already exists"):
        validate_new_output_dir(existing_dir)

    valid_file = tmp_path / "fresh.npz"
    assert validate_new_output_file(valid_file) == valid_file
    valid_dir = tmp_path / "fresh_dir"
    assert validate_new_output_dir(valid_dir) == valid_dir.resolve()


def test_dispatch_job_rejects_bad_output_paths_before_starting(tmp_path):
    existing_dir = tmp_path / "taken_run"
    existing_dir.mkdir()
    with pytest.raises(ValueError, match="Output folder already exists"):
        dispatch_job({
            "op": "evaluate_submit",
            "kind": "record",
            "case": _basic_spec(),
            "steps": 10,
            "interval": 5,
            "directory": str(existing_dir),
        })

    existing_file = tmp_path / "taken.npz"
    existing_file.write_bytes(b"x")
    with pytest.raises(ValueError, match="Output file already exists"):
        dispatch_job({
            "op": "evaluate_submit",
            "kind": "query",
            "request": {
                "op": "boundary",
                "action": "capture",
                "manifest": str(tmp_path / "m.json"),
                "case": _basic_spec(),
                "path": str(existing_file),
            },
        })

    # Over-budget capture is also rejected before job creation
    with pytest.raises(ValueError, match="512 MiB boundary series reserve"):
        preflight_job({
            "kind": "query",
            "request": {
                "op": "boundary",
                "action": "capture",
                "case": _neutral_external_spec(memory_limit_mb=256),
                "path": str(tmp_path / "new.npz"),
            },
        })


def test_flush_inlet_pressure_refusal_includes_actionable_t0_hint():
    from hawa.boundary_data import grid_key
    from hawa.boundary_series import active_faces, geometry_key, layout

    spec = _neutral_external_spec(shape=(6, 6, 6))
    faces = active_faces(spec)
    indices, _ = layout(spec, faces)
    m = len(indices)
    arrays = {
        "velocity": np.zeros((2, 3, m), dtype=np.float32),
        "initial_velocity": np.zeros((3, 6, 6, 6), dtype=np.float32),
        "pressure": np.full((2, m), 1e6, dtype=np.float32),
        "initial_pressure": np.zeros((6, 6, 6), dtype=np.float32),
    }
    meta = {
        "grid": grid_key(spec),
        "child_geometry_sha256": geometry_key(spec),
        "faces": faces,
    }
    with pytest.raises(ValueError) as exc:
        validate_attachment(spec, arrays, meta)
    msg = str(exc.value)
    assert "Imported pressure exceeds 2% density budget" in msg
    assert "Start time (T0)" in msg
    assert "startup transient" in msg


def test_capture_preflight_never_compiles_grid_links(tmp_path, monkeypatch):
    from hawa import neutral_external, boundaries, roughness, plugin
    def forbidden(*args, **kwargs):
        raise AssertionError('full-grid boundary compilation reached submit')
    monkeypatch.setattr(neutral_external, 'compile_links', forbidden)
    monkeypatch.setattr(boundaries, 'compile_plan', forbidden)
    monkeypatch.setattr(roughness, 'grid', forbidden)
    monkeypatch.setattr(plugin, 'case_key', forbidden)
    spec = _neutral_external_spec()
    preflight_job(dict(kind='query', request=dict(op='boundary', action='capture',
                  case=spec, path=str(tmp_path/'new.npz'))))
    report = check_capture_budget(spec, 512)
    assert 'boundary_plan' not in report
    assert report['estimated_boundary_preparation_mb'] > 0
    with pytest.raises(ValueError, match='512 MiB boundary series reserve'):
        check_capture_budget(_neutral_external_spec(memory_limit_mb=256), 512)
    # General NEE cases also skip compilation during admission.
    from test_general_boundaries import channel
    general = channel()
    assert 'boundary_plan' not in check_capture_budget(general, 64)
    # Full check remains the default outside capture admission.
    with pytest.raises(AssertionError, match='full-grid'):
        check_case(spec)


def test_dangling_output_link_is_refused_before_capture(tmp_path):
    target = tmp_path/'dangling.npz'
    target.symlink_to(tmp_path/'absent.npz')
    for capture, spec in ((capture_v1, _basic_spec()), (capture_v2, _neutral_external_spec())):
        with pytest.raises(ValueError, match='Output file already exists'):
            capture(tmp_path/'missing_manifest.json', spec, target)
    assert target.is_symlink() and not target.exists()


@pytest.mark.parametrize('version', [1, 2])
def test_capture_uses_expanded_home_path(tmp_path, monkeypatch, version):
    monkeypatch.setenv('HOME', str(tmp_path))
    if version == 1:
        from test_boundary_data import case
        from hawa.plugin import Session
        from hawa.recording import record
        spec = case()
        record(Session(spec, 'cpu'), 5, 5, str(tmp_path/'parent'), lambda n: None)
        manifest = tmp_path/'parent/manifest.json'
        capture = capture_v1
    else:
        from test_boundary_series import case, recording
        spec = case()
        manifest = recording(tmp_path/'parent', spec)
        capture = capture_v2
    result = capture(manifest, spec, '~/capture.npz')
    assert (tmp_path/'capture.npz').is_file()
    assert Path(result['case']['boundary_field']['path']) == tmp_path/'capture.npz'


@pytest.mark.parametrize('version', [1, 2])
def test_capture_full_validation_precedes_parent_reads(tmp_path, monkeypatch, version):
    from hawa import boundaries, neutral_external, recording
    from test_general_boundaries import channel
    capture, spec, module, compiler = ((capture_v1, channel(), boundaries, 'compile_plan')
        if version == 1 else (capture_v2, _neutral_external_spec(), neutral_external, 'compile_links'))
    calls = []
    def rejected(spec):
        calls.append('compile')
        raise ValueError('unsupported worker boundary configuration')
    def forbidden(*args):
        raise AssertionError('parent data read before full validation')
    monkeypatch.setattr(module, compiler, rejected)
    monkeypatch.setattr(recording, 'read_manifest', forbidden)
    with pytest.raises(ValueError, match='unsupported worker boundary configuration'):
        capture(tmp_path/'absent.json', spec, tmp_path/'new.npz')
    assert calls == ['compile'] and not (tmp_path/'new.npz').exists()


@pytest.mark.parametrize('shape', [[3, 4, 4], [4, 4], [4, 4, 4.0], [200, 200, 200]])
def test_capture_estimate_rejects_invalid_or_oversized_shape(shape):
    from hawa.admission import estimate_case_budget
    with pytest.raises(ValueError, match='resolutions|million cells'):
        estimate_case_budget(_basic_spec(shape=shape))


def test_capture_estimate_matches_full_case_without_geometry_materialization():
    from hawa.admission import estimate_case_budget
    from test_boundary_series import case
    for spec in (_basic_spec(), case()):
        estimate = estimate_case_budget(spec)
        complete = check_case(spec)
        for key in ('estimated_peak_mb', 'estimated_peak_with_series_mb',
                    'estimated_boundary_preparation_mb', 'memory_limit_mb'):
            assert estimate[key] == complete[key]
    attached = dict(_basic_spec(), boundary_field={'schema': 'hawa-boundary-series-1'})
    estimate = estimate_case_budget(attached)
    assert estimate['estimated_peak_with_series_mb'] == estimate['estimated_peak_mb']
    assert check_capture_budget(attached, 64)['estimated_peak_mb'] == estimate['estimated_peak_mb']


@pytest.mark.parametrize('extra, expected_bytes, reserve', [
    ({}, 218880, 64),
    ({'moving_bodies': [{'id': 'worker-validates-body'}]}, 525312, 64),
    ({'neutral_precursor': {'mode': 'precursor'}}, 525312, 64),
    ({'boundary_field': {'schema': 'hawa-boundary-series-1'}}, 67327744, 64),
    ({'boundary_field': {'schema': 'hawa-boundary-series-2'}}, 537089792, 64),
])
def test_estimator_uses_fixed_population_and_attachment_budgets(extra, expected_bytes, reserve):
    from hawa.admission import estimate_case_budget
    spec = dict(_basic_spec(), **extra)
    report = estimate_case_budget(spec)
    assert report['estimated_peak_mb'] == expected_bytes / 1024 ** 2
    assert report['series_reserve_mb'] == reserve
    assert report['estimated_boundary_preparation_mb'] == 0
    assert report['estimated_peak_with_series_mb'] == report['estimated_peak_mb'] + (0 if extra.get('boundary_field') else reserve)


def test_external_estimate_counts_exterior_union_and_accepts_exact_cell_cap():
    from hawa.admission import estimate_case_budget
    report = estimate_case_budget(_neutral_external_spec())
    # 528 distinct nodes lie on the four open/velocity faces; edges count once.
    assert report['estimated_boundary_preparation_mb'] == 16.5
    assert report['estimated_peak_mb'] == 20453376 / 1024 ** 2
    assert report['estimated_peak_with_series_mb'] == report['estimated_peak_mb'] + 512
    limit = estimate_case_budget(_basic_spec(shape=(100, 100, 200), memory_limit_mb=4096))
    assert limit['estimated_peak_mb'] == 1520000000 / 1024 ** 2


def test_exact_budget_limits_and_attached_capture_reserve():
    from hawa.admission import check_case_budget, check_example_budget, check_refinement_budget, estimate_case_budget
    assert check_example_budget(1024, {}) == 1024
    with pytest.raises(ValueError): check_example_budget(1024.01, {})
    assert check_case_budget(1024**3, {}, False)['memory_limit_mb'] == 1024
    with pytest.raises(ValueError): check_case_budget(1024**3 + 1, {}, False)
    check_refinement_budget(32, 64, 96)
    with pytest.raises(ValueError): check_refinement_budget(32, 64.01, 96)
    # This shape has exactly 95 MiB base storage; adding one capture costs 64 MiB.
    base = _basic_spec((64, 64, 32), memory_limit_mb=159)
    assert check_capture_budget(base, 64)['estimated_peak_mb'] == 95
    attached = dict(base, boundary_field={'schema': 'hawa-boundary-series-1'})
    assert check_capture_budget(attached, 64)['estimated_peak_mb'] == 159
    assert estimate_case_budget(_basic_spec((4, 4, 4)))['estimated_peak_mb'] == 48640 / 1024**2


def test_external_budget_counts_each_asymmetric_face_once():
    from hawa.admission import estimate_case_budget
    spec = _neutral_external_spec((12, 10, 8))
    spec['boundary_set']['patches'][1]['condition'] = {'type': 'wall', 'velocity': [0., 0., 0.]}
    spec['boundary_set']['patches'][3]['condition'] = {'type': 'slip'}
    # One x face and one y face, with their shared eight-node edge counted once.
    assert estimate_case_budget(spec)['estimated_boundary_preparation_mb'] == (80 + 96 - 8) / 32


def test_preflight_routes_only_boundary_capture_and_uses_default_reserve(tmp_path, monkeypatch):
    import hawa.admission as admission
    calls = []
    monkeypatch.setattr(admission, 'check_capture_budget', lambda spec, reserve: calls.append((spec, reserve)))
    preflight_job({'kind': 'query'})
    preflight_job({'kind': 'query', 'request': {'op': 'boundary', 'action': 'info'}})
    preflight_job({'kind': 'query', 'request': {'op': 'field', 'action': 'capture'}})
    spec = _basic_spec()
    preflight_job({'kind': 'query', 'request': {'op': 'boundary', 'action': 'capture',
                  'case': spec, 'path': str(tmp_path / 'new.npz')}})
    assert calls == [(spec, 64)]


def test_output_paths_validate_nested_ancestor_and_report_actual_path(tmp_path, monkeypatch):
    nested = tmp_path / 'new' / 'nested' / 'output'
    assert validate_new_output_dir(nested) == nested
    existing = tmp_path / 'exists'; existing.write_text('preserve')
    for validate in (validate_new_output_dir, validate_new_output_file):
        with pytest.raises(ValueError) as exc: validate(existing)
        assert str(existing) in str(exc.value)
    with pytest.raises(ValueError, match='Output folder does not exist') as exc:
        validate_new_output_file(existing / 'child.npz')
    assert str(existing) in str(exc.value)
    missing = tmp_path / 'absent' / 'child.npz'
    with pytest.raises(ValueError) as exc: validate_new_output_file(missing)
    assert str(missing.parent) in str(exc.value)
    monkeypatch.setattr(os, 'access', lambda *args: False)
    for validate in (validate_new_output_dir, validate_new_output_file):
        with pytest.raises(ValueError) as exc: validate(tmp_path / 'new-output')
        assert str(tmp_path) in str(exc.value)


def test_example_admission_report_preserves_public_fields():
    from hawa.plugin import case_key
    spec = {'example': 'tgv3d-bgk', 'size': 8}
    report = check_case(spec)
    assert report['valid'] is True
    assert report['case_hash'] == case_key(spec)
    assert report['example'] == 'tgv3d-bgk'
    assert report['estimated_peak_mb'] > 0
    assert report['memory_limit_mb'] == 1024


def test_check_refinement_omitted_memory_limit_enforces_1024_mib_default(monkeypatch):
    import hawa.plugin as plugin

    coarse = _basic_spec(shape=(20, 20, 20))
    fine = _basic_spec(shape=(19, 19, 19))
    coarse.pop("memory_limit_mb")
    fine.pop("memory_limit_mb")
    fine["dx"] = 0.05
    fine["refinement_lower"] = [4, 4, 4]
    fine["refinement_upper"] = [13, 13, 13]
    fine["origin"] = [0.4, 0.4, 0.4]

    estimates = {"coarse": 512.0, "fine": 512.0}
    monkeypatch.setattr(
        plugin,
        "check_case",
        lambda spec: {"estimated_peak_mb": estimates["fine"] if "refinement_lower" in spec else estimates["coarse"]},
    )
    check_refinement({"case": coarse, "fine_case": fine, "steps": 10})

    estimates["fine"] = 512.5
    with pytest.raises(ValueError, match="1024 MiB budget"):
        check_refinement({"case": coarse, "fine_case": fine, "steps": 10})

