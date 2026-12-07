<div align="center">

# MoVi Toolbox

**Tools and tutorials for MoVi, a large multi-purpose dataset of human motion and video**

[![Paper](https://img.shields.io/badge/Paper-PLOS%20ONE%202021-0b7285)](https://doi.org/10.1371/journal.pone.0253157)
[![Data](https://img.shields.io/badge/Data-Scholars%20Portal%20Dataverse-1971c2)](https://dataverse.scholarsportal.info/dataset.xhtml?persistentId=doi:10.5683/SP2/JRHDRN)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776ab)](requirements.txt)
[![MATLAB](https://img.shields.io/badge/MATLAB-R2017%2B-e8590c)](MoCap/tutorial_MATLAB.m)
[![License](https://img.shields.io/badge/License-non--commercial%20research-868e96)](LICENSE)

[Project page](https://www.biomotionlab.ca/movi/) ·
[Paper](https://doi.org/10.1371/journal.pone.0253157) ·
[Data](https://dataverse.scholarsportal.info/dataset.xhtml?persistentId=doi:10.5683/SP2/JRHDRN) ·
[Video presentation](https://www.youtube.com/watch?v=rXYV6xvd0j0&t=1s)

![MoVi demo: skeleton and body mesh overlaid on video](demo.gif)

</div>

## Contents

- [About MoVi](#about-movi)
- [Getting the data](#getting-the-data)
- [Installation](#installation)
- [Quick start (Python)](#quick-start-python)
- [Quick start (MATLAB)](#quick-start-matlab)
- [What's in this repository](#whats-in-this-repository)
- [Things to know about the data](#things-to-know-about-the-data)
- [Citation](#citation)
- [License](#license)
- [Contact](#contact)

## About MoVi

MoVi is the first human motion dataset with synchronized pose, body meshes and video. The same 90 actors performed the same movements in five capture rounds, each recorded with a different mix of optical motion capture, video and inertial sensors (IMUs). That overlap makes it useful for pose estimation and tracking, motion prediction and synthesis, action recognition, gait analysis and body shape reconstruction.

| | |
|---|---|
| Actors | 90 (60 female, 30 male) |
| Movements | 20 everyday actions and sports movements, plus one self-chosen movement |
| Motion capture | 9 hours, 120 fps; also available as SMPL-H body meshes through [AMASS](https://amass.is.tue.mpg.de/) |
| Video | 17 hours, 30 fps, from 4 viewpoints (2 stationary cameras, 2 hand-held phones) |
| IMU | 6.6 hours |

<details>
<summary><b>The 21 movements</b></summary>

walking, jogging, running in place, side gallop, crawling, vertical jumping, jumping jacks, kicking, stretching, crossing arms, sitting down on a chair, crossing legs while sitting, pointing, clapping hands, scratching one's head, throwing and catching, waving, taking a picture, talking on the phone, checking one's watch, and one self-chosen movement.

</details>

### Capture rounds

| Round | MoCap markers | Video | IMU | Rest A-pose between motions | Clothing | Length per actor |
|---|---|:---:|:---:|:---:|---|---|
| **F** | 67 (full MoSh layout) | ✓ | | ✓ | minimal | ~2.7 min |
| **S1** | 12 (head, wrists, ankles) | ✓ | ✓ | ✓ | normal | ~2.7 min |
| **S2** | 12 (head, wrists, ankles) | ✓ | ✓ | | normal | ~1.7 min |
| **I1** | | ✓ | ✓ | ✓ | normal | ~2.7 min |
| **I2** | | ✓ | ✓ | | normal | ~1.7 min |

**F** gives accurate full-body pose and shape with no clothing artefacts. **S** adds IMUs and natural clothing while keeping accurate end-effector positions. **I** is IMU and video only.

Cameras are named **PG1** and **PG2** (stationary Point Grey cameras, synchronized with motion capture) and **CP1** and **CP2** (hand-held iPhone 7s). Calibration for PG1 and PG2 is in [`Camera_parameters`](Camera_parameters).

## Getting the data

The data is hosted on [Scholars Portal Dataverse](https://dataverse.scholarsportal.info/dataset.xhtml?persistentId=doi:10.5683/SP2/JRHDRN) and is available for non-commercial research.

1. Create a Dataverse account with your institutional email address.
2. Request access to at least one file and accept the [license](https://www.biomotionlab.ca/Data/Licenses/licenseBMLmovi.pdf). Once access is granted, you can download the whole dataset.
3. Download what you need. Bundled downloads are capped at 5 GB, so take videos about 10 at a time.

Files are named `<Round>_<DataType>_<Subjects>` for archives (`AMASS`, `V3D`, `IMUmatlab`, `IMUbvh`) and `<Round>_<Camera>_<Subject>` for videos, so searching `F_AMASS` or `S2_PG2` finds them quickly. The [data access guide (PDF)](https://www.biomotionlab.ca/Data/Tutorials/DataverseTutorialBMLmoviV2.pdf) walks through it with screenshots.

The original MoSh'ed `.npz` files are on the [AMASS website](https://amass.is.tue.mpg.de/) under BMLmovi, and you need the SMPL-H body model from there to compute body meshes.

## Installation

```bash
git clone https://github.com/saeed1262/MoVi-Toolbox.git
cd MoVi-Toolbox
pip install -r requirements.txt
```

This needs Python 3.11 or 3.12, because `human_body_prior` only supports those versions. `torch` and `human_body_prior` are only needed for computing body meshes (`amass_fk`, `npz2movi`). Reading `.mat` files, projecting into video and splitting videos only need numpy, scipy and OpenCV.

For MATLAB, add `MoCap` and `IMU` to your path. Some MATLAB functions need the Computer Vision Toolbox (`worldToImage`).

To check that everything works: `pip install pytest && pytest tests`.

## Quick start (Python)

Run these from the `MoCap` folder (or add it to `sys.path`). The full walkthrough is in [`tutorial_python.ipynb`](MoCap/tutorial_python.ipynb).

**Read a MoVi `.mat` file as a nested dictionary**

```python
from utils import mat2dict, pretty_dict

subject = mat2dict("F_amass_Subject_1.mat")
pretty_dict(subject)                              # print the structure
joints = subject["move_0"]["jointsLocation_amass"]  # (frames, 52, 3), mm
```

**Project joints into the video.** This runs as-is on the sample file in `MoCap`:

```python
import scipy.io as sio
from video import load_camera, world_to_video

sample = sio.loadmat("Subject_1_F_1_amass.mat")
pixels = world_to_video(sample["jointsLocation"], **load_camera("../Camera_parameters", "PG1"))
# (video frames, 52, 2): MoCap is 120 fps and video is 30 fps, so every 4th frame is kept
```

**Split a full-round video into one file per motion**

```python
from video import single_videos

v3d = mat2dict("F_v3d_Subject_1.mat")
single_videos("F_PG1_Subject_1_L.avi", v3d["move_0"]["flags30"])
# writes F_PG1_Subject_1_L1.avi, F_PG1_Subject_1_L2.avi, ... (lossless FFV1)
```

**Train on motions with PyTorch**

```python
from torch.utils.data import DataLoader
from dataset import MoViAMASS

ds = MoViAMASS(["F_amass_Subject_1.mat", "F_amass_Subject_2.mat"])
loader = DataLoader(ds, batch_size=1, shuffle=True)  # motions differ in length
```

**Compute joints and body mesh from AMASS `.npz` files**

```python
from utils import amass_fk, npz2movi

joints, verts = amass_fk("Subject_1_F_1_poses.npz", "body_models/smplh/male/model.npz")  # meters
movi = npz2movi("Subject_1_F_1_poses.npz", "body_models/smplh/male/model.npz", savefile=True)
# MoVi-style dict (mm, MoVi axes), also saved as Subject_1_F_1_amass.mat
```

**Play a skeleton in a notebook**

```python
from IPython.display import HTML
from player import play_motion

HTML(play_motion(movi["jointsLocation"]))
```

## Quick start (MATLAB)

The full walkthrough is in [`tutorial_MATLAB.m`](MoCap/tutorial_MATLAB.m) (also as a live script, [`tutorial_MATLAB.mlx`](MoCap/tutorial_MATLAB.mlx)).

```matlab
v3d = load('F_v3d_Subject_1.mat');  v3d = v3d.Subject_1_F;
v3d = single_motions(v3d);                       % split the round into single motions
single_videos("F_PG1_Subject_1_L.avi", v3d)      % same for the video

load('connections.mat')
play3DMotion(v3d.move{2, 1}.virtualMarkerLocation, connections)

load('cameraParams_PG1.mat');  load('Extrinsics_PG1.mat')
display_overlay(v3d.move{2, 1}.virtualMarkerLocation, "F_PG1_Subject_1_L1.avi", ...
                cameraParams, rotationMatrix, translationVector)
```

## What's in this repository

| Path | Language | What it does |
|---|---|---|
| [`MoCap/utils.py`](MoCap/utils.py) | Python | Read MoVi `.mat` files (`mat2dict`, `dict2ntuple`, `pretty_dict`); compute joints and meshes from AMASS (`amass_fk`, `npz2movi`) |
| [`MoCap/video.py`](MoCap/video.py) | Python | Project 3D points into video (`world_to_video`, `load_camera`); split videos into motions (`single_videos`) |
| [`MoCap/dataset.py`](MoCap/dataset.py) | Python | PyTorch `Dataset` with one item per motion |
| [`MoCap/player.py`](MoCap/player.py) | Python | 3D skeleton animation (`play_motion`) |
| [`MoCap/single_motions.m`](MoCap/single_motions.m) | MATLAB | Split a V3D round into single motions |
| [`MoCap/single_videos.m`](MoCap/single_videos.m) | MATLAB | Split a round video into single motions |
| [`MoCap/worldToVideo.m`](MoCap/worldToVideo.m) | MATLAB | Project 3D points into video |
| [`MoCap/display_overlay.m`](MoCap/display_overlay.m) | MATLAB | Play video with joints (and mesh) overlaid |
| [`MoCap/play3DMotion.m`](MoCap/play3DMotion.m) | MATLAB | 3D skeleton animation |
| [`IMU/imu_filter.m`](IMU/imu_filter.m) | MATLAB | Select IMU channels by data type and joint name |
| [`Camera_parameters/`](Camera_parameters) | data | PG1 and PG2 intrinsics and extrinsics (`.mat`, `.npz`, `.pkl`) |
| [`MoCap/Subject_1_F_1_amass.mat`](MoCap/Subject_1_F_1_amass.mat) | data | One sample motion with joints and mesh, for trying the tools |
| [`tests/`](tests) | Python | Tests for the Python tools (`pytest tests`) |

## Things to know about the data

- **Videos are not split into motions.** Each round's video is one long file. Use `single_videos` (Python or MATLAB) to get one video per motion that lines up with the AMASS data.
- **Motion boundaries are in the V3D files** as `flags30` (video frames, 30 fps) and `flags120` (MoCap frames, 120 fps), for the F and S rounds. Flags are 1-based and inclusive.
- **Units.** Joint locations in MoVi `.mat` files are in millimetres. AMASS `.npz` files and `amass_fk` output are in metres; `npz2movi` converts to millimetres and MoVi axes.
- **Camera conventions.** Camera parameters are stored in MATLAB's convention (intrinsic matrix and rotation transposed relative to OpenCV). `world_to_video` converts them for you.
- **Body meshes are not in the AMASS `.mat` files.** Compute them with `amass_fk` or `npz2movi` from the AMASS `.npz` files.
- **The sample file has an empty last frame.** [`Subject_1_F_1_amass.mat`](MoCap/Subject_1_F_1_amass.mat) was made with an earlier `amass_fk` that skipped the first frame, so its last frame is all zeros and each frame lags the root translation by one frame. Files you regenerate with the current `npz2movi` do not have this problem.

## Citation

If you use MoVi or this code, please cite:

```bibtex
@article{ghorbani2021movi,
  title={MoVi: A large multi-purpose human motion and video dataset},
  author={Ghorbani, Saeed and Mahdaviani, Kimia and Thaler, Anne and Kording, Konrad and Cook, Douglas James and Blohm, Gunnar and Troje, Nikolaus F},
  journal={Plos one},
  volume={16},
  number={6},
  pages={e0253157},
  year={2021},
  publisher={Public Library of Science San Francisco, CA USA}
}
```

GitHub's "Cite this repository" button gives the same reference from [`CITATION.cff`](CITATION.cff). If you use the MoVi data processed in AMASS, please cite [AMASS](https://amass.is.tue.mpg.de/) as well.

## License

Software Copyright License for non-commercial scientific research purposes. Before you download and/or use the Motion and Video (MoVi) dataset, please carefully read the terms and conditions stated on our [website](https://www.biomotionlab.ca/movi/) and in any accompanying documentation. If you are using the part of the dataset that was post-processed as part of [AMASS](https://amass.is.tue.mpg.de/), you must follow all their [terms and conditions](https://amass.is.tue.mpg.de/license.html) as well. By downloading and/or using the data or the code (including downloading, cloning, installing, and any other use of this GitHub repository), you acknowledge that you have read these terms and conditions, understand them, and agree to be bound by them. If you do not agree with these terms and conditions, you must not download and/or use the MoVi dataset and any associated code and software. Any infringement of the terms of this agreement will automatically terminate your rights under this License.

See [LICENSE](LICENSE) and the full [data license (PDF)](https://www.biomotionlab.ca/Data/Licenses/licenseBMLmovi.pdf).

## Contact

The code in this repository is developed by [Saeed Ghorbani](https://saeed1262.github.io/). For questions about the code, contact [Saeed Ghorbani](mailto:saeed.ghorbani1262@gmail.com). For help accessing the data, email [movi@yorku.ca](mailto:movi@yorku.ca).
