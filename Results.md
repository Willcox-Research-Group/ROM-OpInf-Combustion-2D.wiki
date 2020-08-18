This page contains visual results for [\[1\]](#References).
<!-- See [**this Google Drive folder**]() for the complete collection of files, including high-resolution `.mp4` files for the animations. -->

## Contents

- [**Sensitivity to Training Data**](#sensitivity-to-training-data)
    - [**Point Traces**](#point-traces)
    - [**Statistical Features**](#statistical-features)
    - [**Full-domain Animations**](#full-domain-animations)
- [**Comparison to POD-DEIM**](#comparison-to-pod-deim)
    - [**Point Traces**](#point-traces-1)
    - [**Statistical Features**](#statistical-features-1)
    - [**Full-domain Animations**](#full-domain-animations-1)

## Sensitivity to Training Data

The combustion problem exhibits rich and complex dynamics that are difficult to capture with POD-based reduced-order modeling techniques.
Therefore, the reduced-order models produced by regularized Operator Inference are sensitive to the amount of data used in the learning.
In this section, we compare ROMs learned through Operator Inference with the first _k_ = 10,000, 20,000, and 30,000 GEMS snapshots as training data.
For the dimension _r_ of each ROM (the number of POD modes), we select the smallest integer such that the cumulative energy exceeds 98.5%.  Appropriate regularization factors λ are chosen via Algorithm 1 of [\[1\]](#References).

|       |   _k_  |   _r_  |    λ   |
| ----: | :----: | :----: | :----: |
| ROM 1 | 10,000 |   22   | 34,610 |
| ROM 2 | 20,000 |   44   | 29,638 |
| ROM 3 | 30,000 |   68   | 52,878 |

### Point Traces

The plots in this section show each learning variable in time at the four monitoring locations indicated below.

<p align="center"><img src="./figures/domain.svg"></p>

While it can be misleading to assess accuracy based on predictions at a single spatial point, these plots reveal several representative insights:
- As the amount of training data increases, the ROM predictions change significantly and generally (but not always) improve.
- Good ROM performance over the training region is not sufficient to produce good predictive behavior.
- Variables with quasi-periodic behavior (pressure and velocities) are better approximated by the ROM than temperature and chemical species concentrations. Temperature in particular exhibits nonlinear, multiscale behavior that is difficult to capture.

**Pressure**
<p align="center"><img src="./figures/pointtrace_p.svg"></p>

**_x_-velocity**
<p align="center"><img src="./figures/pointtrace_vx.svg"></p>

**_y_-velocity**
<p align="center"><img src="./figures/pointtrace_vy.svg"></p>

**Temperature**
<p align="center"><img src="./figures/pointtrace_T.svg"></p>

**Specific Volume**
<p align="center"><img src="./figures/pointtrace_xi.svg"></p>

**Methane**
<p align="center"><img src="./figures/pointtrace_CH4.svg"></p>

**Oxygen**
<p align="center"><img src="./figures/pointtrace_O2.svg"></p>

**Water**
<p align="center"><img src="./figures/pointtrace_H2O.svg"></p>

**Carbon Dioxide**
<p align="center"><img src="./figures/pointtrace_CO2.svg"></p>

### Statistical Features

The following plots show spatial averages and integrals of the learning variables as functions of time, which give a more global sense of the ROM predictive accuracy.
In each case, the ROMs are able to accurately re-predict the training data and capture much of the overall system behavior in the prediction phase.

**Spatial Averages**
<p align="center"><img src="./figures/pointtrace_means.svg"></p>

**Species Concentration Integrals**
<p align="center"><img src="./figures/pointtrace_sums.svg"></p>

### Full-domain Animations

The following animations compare the three Operator Inference ROMs to the GEMS output over the entire domain.
As with the point traces shown earlier, we see that the ROMs have impressive accuracy over the training region, but lose accuracy as they attempt to predict dynamics beyond the training horizon.
However, many of the coherent features are reasonably predicted, especially the recirculation zone dynamics near the dump plane (_x_ = 0).

**Pressure and Temperature**
<p align="center">
    <img src="https://drive.google.com/uc?export=view&id=1gHFIpXUf782Tl9IlN8mO033iBczgdg-J" width="300" hspace="100">
    <img src="https://drive.google.com/uc?export=view&id=1te5mf7PtLcPM1D--QGBxcxIqNVyhr5xp" width="300">
</p>

**Velocities**
<p align="center">
    <img src="https://drive.google.com/uc?export=view&id=1ZsSXySdXw7ozzQPk44IIpWPwOKFk9myS" width="300" hspace="100">
    <img src="https://drive.google.com/uc?export=view&id=1BVkGtsgqKlDGAeuQGFxSAz4yGzgq9bjs" width="300">
</p>

**Chemical Species**
<p align="center">
    <img src="https://drive.google.com/uc?export=view&id=1HfKMyeHTwcLrc2_a2i50LoN-gjLjmez8" width="300" hspace="100">
    <img src="https://drive.google.com/uc?export=view&id=1xA60T-d_o3juR5ObHaUcjOkQR9I-mq1m" width="300">
</p>
<p align="center">
    <img src="https://drive.google.com/uc?export=view&id=1pQyh6YOZqb0rRT3BPBipXVkn4l-n_2FF" width="300" hspace="100">
    <img src="https://drive.google.com/uc?export=view&id=1UvSDMjxB_dE5_9k_3LXSzEQF2E-u_026" width="300">
</p>

## Comparison to POD-DEIM

The ROMs produced by regularized Operator Inference hold up well in comparison to more sophisticated methods.
In this section, we compare the ROM trained from _k_ = 10,000 snapshots and _r_ = 22 POD modes (examined in [the previous section](#sensitivity-to-training-data)) with a state-of-the-art least-squares Petrov-Galerkin POD-DEIM method that directly queries the GEMS code for nonlinear residual evaluations.
Operator Inference represents a significant speedup over POD-DEIM because it is completely independent of the GEMS code.

|                                     |             GEMS | POD-DEIM ROM | Operator Inference ROM |
| ----------------------------------: | :--------------: | :----------: | :--------------------: |
| **Simulation time for 6ms of data** | ~1,200 CPU hours |  ~30 minutes |           ~0.5 seconds |

### Point Traces

**Pressure**
<p align="center"><img src="./figures/comparepoddeim_p.svg"></p>

**_x_-velocity**
<p align="center"><img src="./figures/comparepoddeim_vx.svg"></p>

**_y_-velocity**
<p align="center"><img src="./figures/comparepoddeim_vy.svg"></p>

**Temperature**
<p align="center"><img src="./figures/comparepoddeim_T.svg"></p>

**Specific Volume**
<p align="center"><img src="./figures/comparepoddeim_xi.svg"></p>

**Methane**
<p align="center"><img src="./figures/comparepoddeim_CH4.svg"></p>

**Oxygen**
<p align="center"><img src="./figures/comparepoddeim_O2.svg"></p>

**Water**
<p align="center"><img src="./figures/comparepoddeim_H2O.svg"></p>

**Carbon Dioxide**
<p align="center"><img src="./figures/comparepoddeim_CO2.svg"></p>

### Statistical Features

**Spatial Averages**
<p align="center"><img src="./figures/comparepoddeim_means.svg"></p>

**Species Concentration Integrals**
<p align="center"><img src="./figures/comparepoddeim_sums.svg"></p>

### Full-domain Animations

**Pressure and Temperature**
<p align="center">
    <img src="https://drive.google.com/uc?export=view&id=1BFZgoHHqBNWddAtr8MJ9GKWe7pyboi3V" width="300" hspace="100">
    <img src="https://drive.google.com/uc?export=view&id=13rcKlq-bEx4Z0bV6myIqqgMYmYXzp3sX" width="300">
</p>

**Velocities**
<p align="center">
    <img src="https://drive.google.com/uc?export=view&id=1UXeMs_0Pvyy4hVEpXa-bzkBnchBLRc7b" width="300" hspace="100">
    <img src="https://drive.google.com/uc?export=view&id=1wGP34avgp18s3d2oj5jmrg1gCxC-XnKM" width="300">
</p>

**Chemical Species**
<p align="center">
    <img src="https://drive.google.com/uc?export=view&id=1JwsChkddD-p5afWh89lji3c7zSkOr2og" width="300" hspace="100">
    <img src="https://drive.google.com/uc?export=view&id=1fmDYMr9Wce5srWYXSFS3CIWzJnm4yYag" width="300">
</p>
<p align="center">
    <img src="https://drive.google.com/uc?export=view&id=1Eci8vIjFOnYLxhObqRBSg5aDEbHL4oxn" width="300" hspace="100">
    <img src="https://drive.google.com/uc?export=view&id=1BYUZb2AMR1Pmd-RX-logpCyqxY1bMsW0" width="300">
</p>