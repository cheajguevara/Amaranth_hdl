import os
from pathlib import Path
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ReadOnly
from cocotb_tools.runner import get_runner

@cocotb.test()
async def test_up_counter(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    # 1. Assert synchronous reset
    dut.rst.value = 1
    dut.en.value = 0
    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.count.value) == 0, f"Expected 0 during reset, got {int(dut.count.value)}"
    dut._log.info(f"Reset confirmed: count = {int(dut.count.value)}")

    # 2. Release reset and enable counting on the next clock edge
    await RisingEdge(dut.clk)
    dut.rst.value = 0
    dut.en.value = 1

    # 3. Verify counter increments from 1 to 10 on each rising edge
    for expected in range(1, 11):
        await RisingEdge(dut.clk)
        await ReadOnly()  # Wait for flip-flop outputs to settle after clock edge
        actual = int(dut.count.value)
        dut._log.info(f"Cycle {expected}: count = {actual} (expected {expected})")
        assert actual == expected, f"Mismatch at cycle {expected}: got {actual}, expected {expected}"

def test_runner():
    sim = os.getenv("SIM", "icarus")
    proj_path = Path(__file__).resolve().parent

    runner = get_runner(sim)
    runner.build(
        sources=[proj_path / "up_counter.v"],
        hdl_toplevel="up_counter",
        timescale=("1ns", "1ps"),
        always=True,
    )
    runner.test(
        hdl_toplevel="up_counter",
        test_module="test_counter",
    )

if __name__ == "__main__":
    test_runner()
