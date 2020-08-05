This page details the process of creating and analyzing reduced-order models (ROMs) for the GEMS combustion data.
See [**Installation and Setup**](./Installation-and-Setup) for initial instructions on downloading the code and the data.

For this walkthrough, we assume the code is placed in `~/Desktop/combustion`, the data is in `/storage/combustion`, and [`config.BASE_FOLDER`](../blob/master/config.py#L22) is set to `/storage/combustion`.

## Contents

1. [**Unpack**](#1-unpack): extract GEMS data from raw `.tar` files.
2. [**Preprocess**](#2-preprocess): prepare a set of training data.
3. [**Train**](#3-train): learn reduced-order models (ROMs) from training data.
4. [**Analyze**](#4-analyze): reconstruct and compare results of trained ROMs.
5. [**Export**](#5-export): write Tecplot-friendly files for full-domain visualization.


## 1. Unpack

The script [`step1_unpack.py`](../blob/master/step1_unpack.py) reads the GEMS output directly from the `.tar` archives downloaded from Globus, gathers the data into a single data set, and saves it in [HDF5](https://www.h5py.org) format.
The process runs in parallel (via the [`multiprocessing`](https://docs.python.org/3/library/multiprocessing.html) module) and takes several minutes.
After the process completes successfully, the `.tar` archives from Globus may be deleted.

```shell
# See usage details.
$ python3 step1_unpack.py --help

# Read the GEMS .tar files.
$ python3 step1_unpack.py /storage/combustion
```

The snapshot data can then be accessed with [`utils.load_gems_data()`](../blob/master/utils.py#L111) or the following code.

```python
>>> import h5py
>>> import config

>>> with h5py.File(config.gems_data_path(), 'r') as hf:
...     gems_data = hf["data"][:,:]     # The GEMS snapshots.
...     time_domain = hf["time"][:]     # The associated time domain.
```
Note carefully the `[:]` and `[:,:]`, which are required to load the actual data from the file.

Each column of `gems_data` is a snapshot, i.e., `gems_data[:,j]` is **q**<sub>g</sub>(_t_<sub>_j_</sub>).
The first `DOF = 38523` rows of data represent the first native variable, and so on.
The variables are, in order,
1. Pressure \[Pa\]
2. _x_-velocity \[m/s\]
3. _y_-velocity \[m/s\]
4. Temperature \[K\]
5. CH<sub>4</sub> (methane) Mass Fraction
6. O<sub>2</sub> (oxygen) Mass Fraction
7. H<sub>2</sub>O (water) Mass Fraction
8. CO<sub>2</sub> (carbon dioxide) Mass Fraction

See [**Problem Statement**](./Problem-Statement) for more on the setting.

## 2. Preprocess

The data must be preprocessed to make it more suitable for Operator Inference.
The script [`step2_preprocess.py`](../blob/master/step2_preprocess.py) generates training data for reduced-order model learning in three steps:
1. Transform the GEMS variables **q**<sub>g</sub> to the learning variables **q**<sub>L</sub>, then scale the learning variables to the intervals defined by [`config.SCALE_TO`](../blob/master/config.py#L84).
2. Compute the POD basis (the dominant left singular vectors) of the lifted, scaled snapshot training data and save the basis and the corresponding singular values.
3. Project the lifted, scaled snapshot training data to the low-dimensional subspace defined by the POD basis, compute velocity information for the projected snapshots, and save the projected data.

These three steps can also performed separately by [step2a_lift.py](../blob/master/step2a_lift.py), [step2b_basis.py](../blob/master/step2b_basis.py), and [step2c_project.py](../blob/master/step2c_project.py), respectively.

```shell
# See usage details.
$ python3 step2_preprocess.py --help

# Generate a training data from the first 10,000 GEMS snapshots with 44 POD modes.
$ python3 step2_preprocess.py 10000 44

# Equivalently, do the three steps separately.
$ python3 step2a_lift.py 10000          # Lift and scale 10,000 GEMS snapshots.
$ python3 step2b_basis.py 10000 44      # Compute the rank-44 POD basis.
$ python3 step2c_project.py 10000 44    # Project the lifted, scaled snapshots.
```

To access the resulting POD basis and the associated singular values, use [`utils.load_basis()`](../blob/master/utils.py#L241) or the following code.
```python
>>> import h5py
>>> import config

>>> with h5py.File(config.basis_path(), 'r') as hf:
...     V = hf["V"][:]              # The POD basis (left singular vectors).
...     svdvals = hf["svdvals"][:]  # The associated singular values.
```
To access the resulting projected data, use [`utils.load_projected_data()`](../blob/master/utils.py#L279) or the following.
```python
>>> import h5py
>>> import config

>>> with h5py.File(config.projected_data_path(), 'r') as hf:
...     X_ = hf["data"][:]          # The projected snapshots.
...     Xdot_ = hf["xdot"][:]       # The associated projected velocities.
...     times = hf["time"][:]       # The time domain for the snapshots.
...     scales = hf["scales"][:]    # Info on how the data was scaled.
```

## 3. Train

## 4. Analyze

## 5. Export
