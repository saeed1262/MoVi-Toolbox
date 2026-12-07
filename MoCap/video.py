"""Python versions of worldToVideo.m and single_videos.m."""
import os

import cv2
import numpy as np


def load_camera(camera_dir, camera="PG1"):
    """Loads MoVi intrinsics and extrinsics from the Camera_parameters npz files.

    Returns:
        dict -- IntrinsicMatrix, RadialDistortion, rotationMatrix, translationVector
        (MATLAB conventions, as stored in the dataset)
    """
    params = {}
    for name in (f"cameraParams_{camera}.npz", f"Extrinsics_{camera}.npz"):
        with np.load(os.path.join(camera_dir, name), allow_pickle=False) as d:
            params.update({k: d[k] for k in d.files})
    return params


def world_to_video(points, IntrinsicMatrix, RadialDistortion, rotationMatrix, translationVector):
    """Projects 3D MoCap points (mm) into video pixels, like worldToVideo.m.

    MoCap is recorded at 120 fps and video at 30 fps, so every 4th frame is kept.

    Arguments:
        points {np.ndarray} -- (frames, points, 3) world coordinates in mm
        The camera arguments are the dataset's MATLAB-convention values
        (see load_camera), passed as keyword arguments or **load_camera(...).

    Returns:
        np.ndarray -- (ceil(frames / 4), points, 2) pixel coordinates
    """
    markers = np.asarray(points, dtype=np.float64)[::4]
    # MATLAB uses row vectors (x = X*R + t, K stored transposed); OpenCV uses column vectors.
    rvec, _ = cv2.Rodrigues(np.asarray(rotationMatrix, dtype=np.float64).T)
    tvec = np.asarray(translationVector, dtype=np.float64).reshape(3)
    K = np.asarray(IntrinsicMatrix, dtype=np.float64).T
    k = np.ravel(RadialDistortion)
    dist = np.array([k[0], k[1], 0, 0, k[2] if k.size > 2 else 0])
    flat, _ = cv2.projectPoints(markers.reshape(-1, 3), rvec, tvec, K, dist)
    return flat.reshape(markers.shape[0], markers.shape[1], 2)


def single_videos(main_video, flags30):
    """Splits a full-round MoVi video into one lossless (FFV1) AVI per motion, like single_videos.m.

    Arguments:
        main_video {str} -- e.g. F_PG1_Subject_1_L.avi
        flags30 {np.ndarray} -- (motions, 2) 1-based inclusive [start, end] frames,
        e.g. mat2dict(v3d_file)["move_0"]["flags30"]

    Returns:
        list -- paths of the written files, <name><k>.avi next to the main video
    """
    flags30 = np.atleast_2d(np.asarray(flags30, dtype=int))
    root, _ = os.path.splitext(main_video)
    reader = cv2.VideoCapture(main_video)
    if not reader.isOpened():
        raise IOError(f"Cannot open {main_video}")

    outputs, writer, motion, frame_no = [], None, 0, 0
    try:
        while motion < len(flags30):
            ok, frame = reader.read()
            if not ok:
                break
            frame_no += 1
            start, end = flags30[motion]
            if frame_no == start:
                path = f"{root}{motion + 1}.avi"
                h, w = frame.shape[:2]
                # FFV1 is lossless and is the codec OpenCV's FFmpeg backend writes reliably to AVI.
                writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"FFV1"), 30, (w, h))
                if not writer.isOpened():
                    raise IOError(f"Cannot write {path}")
                outputs.append(path)
            if writer is not None:
                writer.write(frame)
            if frame_no == end:
                writer.release()
                writer = None
                motion += 1
    finally:
        reader.release()
        if writer is not None:
            writer.release()
    return outputs
