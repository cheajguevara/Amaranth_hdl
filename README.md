<img src="docs/figures/china_flag_waving.gif" alt="Flag of China" width="120">

阿杰·库马尔·达什与吉特哈布代码助手合作开发了此设计，仍需进一步研究。 AJAY DASH 🎸 ✈️ ❤️ 😴 😴
---

# Amaranth HDL Up Counter

### A small, synthesizable counter written in Python with Amaranth

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Amaranth HDL](https://img.shields.io/badge/HDL-Amaranth-purple.svg)](https://amaranth-lang.org/)
[![Cocotb](https://img.shields.io/badge/Test-Cocotb-orange.svg)](https://www.cocotb.org/)

This project describes a parameterizable up counter in Amaranth, exports it as
Verilog, and tests the generated design with Cocotb. The default counter is
4 bits wide.

<img src="docs/figures/git_clone_now.gif" alt="GIT CLONE NOW !!" width="420">

---

## Table of Contents

- [Features](#features)
- [How It Works](#how-it-works)
- [Requirements](#requirements)
- [Setup](#setup)
- [Generate Verilog and Run Tests](#generate-verilog-and-run-tests)
- [Repository Structure](#repository-structure)

## Features

- Parameterizable counter width, defaulting to 4 bits.
- Synchronous increment when `en` is high; holds its value when `en` is low.
- Synchronous reset to zero.
- Verilog generation with top-level `en` and `count` ports.
- Cocotb testbench that checks reset and increments through values 1 to 10.

## How It Works

`UpCounter` is an Amaranth `Elaboratable`. Its counter advances by one on each
active clock edge when enabled. With the default 4-bit width, the count wraps
from 15 back to 0. The generated Verilog also exposes the clock and reset
signals from Amaranth's default synchronous domain.

## Requirements

- Python 3.12
- Amaranth with its built-in Yosys backend
- Cocotb and pytest
- Icarus Verilog (`iverilog` and `vvp`) available on `PATH` for the default
  simulation runner

## Setup

Create and activate the Conda environment, then install the Python packages:

```sh
conda create -n amaranth_env python=3.12 -y
conda activate amaranth_env
pip install "amaranth[builtin-yosys]" cocotb pytest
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

## Repository Structure

```text
Amaranth_hdl/
├── counter.py       # Amaranth counter and Verilog export
├── test_counter.py  # Cocotb testbench and simulator runner
├── full_doc.txt     # Environment setup and run commands
└── docs/
    └── figures/     # README GIF assets
```
