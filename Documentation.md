This page details the process of creating and analyzing reduced-order models (ROMs) for the GEMS combustion data.
See
[**Problem Statement**](./Problem-Statement) for an overview of the setting and the data;
see [**Installation and Setup**](./Installation-and-Setup) for initial instructions on downloading the code and the data.

In the code examples, `$` indicates the command line and `>>>` indicates Python.
The code itself is internally documented and can be accessed on the fly with dynamic object introspection, e.g.,

```python
>>> import utils
>>> help(utils.load_gems_data)
```

## Contents

1. [**Unpack**](#1-unpack): extract GEMS data from raw `.tar` files.
2. [**Preprocess**](#2-preprocess): prepare a set of training data.
3. [**Train**](#3-train): learn ROMs from training data.
4. [**Plot**](#4-plot): simulate trained ROMs and plot results.
5. [**Export**](#5-export): write [Tecplot](https://www.tecplot.com/)-friendly files for full-domain visualization.
- [**Complete Example**](#complete-example)

## 1. Unpack

The script [`step1_unpack.py`](../blob/master/step1_unpack.py) reads the GEMS output directly from the `.tar` archives downloaded from Globus, gathers the data into a single data set, and saves it in [HDF5](https://www.h5py.org) format.
The process [runs in parallel](https://docs.python.org/3/library/multiprocessing.html) module) and takes several minutes.
After the process completes successfully, the `.tar` archives from Globus may be deleted.

**Usage**

```
python3 step1_unpack.py --help
python3 step1_unpack.py DATAFOLDER [--overwrite]

positional arguments:
  DATAFOLDER   the folder containing the raw .tar data files

optional arguments:
  -h, --help   show this help message and exit
  --overwrite  overwrite the existing HDF5 data file
```

**Examples**

```shell
# Process the raw .tar data files that are placed in /storage/combustion/.
$ python3 step1_unpack.py /storage/combustion

# Process the raw .tar data files that are placed in /storage/combustion/, overwriting the resulting HDF5 file if it already exists.
$ python3 step1_unpack.py /storage/combustion --overwrite

```

**Loading Results**: [`utils.load_gems_data()`](../blob/master/utils.py#L111).

```python
>>> import utils
>>> gems_data, t = utils.load_gems_data()
```

Each column of `gems_data` is a single snapshot, i.e., `gems_data[:,j]` is the full GEMS solution for all 8 native variables at time `t[j]`.
The first `DOF = 38523` rows of data represent the first variable, and so on.
The variables are, in order,
1. Pressure \[Pa\]
2. _x_-velocity \[m/s\]
3. _y_-velocity \[m/s\]
4. Temperature \[K\]
5. CH<sub>4</sub> (methane) Mass Fraction
6. O<sub>2</sub> (oxygen) Mass Fraction
7. H<sub>2</sub>O (water) Mass Fraction
8. CO<sub>2</sub> (carbon dioxide) Mass Fraction

See [**Problem Statement**](./Problem-Statement) for more details.

## 2. Preprocess

The GEMS snapshot data must be preprocessed to be suitable for Operator Inference.
The script [`step2_preprocess.py`](../blob/master/step2_preprocess.py) generates training data for reduced-order model learning in three steps:
1. Transform the GEMS variables **q**<sub>g</sub> to the learning variables **q**<sub>L</sub>, then scale the learning variables to the intervals defined by [`config.SCALE_TO`](../blob/master/config.py#L84).
2. Compute the POD basis (the dominant left singular vectors) of the lifted, scaled snapshot training data and save the basis and the corresponding singular values.
3. Project the lifted, scaled snapshot training data to the low-dimensional subspace defined by the POD basis, compute velocity information for the projected snapshots, and save the projected data.

These three steps can also performed separately by [step2a_transform.py](../blob/master/step2a_transform.py), [step2b_basis.py](../blob/master/step2b_basis.py), and [step2c_project.py](../blob/master/step2c_project.py), respectively.

**Usage**

```
python3 step2_preprocess.py --help
python3 step2_preprocess.py TRAINSIZE MODES [...] [--moderange]

positional arguments:
  TRAINSIZE    number of snapshots in the training data
  MODES        number of POD modes for projecting data

optional arguments:
  -h, --help   show this help message and exit
  --moderange  if two modes given, treat them as min, max and project for each
               integer in [min, max]
```

**Examples**

```shell
# Get training data set from the first 10,000 GEMS snapshots with 44 POD modes.
$ python3 step2_preprocess.py 10000 44

# Equivalently, do the three steps separately.
$ python3 step2a_transform.py 10000     # Transform (lift and scale) 10,000 GEMS snapshots.
$ python3 step2b_basis.py 10000 44      # Compute a rank-44 POD basis from the transformed snapshots.
$ python3 step2c_project.py 10000 44    # Project the transformed snapshots and estimate time derivatives.

# Get training data from 20,000 snapshots and project it with r POD modes for every integer r from 25 through 50 (inclusive).
$ python3 step2_preprocess.py 20000 25 50 --moderange
```

**Loading Results**:

- [`utils.load_scaled_data()`](../blob/master/utils.py#L201) for the lifted, scaled snapshots and scaling information;
- [`utils.load_basis()`](../blob/master/utils.py#L241) for the POD basis and associated singular values;
- [`utils.load_projected_data()`](../blob/master/utils.py#L279) for the projected snapshots and related data.

```python
>>> import utils
>>> trainsize = 10000       # Number of snapshots used as training data.
>>> num_modes = 44          # Number of POD modes.

>>> X, t, scales = utils.load_scaled_data(trainsize)
>>> V, svdvals = utils.load_basis(trainsize, num_modes)
>>> X_, Xdot_, t, scales = utils.load_projected_data(trainsize, num_modes)
```

Here,
- `X[:,j]` is a lifted, scaled snapshot corresponding to time `t[j]`;
- `V[:,j]` is a basis vector corresponding to the singular value `svdvals[j]`;
- `X_[:,j]` is a projected snapshot with approximate time derivative `Xdot_[:,j]`, both corresponding to time `t[j]`;
- `scales[i,:]` is the min / max of learning variable _i_ before scaling (see [`data_processing.scale()`](../blob/master/data_processing.py#L113) and [`data_processing.unscale()`](../blob/master/data_processing.py#L229)).

The `t` returned by `utils.load_scaled_data()` and `utils.load_projected_data()` are identical; the same goes for `scales`.

## 3. Train

The script [`step3_train.py`](../blob/master/step3a_project.py) uses data prepared in [step 2](#2-preprocess) to train reduced-order models (ROMs) with [Tikhonov-regularized Operator Inference](https://github.com/Willcox-Research-Group/rom-operator-inference-Python3/wiki/Operator-Inference#regularization).
The learned ROM operators are saved in HDF5 format for later use.

This script has three modes for designating or determining an appropriate regularization parameter λ, indicated with the following command line flags.
- `--save-all`: train and save a ROM for each explicitly explicitly λ.
- `--gridsearch`:
- `--minimize`:

**Usage**

```
python3 step3_train.py --help
python3 step3_train.py TRAINSIZE --save-all   --modes R [...] [--moderange] --regularization REG [...] [--regrange NREGS]
python3 step3_train.py TRAINSIZE --gridsearch --modes R [...] [--moderange] --regularization REG [...] [--regrange NREGS] --testsize TESTSIZE --margin TAU
python3 step3_train.py TRAINSIZE --minimize   --modes R [...] [--moderange] --regularization REGLOW REGHIGH               --testsize TESTSIZE --margin TAU

positional arguments:
  TRAINSIZE             number of snapshots in the training data

optional arguments:
  -h, --help            show this help message and exit
  --save-all            train and save ROMs for each regulazation
  --gridsearch          train with all regularization candidates and save only the best ROM
  --minimize            find the best regularization within an interval via minimize scalar minimization
  -r R [...], --modes R [...]
                        number(s) of POD modes used to project data
  --moderange           if two modes given, treat them as min, max and train for each integer in [min, max]
  -reg REG [...], --regularization REG [...]
                        regularization parameter(s) for ROM training or, with --minimize, upper and lower bounds for the regularization
  --regrange NREGS      if two regularizations given, treat them as min, max and train with NREGS regularizations logarithmically spaced in [min,max]
  -tf TESTSIZE, --testsize TESTSIZE
                        number of time steps for which the trained ROM must satisfy the POD bound
  -tau TAU, --margin TAU
                        percent that the POD coefficients of the ROM simulation are allowed to deviate in magnitude from the training data
```

**Examples**

```shell
## --save-all: save each specified model.

# Use 10,000 projected snapshots to learn a ROM of dimension 24 with a regularization parameter of 6 x 10^4.
$ python3 step3_train.py 10000 --save-all --modes 24 --regularization 6e4

# Use 20,000 projected snapshots to learn ROMs of dimension 24, 26, and 29, each with regularization parameters of 7 x 10^4.
$ python3 step3_train.py 15000 --save-all --modes 24 26 29 --regularization 7e4

# Use 10,000 projected snapshots to learn ROMs of dimension 24 with regularzation parameters of 6 x 10^4 and 7 x 10^4.
$ python3 step3_train.py 20000 --save-all --modes 24 --regularization 6e4 7e4

# Use 10,000 projected snapshots to learn ROMs of dimension 17 through 30, each with regularization parameters of 6 x 10^4.
$ python3 step3_train.py 10000 --save-all --modes 17 30 --moderange --regularization 6e4

## --gridsearch: save only the best model from the specified regularizations.

# Use 10,000 projected snapshots to learn a ROM of dimension 24 and save the one with the best regularization out of 5 x 10^4, 6 x 10^4, and 7 x 10^4 in which the integrated POD modes stay within 150% of the training data in magnitude for 60,000 time steps.
$ python3 step3_train.py 10000 --gridsearch --modes 24 --regularization 5e4 6e4 7e4 --testsize 60000 --margin 1.5

# Use 20,000 projected snapshots to learn a ROM of dimension 30 and save the one with the best regularization parameter out of a logarithmically spaced grid of 20 candidates from 10^4 to 10^5, requiring the integrated POD modes to stay within 200% of the training data in magnitude for 40,000 steps.
$ python3 step3_train.py 20000 --gridsearch --modes 30 --regularization 1e4 1e5 --regrange 20 --testsize 40000 --margin 2

## --minimize: save only the best model from an interval of regularization parameters, using a one-dimensional bisection-type minimization search.

# Use 10,000 projected snapshots to learn a ROM of dimension 22 and save the one with the best regularization parameter out between 10^4 and 10^5 in which the integrated POD modes stay within 150% of the training data in magnitude for 60,000 time steps.
$ python3 step3_train.py 10000 --minimize --modes 22 --regularization 1e4 1e5 --testsize 60000 --margin 1.5
```

**Loading Results**: [`utils.load_rom()`](../blob/master/utils.py#L330).

```python
>>> import utils
>>> trainsize = 10000       # Number of snapshots used as training data.
>>> num_modes = 44          # Number of POD modes.
>>> reg = 1e4               # Regularization parameter for Operator Inference.

>>> rom = utils.load_rom(trainsize, num_modes, reg)
```
Here `rom` is an object of type `rom_operator_inference.InferredContinuousROM`.
See [the API](https://github.com/Willcox-Research-Group/rom-operator-inference-Python3/wiki/API-Reference#inferredcontinuousrom) for documentation.


## 4. Plot

**Usage**

```
python3 step4_plot.py --help
```

**Examples**

```shell
$ python3 step4_plot.py --help
```

**Loading Results**:

## 5. Export

**Usage**

```
python3 step5_export.py --help
```

**Examples**

```shell
$ python3 step5_export.py --help
```

**Loading Results**: use [Tecplot](https://www.tecplot.com/).

## Complete Example

For this walkthrough, we assume the (small) code files exist in a folder `~/Desktop/combustion`, the (large) data files exist in a folder `/storage/combustion`, and the [`BASE_FOLDER`](../blob/master/config.py#L22) variable in [`config.py`]((../blob/master/config.py) is set to `/storage/combustion`.

Suppose we want to create a ROM from 20,000 snapshots with 44 POD modes and create some visualizations to analyze its performance.
We don't know an appropriate value for the regularization parameter λ as of yet.

```shell
# Navigate to the code directory.
$ cd ~/Desktop/combustion

# Unpack the raw data in the data directory.
$ python3 step1.py /storage/combustion

# Prepare a set of training data with 20,000 snapshots and 44 POD modes.
$ python3 step2_preprocess.py 20000 44

# Train a ROM for a wide range of regularization parameters.

```
