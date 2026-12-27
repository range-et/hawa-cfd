import numpy as np
import pytest


def test_cavity2d_wall_rows_are_masked_and_invalid_while_lid_remains_fluid():
    from hawa.fields import display_solid, validity_mask
    from hawa.plugin import Session, sample_arrays

    session = Session({"example": "cavity2d-bgk", "size": 16}, "cpu")
    session.advance(20)
    fields = session.fields()
    nodes = fields["boundary_nodes"]
    assert nodes[0, :].all() and nodes[-1, :].all() and nodes[:, 0].all()
    assert not nodes[1:-1, -1].any() and not nodes[1:-1, 1:-1].any()
    assert int(nodes.sum()) == 46
    solid_mask = display_solid(fields)
    assert solid_mask[0, :].all() and solid_mask[-1, :].all() and solid_mask[:, 0].all()
    assert not solid_mask[1:-1, -1].any()
    assert not validity_mask(fields, "speed")[1:-1, 1:-1].any()
    rows = sample_arrays(fields, [[0.4, 8.0], [0.6, 8.0], [15.6, 8.0], [8.0, 0.4], [8.0, 14.8]])
    assert [r is not None for r in rows] == [False, True, False, False, True]


def test_poiseuille2d_wall_rows_are_masked_and_invalid_while_channel_remains_fluid():
    from hawa.fields import display_solid
    from hawa.plugin import Session, sample_arrays

    session = Session({"example": "poiseuille2d-guo", "size": 16}, "cpu")
    session.advance(20)
    fields = session.fields()
    nodes = fields["boundary_nodes"]
    assert nodes[:, 0].all() and nodes[:, -1].all()
    assert not nodes[:, 1:-1].any()
    solid_mask = display_solid(fields)
    assert solid_mask[:, 0].all() and solid_mask[:, -1].all() and not solid_mask[:, 1:-1].any()
    rows = sample_arrays(fields, [[8.0, 0.4], [8.0, 0.6], [8.0, 8.0], [8.0, 14.6]])
    assert [r is not None for r in rows] == [False, True, True, False]


def test_native_block_300_steps_boundary_set_and_moving_body_boundary_nodes():
    from hawa.fields import display_solid
    from hawa.plugin import Session, sample_arrays

    # 300-step native block case: z=0 wall and z=-1 slip face nodes remain masked and invalid.
    block_solid = [(6 * 13 + 6) * 9 + 4]
    native = Session({"shape": [17, 13, 9], "dx": 0.5, "speed": 1.0, "viscosity": 0.01, "solid": block_solid}, "cpu")
    native.advance(300)
    nf = native.fields()
    bn = nf["boundary_nodes"]
    assert bn[:, :, 0].all() and bn[:, :, -1].all() and not bn[:, :, 1:-1].any()
    assert not display_solid(nf)[:, :, 1].any() and display_solid(nf)[:, :, [0, -1]].all()
    rows = sample_arrays(nf, [[8.0, 6.0, 0.0], [8.0, 6.0, 0.4], [8.0, 6.0, 0.6], [8.0, 6.0, 1.0], [8.0, 6.0, 7.6], [8.0, 6.0, 7.4], [8.0, 6.0, 7.0]])
    assert rows[0] is None and rows[1] is None and rows[4] is None
    assert rows[2]["velocity"] == pytest.approx(rows[3]["velocity"])
    assert rows[5]["velocity"] == pytest.approx(rows[6]["velocity"])

    # boundary_set with wet-node NEE (hawa-nee-v1) holds macroscopic conditions directly without bounce-back masking.
    nee_spec = {
        "shape": [8, 8, 8],
        "dx": 0.5,
        "speed": 1.0,
        "viscosity": 0.05,
        "density": 1.2,
        "boundary_method": "hawa-nee-v1",
        "boundary_set": {
            "schema": 1,
            "patches": [
                {"id": "x-", "face": "x-", "condition": {"type": "velocity", "velocity": [1.0, 0.0, 0.0], "profile": "parabolic", "profile_axis": 2}},
                {"id": "x+", "face": "x+", "condition": {"type": "open"}},
                {"id": "y-", "face": "y-", "condition": {"type": "slip"}},
                {"id": "y+", "face": "y+", "condition": {"type": "slip"}},
                {"id": "z-", "face": "z-", "condition": {"type": "wall"}},
                {"id": "z+", "face": "z+", "condition": {"type": "wall"}},
            ],
        },
    }
    nee = Session(nee_spec, "cpu")
    nee.advance(10)
    nee_fields = nee.fields()
    assert nee_fields.get("boundary_nodes") is None
    assert float(np.abs(nee_fields["velocity"][:, 1:-1, 1:-1, 0]).max()) < 1e-4

    # Moving-body WindFlow path preserves domain wall and slip boundary_nodes masking.
    mov_spec = {
        "shape": [12, 10, 10],
        "dx": 0.5,
        "speed": 1.0,
        "viscosity": 0.05,
        "density": 1.2,
        "boundaries": ["inlet", "outlet", "slip", "slip", "wall", "slip"],
        "moving_bodies": [{
            "id": "b1",
            "geometry": {"type": "sphere", "center": [3.0, 2.5, 2.5], "radius": 0.8},
            "pivot": [3.0, 2.5, 2.5],
            "motion": {"type": "oscillation", "mode": "translation", "amplitude": 0.2, "frequency": 1.0, "axis": [0.0, 0.0, 1.0]},
        }],
    }
    mov = Session(mov_spec, "cpu")
    mov.advance(5)
    mov_bn = mov.fields()["boundary_nodes"]
    assert mov_bn[:, :, 0].all() and mov_bn[:, :, -1].all() and mov_bn[:, 0, :].all() and mov_bn[:, -1, :].all()
    assert not mov_bn[1:-1, 1:-1, 1:-1].any()
