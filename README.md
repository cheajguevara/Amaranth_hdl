<img src="docs/figures/china_flag_waving.gif" alt="Flag of China" width="120">

阿杰·库马尔·达什与吉特哈布代码助手合作开发了此设计，仍需进一步研究。

AJAY DASH<br>
🎸 ✈️ ❤️ 😴 😴

<img src="docs/figures/marilyn.png" alt="Marilyn" width="160">
<img src="docs/figures/git_clone_now.gif" alt="GIT CLONE NOW !!" width="420">

---

# Amaranth HDL Counter and FIR Filter

### Synthesizable digital designs written in Python with Amaranth

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Amaranth HDL](https://img.shields.io/badge/HDL-Amaranth-purple.svg)](https://amaranth-lang.org/)
[![Cocotb](https://img.shields.io/badge/Test-Cocotb-orange.svg)](https://www.cocotb.org/)

This project contains a parameterizable Amaranth up counter and FIR filter
examples. The counter exports to Verilog and is tested with Cocotb; the FIR
examples simulate low-pass filtering and generate visual reports.

---

## Table of Contents

- [Features](#features)
- [How It Works](#how-it-works)
- [Requirements](#requirements)
- [Setup](#setup)
- [Generate Verilog and Run Tests](#generate-verilog-and-run-tests)
- [FIR Filter Simulations](#fir-filter-simulations)
- [Repository Structure](#repository-structure)

## Features

- Parameterizable counter width, defaulting to 4 bits.
- Synchronous increment when `en` is high; holds its value when `en` is low.
- Synchronous reset to zero.
- Verilog generation with top-level `en` and `count` ports.
- Cocotb testbench that checks reset and increments through values 1 to 10.
- 15-tap low-pass FIR filter simulation and a 3-tap moving-average example.
- Plot-based time- and frequency-domain reports for the FIR examples.

## How It Works

`UpCounter` is an Amaranth `Elaboratable`. Its counter advances by one on each
active clock edge when enabled. With the default 4-bit width, the count wraps
from 15 back to 0. The generated Verilog also exposes the clock and reset
signals from Amaranth's default synchronous domain.

The FIR examples are also implemented as Amaranth designs. `run_filter.py`
simulates a 15-tap, 100 Hz low-pass filter at a 1 kHz sample rate, while
`mini_fir.py` demonstrates a 3-tap `[1, 2, 1]` moving average.

## Requirements

- Python 3.12
- Amaranth with its built-in Yosys backend
- Cocotb, pytest, NumPy, SciPy, and Matplotlib
- Icarus Verilog (`iverilog` and `vvp`) available on `PATH` for the default
  simulation runner

## Setup

Create and activate the Conda environment, then install the Python packages:

```sh
conda create -n amaranth_env python=3.12 -y
conda activate amaranth_env
pip install "amaranth[builtin-yosys]" cocotb pytest numpy scipy matplotlib
```

Install Icarus Verilog separately if it is not already available on your
system. The test runner uses Icarus by default.

## Generate Verilog and Run Tests

Run these commands from the project directory:

```sh
python counter.py
python test_counter.py
```

The first command generates `up_counter.v`. The second builds and simulates
that Verilog with Cocotb. `test_counter.py` defaults to the Icarus runner; set
the `SIM` environment variable to select another Cocotb-supported simulator.

## FIR Filter Simulations

Run either example from the `FIR_FILTER` directory:

```sh
cd FIR_FILTER
python run_filter.py
python mini_fir.py
```

`run_filter.py` writes `filter_result.png`, showing the filter architecture
and input/output signals in the time and frequency domains. `mini_fir.py`
prints a cycle-by-cycle example and writes `mini_fir_result.png`. These
generated plots are ignored by Git.

## Repository Structure

```text
Amaranth_hdl/
├── counter.py       # Amaranth counter and Verilog export
├── test_counter.py  # Cocotb testbench and simulator runner
├── full_doc.txt     # Environment setup and run commands
├── FIR_FILTER/
│   ├── How_to.txt    # FIR setup and run instructions
│   ├── explain.txt   # 3-tap filter walkthrough
│   ├── fir_filter.v  # Generated Verilog for the 15-tap filter
│   ├── mini_fir.py   # 3-tap FIR example
│   └── run_filter.py # 15-tap FIR simulation
└── docs/
    └── figures/     # README flag, Marilyn, and clone images
```
