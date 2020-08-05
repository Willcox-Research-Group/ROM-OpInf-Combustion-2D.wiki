This document summarizes the problem statement for the single-injector 2D combustor.
See [\[2\]](./References) for full details.

## Computational Domain

We consider a two-dimensional representation of a combustion chamber with a single fuel injector.
The geometry is pictured below.

<!-- <p align="center"><img src="./figures/domain.svg"></p> -->
<p align="center"><img src="https://raw.githubusercontent.com/Willcox-Research-Group/ROM-OpInf-Combustion-2D/master/docs/figures/domain.svg"></p>

Methane (CH<sub>4</sub>) is introduced upstream (from the left) through the small injector and oxygen (O<sub>2</sub>) is introduced upstream through the large injector.
The chemicals react in a single-step combustion process, producing water (H<sub>2</sub>O) and carbon dioxide (CO<sub>2</sub>).
The stoichiometric equation is CH<sub>4</sub> + 2O<sub>2</sub> -> 2H<sub>2</sub>O + CO<sub>2</sub>.
Reactants flow downstream (to the right) and out, i.e., the right end of the domain is where combustion products are ejected.

## State Variables

In addition to the chemical species, the variables of greatest interest for engineering purposes are temperature and pressure.
The dynamics also depend on the density of the mixture, the velocity of the fluid flow, and the total energy.

| Variable Name | Symbol | Code | Units |
|          ---: | :---:  | :--: | :--:  |
| Pressure | _p_ | `p` | Pa | 
| _x_-velocity | _v_<sub>_x_</sub> | `vx` | m/s |
| _y_-velocity | _v_<sub>_y_</sub> | `vy` | m/s |
| Temperature | _T_ | `T` | K |
| Density | _ρ_ | `rho` | kg/m<sup>3</sup> |
| Specific volume | _ξ_ | `xi` | m<sup>3</sup>/kg |
| CH<sub>4</sub> mass fraction | _Y_<sub>_1_</sub> | `Y_CH4` | |
|  O<sub>2</sub> mass fraction | _Y_<sub>_2_</sub> |  `Y_O2` | |
| H<sub>2</sub>O mass fraction | _Y_<sub>_3_</sub> | `Y_H2O` | |
| CO<sub>2</sub> mass fraction | _Y_<sub>_4_</sub> | `Y_CO2` | |
| CH<sub>4</sub> molar concentration | _c_<sub>_1_</sub> | `c_CH4` | kmol/m<sup>3</sup> |
|  O<sub>2</sub> molar concentration | _c_<sub>_2_</sub> |  `c_O2` | kmol/m<sup>3</sup> |
| H<sub>2</sub>O molar concentration | _c_<sub>_3_</sub> | `c_H2O` | kmol/m<sup>3</sup> |
| CO<sub>2</sub> molar concentration | _c_<sub>_4_</sub> | `c_CO2` | kmol/m<sup>3</sup> |
| Total energy | _e_ | `e` | J/m<sup>3</sup> |

The variables are grouped in the following ways.
- _Conservation variables_ **q**<sub>c</sub> = \[_p_, _ρv_<sub>_x_</sub>, _ρv_<sub>_y_</sub>, _ρe_, _Yρ_<sub>_1_</sub>, _Yρ_<sub>_2_</sub>, _Yρ_<sub>_3_</sub>, _Yρ_<sub>_4_</sub> \]<sup>T</sup>: independent variables of the governing conservation equations.
- _GEMS variables_ **q**<sub>g</sub> = \[_p_, _v_<sub>_x_</sub>, _v_<sub>_y_</sub>, _T_, _Y_<sub>_1_</sub>, _Y_<sub>_2_</sub>, _Y_<sub>_3_</sub>, _Y_<sub>_4_</sub> \]<sup>T</sup>: solution variables of the finite volume CFD code that discretizes the conservation equations.
- _Learning variables_ **q**<sub>L</sub> = \[_p_, _v_<sub>_x_</sub>, _v_<sub>_y_</sub>, _T_, _ξ_, _c_<sub>_1_</sub>, _c_<sub>_2_</sub>, _c_<sub>_3_</sub>, _c_<sub>_4_</sub> \]<sup>T</sup>: variables used by Operator Inference to learn a reduced-order model (ROM) for the problem.

## Governing Dynamics

The combustion dynamics are governed by the conservation equations for mass, momentum, energy, and species mass fraction, ∂**q**<sub>c</sub> / ∂t + ∇.(**K** - **K**<sub>_v_</sub>) = **S**, where
- **K** is the inviscid flux,
- **K**<sub>_v_</sub> is the viscous flux, and
- **S** is the source term defined by the combustion reaction.

The boundary conditions are as follows.
- Top and bottom wall: no-slip conditions.
- Upstream at the inlets: constant mass flow (fuel / oxidizer being injected).
- Downstream at the outlet: non-reflecting while maintaining chamber pressure (reactants being ejected).

It is shown in [\[2\]](./References) that by transforming from the conservative variables **q**<sub>c</sub> to **q**<sub>L</sub>, the governing equations become nearly quadratic.
The strategy we pursue is to obtain high-dimensional simulation data, transform it to the variables **q**<sub>L</sub>, and learn a quadratic ROM from the transformed data with Operator Inference.

## High-dimensional Data: GEMS

The General Equation and Mesh Solver (GEMS), a finite-volume CFD code developed at Purdue University, was used to simulate the combustion conservation equations.
The computational domain is discretized into _n_<sub>_x_</sub> = 38523 cells and the solution is computed for the 8 variables **q**<sub>g</sub>, resulting in _n_ = 38523 x 8 = 308184 entries for a full solution at a single time.
Data is available for 30,000 time steps with step size 10<sup>-7</sup>s, i.e., 3 ms of simulation time.
See [**Installation and Setup**](./Installation-and-Setup) for download instructions.
Stacking these 30,000 data snapshots column-wise into a single matrix yields the 308184x30000 snapshot matrix that constitutes available training data for a ROM.

## Low-dimensional Models: Operator Inference

Our goal is to employ [Operator Inference](https://github.com/Willcox-Research-Group/rom-operator-inference-Python3/blob/master/DETAILS.md) to learn low-dimensional reduced-order models (ROMs) that faithfully represent the combustion dynamics.
The learning takes place in the following steps (see, e.g., Algorithm 1 of [\[1\]](./References)).
1. Transform ("lift") the GEMS variables **q**<sub>g</sub> to the learning variables **q**<sub>L</sub>, exposing a nearly-quadratic structure in the governing equations [\[2\]](./References).
2. Scale each of the learning variables so that large-value variables (e.g., pressure and temperature) do not dominate the learning.
3. Compute the proper orthogonal decomposition (POD) of the scaled learning variables.
4. Project the scaled data to the low-dimensional subspace defined by the POD basis.
5. Estimate time derivatives of the projected data through finite differences.
6. Use Operator Inference with an optimal regularization parameter to learn a ROM from the projected data.

See [this page](https://github.com/Willcox-Research-Group/rom-operator-inference-Python3/blob/master/DETAILS.md) for an overview of Operator Inference and [**Documentation**](./Documentation) for details on using the code to do the ROM learning.

## Quantities of Interest

To judge the effectiveness of a learned ROM for this problem, we compare simulation output from the ROM to the output of GEMS in three main ways.
- _Time traces_ of the learning variable at specified locations in the computational domain, e.g., the pressure at the corner of the domain above the injector as a function of time.
- _Statistical features_ of the flow, e.g., the temperature averaged over the entire spatial domain as a function of time.
- _Coherent structures_ of the flow in two dimensions.

See [**Results**](./Results) for plots and analysis.