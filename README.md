# MoVi: A large multi-purpose human motion and video dataset

<div align="center"> 

![demo](demo.gif)

</div>

[MoVi](https://www.biomotionlab.ca/movi/) is a large multipurpose dataset of human motion and video.

Here we provide tools and tutorials to use MoVi in your research projects. More specifically:

## Table of Contents
  * [Short Presentation](#short-presentation)
  * [Installation](#installation)
  * [Tutorials](#tutorials)
  * [Important Notes](#important-notes)
  * [Citation](#citation)
  * [License](#license)
  * [Contact](#contact)

## Short Presentation

<div align="center">  

[![IMAGE ALT TEXT](https://img.youtube.com/vi/rXYV6xvd0j0/0.jpg)](https://www.youtube.com/watch?v=rXYV6xvd0j0&t=1s "Click to watch the video demo")

[Click](https://www.youtube.com/watch?v=rXYV6xvd0j0&t=1s) to watch the short presentation

</div>

## Installation
**Requirements**
- Python 3.8+ (`pip install -r requirements.txt`)
- MATLAB v>2017 (for the `.m` tools)

To check the Python tools: `pip install pytest && pytest tests`.

In case you are interested in using body shape data (or also AMASS/MoVi original data) follow the instructions on [AMASS Github page](https://github.com/nghorbani/amass).

## Tutorials
- We have provided very brief tutorials on how to use the dataset in [MoCap](/MoCap). Some of the functions are only provided in **MATLAB** or **Python** so please take a look at both tutorial files [`tutorial_MATLAB.m`](MoCap/tutorial_MATLAB.m) and [`tutorial_python.ipynb`](MoCap/tutorial_python.ipynb).

- Python versions of `worldToVideo.m` and `single_videos.m` are in [`video.py`](MoCap/video.py) (`world_to_video`, `single_videos`, `load_camera`), and a PyTorch `Dataset` over the AMASS `.mat` files is in [`dataset.py`](MoCap/dataset.py).

- Camera intrinsics and extrinsics for both cameras (PG1, PG2) are in [`Camera_parameters`](Camera_parameters) as `.mat`, `.npz` and `.pkl`. They follow MATLAB conventions (intrinsic matrix and rotation stored transposed relative to OpenCV); `world_to_video` handles the conversion.

- The tutorial on how to have access to the dataset is given [here](https://www.biomotionlab.ca/Data/Tutorials/DataverseTutorialBMLmovi.pdf).

## Important Notes
- The video data for each round are provided as a single sequence (and not individual motions). In case you are interested in having synchronized video and AMASS (joint and body) data, you should trim F_PGx_Subject_x_L.avi files into single motion video files using [`single_videos.m`](MoCap/single_videos.m) function.
- The timestamps (which separate motions) are provided by the name of “flags” in V3D files (only for f and s rounds). Please notice that “flags30” can be used for video data and “flags120” can be used for mocap data. The reason for having two types of flags is that video data were recorded in 30 fps and mocap data were recorded in 120 fps.
- The body mesh is not provided in AMASS files by default. Please use [`amass_fk`](/MoCap/utils.py) function to augment AMASS data with the corresponding body mesh (vertices). (the details are explained in the [`tutorial_python.ipynb`](MoCap/tutorial_python.ipynb))
- The sample file [`Subject_1_F_1_amass.mat`](MoCap/Subject_1_F_1_amass.mat) was made with an earlier `amass_fk` that skipped the first frame, so its last frame is all zeros and each frame lags the root translation by one frame. Files you regenerate with the current `npz2movi` do not have this problem.

## Citation
Please cite the following paper if you use this code directly or indirectly in your research/projects:
```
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
## License
Software Copyright License for non-commercial scientific research purposes. Before you download and/or use the Motion and Video (MoVi) dataset, please carefully read the terms and conditions stated on our [website](https://www.biomotionlab.ca/movi/) and in any accompanying documentation. If you are using the part of the dataset that was post-processed as part of [AMASS](https://amass.is.tue.mpg.de/en), you must follow all their [terms and conditions](https://amass.is.tue.mpg.de/license) as well. By downloading and/or using the data or the code (including downloading, cloning, installing, and any other use of this GitHub repository), you acknowledge that you have read these terms and conditions, understand them, and agree to be bound by them. If you do not agree with these terms and conditions, you must not download and/or use the MoVi dataset and any associated code and software. Any infringement of the terms of this agreement will automatically terminate your rights under this License.

The full text is in [LICENSE](LICENSE).
 
## Contact
The code in this repository is developed by [Saeed Ghorbani](https://saeed1262.github.io/).

If you have any questions you can contact us at [Saeed Ghorbani](mailto:saeed.ghorbani1262@gmail.com).
