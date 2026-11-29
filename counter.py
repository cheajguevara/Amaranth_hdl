from amaranth import *
from amaranth.back import verilog

class UpCounter(Elaboratable):
    def __init__(self, width=4):
        self.en = Signal()
        self.count = Signal(width)

    def elaborate(self, platform):
        m = Module()
        with m.If(self.en):
            m.d.sync += self.count.eq(self.count + 1)
        return m

if __name__ == "__main__":
    dut = UpCounter(width=4)
    # Export to Verilog, explicitly exposing top-level ports
    verilog_code = verilog.convert(dut, name="up_counter", ports=[dut.en, dut.count])
    with open("up_counter.v", "w") as f:
        f.write(verilog_code)
    print("Generated up_counter.v")
    
