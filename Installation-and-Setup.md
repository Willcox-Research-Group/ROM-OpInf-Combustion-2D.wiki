This page walks through downloading the code and the associated data files.

For this walkthrough, we assume the (small) code files are to be placed in a folder `~/Desktop/combustion/` and the (large) data files are to be placed in a folder `/storage/combustion/`.
In the code examples, `$` indicates the command line.

## Download the Code

The preferred way to use and contribute to this repository is to [create a fork](https://guides.github.com/activities/forking/) of the source repository [Willcox-Research-Group/ROM-OpInf-Combustion-2D](https://github.com/Willcox-Research-Group/ROM-OpInf-Combustion-2D), then [create a local clone](https://docs.github.com/en/github/creating-cloning-and-archiving-repositories/cloning-a-repository) of the new fork.
On the command line, run
```shell
$ git clone https://<username>@github.com/<username>/ROM-OpInf-Combustion-2D.git ~/Desktop/combustion
```
where `<username>` is your [GitHub](https://github.com) username.

To get updates to the code, set the source repository as an [upstream remote](https://github.com/git-guides/git-remote):
```shell
$ cd ~/Desktop/combustion
$ git remote add upstream https://github.com/Willcox-Research-Group/ROM-OpInf-Combustion-2D.git
$ git config --local pull.rebase false
```
The following commands then update the repository.
```shell
$ cd ~/Desktop/combustion       # Navigate to the folder.
$ git checkout master           # Switch to the main branch.
$ git pull upstream master      # Pull updates from the source repository.
```

## Install Dependencies

This repository requires Python 3 and is built on standard packages in the [SciPy ecosystem](https://www.scipy.org/about.html), namely [`numpy`](https://numpy.org/), [`scipy`](https://scipy.org/), [`h5py`](http://www.h5py.org/), and [`matplotlib`](https://matplotlib.org/).
The central parts of the code also use the [`rom_operator_inference`](https://github.com/Willcox-Research-Group/rom-operator-inference-Python3).
All dependencies are listed in [`requirements.txt`](../blob/master/requirements.txt) and can be installed via `pip`.

```shell
$ python3 -m pip install --upgrade pip
$ python3 -m pip install -r ~/Desktop/combustion/requirements.txt
```

See [the dependency graph](../network/dependencies) for package version requirements.

## Download GEMS Data from Globus

A dataset [\[3\]](./References) of 30,000 high-fidelity solution snapshots produced by the General Equation and Mesh Solver (GEMS) is publicly available and hosted by [Globus](https://www.globus.org/).
See [this page](https://deepblue.lib.umich.edu/data/user-guide#download-globus) and the [Globus docs](https://docs.globus.org/how-to/) for login instructions.
To transfer the data set, the machine that will host it locally must first be [set up as a globus endpoint](https://docs.globus.org/how-to/globus-connect-personal-linux).
The following shell commands summarize the process.
```shell
# Create the data folder if needed.
$ mkdir -p /storage/combustion

# Download the latest version of the Globus personal client (e.g., for a Linux machine).
$ wget https://downloads.globus.org/globus-connect-personal/linux/stable/globusconnectpersonal-latest.tgz
$ tar -vzxf globusconnectpersonal-latest.tgz     # Unpack the archive.
$ cd globusconnectpersonal-*                     # Enter the created folder.

# Set up the endpoint. This requires an auth code from Globus online.
$ ./globusconnectpersonal -setup --no-gui

# Start the endpoint server.
$ nohup ./globusconnectpersonal -start -restrict-paths rw/storage/combustion &
```
At this point, select the following files from the collection on Globus to transfer to the endpoint:
- `grid.dat`
- `Data_150000to159999.tar`
- `Data_160000to169999.tar`
- `Data_170000to179999.tar`
- `Data_180000to189999.tar`
- `Data_190000to199999.tar`
- `Data_200000to209999.tar`
- `Data_210000to219999.tar`

<p align="center"><a target="_blank" href="https://deepblue.lib.umich.edu/data/concern/data_sets/6w924c14h/globus_download_redirect"><b>Download Data from Globus</b></a></p>

When the download process is finished, shut down the endpoint server with the following command.
```shell
$ ./globusconnectpersonal -stop
```

## Code Configuration

In [`config.py`](../blob/master/config.py), set the [`BASE_FOLDER`](../blob/master/config.py#L22) variable to the directory where the processed data should be placed, preferably as an absolute path.
This can be the folder containing the raw `.tar` data files or another folder.
```python
# In ~/Desktop/combustion/config.py

BASE_FOLDER = "/storage/combustion"
```
This folder must exist in order for the code to run.
