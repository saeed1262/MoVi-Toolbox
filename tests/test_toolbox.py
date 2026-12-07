import os
import sys

import cv2
import matplotlib
import numpy as np
import pytest
import scipy.io as sio

matplotlib.use("Agg")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "MoCap"))

from utils import mat2dict, dict2ntuple, amass_fk, npz2movi  # noqa: E402
from video import load_camera, world_to_video, single_videos  # noqa: E402
from player import play_motion  # noqa: E402

# SMPL-H kinematic tree (same as player.py's bone start points)
SMPLH_PARENTS = [-1, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 12, 13, 14, 16, 17, 18, 19, 20, 22, 23, 20,
                 25, 26, 20, 28, 29, 20, 31, 32, 20, 34, 35, 21, 37, 38, 21, 40, 41, 21, 43, 44, 21, 46, 47, 21, 49, 50]


def write_movi_amass_mat(path, n_moves=2, frames=7):
    moves = np.empty((1, n_moves), dtype=object)
    for k in range(n_moves):
        moves[0, k] = {
            "jointsLocation_amass": np.random.rand(frames + k, 52, 3),
            "jointsExpMaps_amass": np.random.rand(frames + k, 156),
            "RootTranslation_amass": np.random.rand(frames + k, 3),
            "jointsBetas_amass": np.random.rand(1, 16),
            "jointsParent": np.arange(52),
            "description": f"motion {k}",
        }
    subject = {"id": "Subject_1", "subject": {"id": "Subject_1", "sex": "female"}, "move": moves}
    sio.savemat(path, {"Subject_1_F_amass": subject})


def test_mat2dict_and_ntuple(tmp_path):
    f = str(tmp_path / "s.mat")
    write_movi_amass_mat(f)
    d = mat2dict(f)
    assert {"id", "subject", "move_0", "move_1"} <= set(d)
    assert d["move_1"]["jointsLocation_amass"].shape == (8, 52, 3)
    assert dict2ntuple(d["move_0"]).description == "motion 0"


def test_mat2dict_single_move_is_move_0(tmp_path):
    f = str(tmp_path / "v3d.mat")
    moves = np.empty((1, 1), dtype=object)
    moves[0, 0] = {"flags30": np.array([[3, 6], [10, 12]]), "motions_list": np.array(["walking", "jogging"], dtype=object)}
    sio.savemat(f, {"Subject_1_F": {"id": "Subject_1", "move": moves}})
    d = mat2dict(f)
    assert "move" not in d
    np.testing.assert_array_equal(d["move_0"]["flags30"], [[3, 6], [10, 12]])


def test_mat2dict_without_struct_raises(tmp_path):
    f = str(tmp_path / "plain.mat")
    sio.savemat(f, {"x": np.ones(3)})
    with pytest.raises(ValueError):
        mat2dict(f)


def test_dataset(tmp_path):
    from dataset import MoViAMASS

    f = str(tmp_path / "s.mat")
    write_movi_amass_mat(f, n_moves=3)
    ds = MoViAMASS([f])
    assert len(ds) == 3
    assert ds[2]["jointsLocation"].shape == (9, 52, 3)
    assert ds[2]["description"] == "motion 2" and ds[0]["subject"] == "Subject_1"


@pytest.fixture(scope="module")
def fake_smplh(tmp_path_factory):
    """Random SMPL-H-shaped body model: real topology sizes, meaningless values."""
    rng = np.random.default_rng(0)
    d = tmp_path_factory.mktemp("bm")
    weights = rng.random((6890, 52))
    J_regressor = rng.random((52, 6890))
    model = dict(
        v_template=rng.normal(size=(6890, 3)),
        f=rng.integers(0, 6890, size=(13776, 3)),
        shapedirs=rng.normal(scale=0.01, size=(6890, 3, 16)),
        posedirs=np.zeros((6890, 3, 459), dtype=np.float32),
        J_regressor=J_regressor / J_regressor.sum(1, keepdims=True),
        weights=weights / weights.sum(1, keepdims=True),
        kintree_table=np.array([[2**32 - 1] + SMPLH_PARENTS[1:], list(range(52))], dtype=np.int64),
    )
    bm_path = str(d / "model.npz")
    np.savez(bm_path, **model)
    frames = 9
    data_path = str(d / "Subject_1_F_1_poses.npz")
    np.savez(
        data_path,
        poses=rng.normal(scale=0.3, size=(frames, 156)),
        trans=rng.normal(size=(frames, 3)),
        betas=rng.normal(size=16),
    )
    return bm_path, data_path


def test_amass_fk_every_frame_matches_single_frame_model(fake_smplh):
    import torch
    from human_body_prior.body_model.body_model import BodyModel

    bm_path, data_path = fake_smplh
    joints, verts = amass_fk(data_path, bm_path, batch_size=4)  # 9 frames -> uneven last batch
    bdata = np.load(data_path)
    assert joints.shape == (9, 52, 3) and verts.shape == (9, 6890, 3)

    bm = BodyModel(bm_fname=bm_path, num_betas=10)
    t = lambda a: torch.tensor(np.atleast_2d(a), dtype=torch.float32)  # noqa: E731
    for i in range(9):
        p = bdata["poses"][i]
        ref = bm(root_orient=t(p[:3]), pose_body=t(p[3:66]), pose_hand=t(p[66:]),
                 betas=t(bdata["betas"][:10]), trans=t(bdata["trans"][i]))
        np.testing.assert_allclose(joints[i], ref.Jtr[0].numpy(), atol=1e-4)
        np.testing.assert_allclose(verts[i], ref.v[0].numpy(), atol=1e-4)


def test_npz2movi_saves_mat(fake_smplh):
    bm_path, data_path = fake_smplh
    out = npz2movi(data_path, bm_path, savefile=True)
    joints, _ = amass_fk(data_path, bm_path)
    np.testing.assert_allclose(out["jointsLocation"][..., 1], 1000 * joints[..., 0], rtol=1e-6)
    np.testing.assert_allclose(out["jointsLocation"][..., 0], -1000 * joints[..., 1], rtol=1e-6)
    saved = sio.loadmat(data_path.replace("poses.npz", "amass.mat"))
    assert saved["jointsLocation"].shape == (9, 52, 3) and np.abs(saved["jointsLocation"][-1]).max() > 0


def matlab_world_to_image(X, K_m, R_m, t, k):
    """MATLAB worldToImage formula, written straight from its row-vector convention."""
    cam = X @ R_m + t.reshape(1, 3)
    x, y = cam[:, 0] / cam[:, 2], cam[:, 1] / cam[:, 2]
    r2 = x**2 + y**2
    s = 1 + k[0] * r2 + k[1] * r2**2
    pts = np.stack([x * s, y * s, np.ones_like(x)], 1) @ K_m
    return pts[:, :2]


@pytest.mark.parametrize("camera", ["PG1", "PG2"])
def test_world_to_video_matches_matlab_formula(camera):
    cam = load_camera(os.path.join(ROOT, "Camera_parameters"), camera)
    X = np.random.default_rng(1).uniform(-1000, 1000, size=(8, 5, 3))
    px = world_to_video(X, **cam)
    assert px.shape == (2, 5, 2)  # every 4th of 8 frames
    ref = matlab_world_to_image(X[::4].reshape(-1, 3), cam["IntrinsicMatrix"], cam["rotationMatrix"],
                                cam["translationVector"], cam["RadialDistortion"])
    np.testing.assert_allclose(px.reshape(-1, 2), ref, atol=1e-6)


def test_world_to_video_on_shipped_sample_lands_in_frame():
    sample = sio.loadmat(os.path.join(ROOT, "MoCap", "Subject_1_F_1_amass.mat"))
    joints = sample["jointsLocation"]
    joints = joints[np.abs(joints).reshape(len(joints), -1).max(1) > 0]  # the sample's last frame is empty
    px = world_to_video(joints, **load_camera(os.path.join(ROOT, "Camera_parameters"), "PG1"))
    inside = (px[..., 0] >= 0) & (px[..., 0] < 800) & (px[..., 1] >= 0) & (px[..., 1] < 600)
    assert inside.mean() > 0.99


def frame_for(i):
    return np.random.default_rng(i).integers(0, 255, size=(24, 32, 3), dtype=np.uint8)


def test_single_videos_splits_on_flags(tmp_path):
    main = str(tmp_path / "F_PG1_Subject_1_L.avi")
    w = cv2.VideoWriter(main, cv2.VideoWriter_fourcc(*"FFV1"), 30, (32, 24))
    assert w.isOpened()
    for i in range(20):
        w.write(frame_for(i))
    w.release()

    outs = single_videos(main, np.array([[3, 6], [10, 12]]))  # 1-based inclusive, like flags30
    assert [os.path.basename(o) for o in outs] == ["F_PG1_Subject_1_L1.avi", "F_PG1_Subject_1_L2.avi"]
    for path, expected in zip(outs, [range(2, 6), range(9, 12)]):
        cap, values = cv2.VideoCapture(path), []
        ok, frame = cap.read()
        while ok:
            values.append(frame)
            ok, frame = cap.read()
        assert len(values) == len(expected)
        assert all((v == frame_for(i)).all() for v, i in zip(values, expected))


def test_play_motion_html():
    joints = np.random.default_rng(2).normal(size=(3, 52, 3))
    html = play_motion(joints, output="HTML")
    assert "<script" in html
