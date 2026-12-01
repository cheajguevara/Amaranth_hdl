import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from amaranth import *
from amaranth.sim import Simulator


class MiniFIR(Elaboratable):
    def __init__(self):
        self.coeffs = [1, 2, 1]  # Weights sum to 4 (2^2)

        self.data_in = Signal(signed(12))
        self.data_out = Signal(signed(16))
        self.taps = [Signal(signed(12), name=f"tap_{i}") for i in range(3)]

    def elaborate(self, platform):
        m = Module()

        # Shift register: new sample enters tap_0, older samples shift right
        m.d.sync += [
            self.taps[0].eq(self.data_in),
            self.taps[1].eq(self.taps[0]),
            self.taps[2].eq(self.taps[1]),
        ]

        # Multiply-Accumulate: (1 * tap_0) + (2 * tap_1) + (1 * tap_2)
        total = (
            self.taps[0] * self.coeffs[0]
            + self.taps[1] * self.coeffs[1]
            + self.taps[2] * self.coeffs[2]
        )
        m.d.sync += self.data_out.eq(total)

        return m


def run_amaranth_sim(input_samples):
    """Helper to run any input array through the MiniFIR hardware."""
    dut = MiniFIR()
    outputs = []
    tap_history = []

    async def testbench(ctx):
        for val in input_samples:
            ctx.set(dut.data_in, int(val))
            await ctx.tick()
            tap_history.append((
                ctx.get(dut.taps[0]),
                ctx.get(dut.taps[1]),
                ctx.get(dut.taps[2]),
            ))
            raw_sum = ctx.get(dut.data_out)
            outputs.append(raw_sum >> 2)  # >> 2 is identical to dividing by 4

    sim = Simulator(dut)
    sim.add_clock(1e-6)
    sim.add_testbench(testbench)
    sim.run()
    return outputs, tap_history


def draw_3tap_diagram(ax):
    """Draws the 3-tap FIR hardware architecture."""
    ax.set_xlim(-0.8, 5.2)
    ax.set_ylim(-0.2, 3.3)
    ax.axis("off")
    ax.set_title(
        "1. Hardware Architecture: 3-Tap Mini-FIR [b0=1, b1=2, b2=1] (Scaled by 4)",
        fontsize=11,
        fontweight="bold",
    )

    cols = [
        {"x": 0.7, "label": "b0 = 1", "tap": "tap_0"},
        {"x": 2.2, "label": "b1 = 2", "tap": "tap_1"},
        {"x": 3.7, "label": "b2 = 1", "tap": "tap_2"},
    ]

    y_top, y_mul, y_sum = 2.6, 1.5, 0.45

    ax.text(-0.55, y_top, "x[n]\n(Noisy In)", ha="center", va="center", fontsize=9, fontweight="bold", color="tab:blue")
    ax.annotate("", xy=(cols[0]["x"], y_top), xytext=(-0.15, y_top), arrowprops=dict(arrowstyle="->", lw=1.5))

    for i, col in enumerate(cols):
        x = col["x"]

        if i > 0:
            prev_x = cols[i - 1]["x"]
            z_x = (prev_x + x) / 2
            ax.annotate("", xy=(z_x - 0.25, y_top), xytext=(prev_x, y_top), arrowprops=dict(arrowstyle="->", lw=1.5))
            rect = patches.FancyBboxPatch(
                (z_x - 0.25, y_top - 0.2), 0.5, 0.4,
                boxstyle="round,pad=0.03", facecolor="#e8f1fa", edgecolor="black", lw=1.3
            )
            ax.add_patch(rect)
            ax.text(z_x, y_top, r"$z^{-1}$", ha="center", va="center", fontsize=10, fontweight="bold")
            ax.annotate("", xy=(x, y_top), xytext=(z_x + 0.25, y_top), arrowprops=dict(arrowstyle="->", lw=1.5))

        ax.plot(x, y_top, "ko", markersize=4)
        ax.text(x, y_top + 0.22, col["tap"], ha="center", va="center", fontsize=8.5, color="dimgray")
        ax.annotate("", xy=(x, y_mul + 0.2), xytext=(x, y_top), arrowprops=dict(arrowstyle="->", lw=1.3))

        ax.add_patch(patches.Circle((x, y_mul), 0.19, facecolor="#fff5e6", edgecolor="black", lw=1.3))
        ax.text(x, y_mul, r"$\times$", ha="center", va="center", fontsize=11, fontweight="bold")
        ax.text(x - 0.52, y_mul, col["label"], ha="center", va="center", fontsize=8.5, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.15", facecolor="#fffdf5", edgecolor="gray", lw=0.8))
        ax.annotate("", xy=(x - 0.19, y_mul), xytext=(x - 0.32, y_mul), arrowprops=dict(arrowstyle="->", lw=1.2))

        if i == 0:
            ax.plot([x, x], [y_mul - 0.19, y_sum], "k-", lw=1.3)
            ax.annotate("", xy=(cols[1]["x"] - 0.19, y_sum), xytext=(x, y_sum), arrowprops=dict(arrowstyle="->", lw=1.3))
        else:
            ax.add_patch(patches.Circle((x, y_sum), 0.19, facecolor="#eafaf1", edgecolor="black", lw=1.3))
            ax.text(x, y_sum, r"$\Sigma$", ha="center", va="center", fontsize=11, fontweight="bold")
            ax.annotate("", xy=(x, y_sum + 0.19), xytext=(x, y_mul - 0.19), arrowprops=dict(arrowstyle="->", lw=1.3))
            if i == 1:
                ax.annotate("", xy=(cols[2]["x"] - 0.19, y_sum), xytext=(x + 0.19, y_sum), arrowprops=dict(arrowstyle="->", lw=1.3))

    ax.annotate("", xy=(4.25, y_sum), xytext=(cols[-1]["x"] + 0.19, y_sum), arrowprops=dict(arrowstyle="->", lw=1.4))
    shift_box = patches.FancyBboxPatch(
        (4.25, y_sum - 0.18), 0.45, 0.36,
        boxstyle="round,pad=0.03", facecolor="#f3e8ff", edgecolor="black", lw=1.2
    )
    ax.add_patch(shift_box)
    ax.text(4.475, y_sum, ">> 2\n(÷ 4)", ha="center", va="center", fontsize=8, fontweight="bold")
    ax.annotate("", xy=(4.95, y_sum), xytext=(4.7, y_sum), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.text(5.1, y_sum, "y[n]\n(Smooth Out)", ha="center", va="center", fontsize=9, fontweight="bold", color="tab:orange")


# =========================================================================
# TEST A: Hand-Calculated Constant 100 + (±20 Zig-Zag Noise)
# =========================================================================
flat_inputs = [120, 80, 120, 80, 120, 80, 120, 80, 120, 80]
flat_outputs, flat_taps = run_amaranth_sim(flat_inputs)
clocks_a = list(range(1, len(flat_inputs) + 1))

print("Clock | Input | Memory [tap0, tap1, tap2] | Output (Sum >> 2)")
print("-" * 62)
for clk, inp, (t0, t1, t2), out in zip(clocks_a, flat_inputs, flat_taps, flat_outputs):
    print(f"  {clk:2d}  |  {inp:3d}  |     [{t0:3d}, {t1:3d}, {t2:3d}]     |        {out:3d}")

# =========================================================================
# TEST B: Curved Sine Wave + (±20 High-Frequency Noise)
# =========================================================================
num_samples = 60
n = np.arange(num_samples)
clean_wave = 100 + 60 * np.sin(2 * np.pi * n / 30.0)   # Smooth slow sine wave
zigzag_noise = 20 * ((-1) ** n)                        # +20, -20, +20, -20...
noisy_wave = np.round(clean_wave + zigzag_noise).astype(int)

smooth_wave_out, _ = run_amaranth_sim(noisy_wave)

# =========================================================================
# GENERATE 3-PANEL VISUAL PNG
# =========================================================================
fig, (ax_diag, ax_flat, ax_wave) = plt.subplots(
    3, 1, figsize=(10, 10), gridspec_kw={"height_ratios": [1, 1.05, 1.25]}
)

# Panel 1: Hardware Block Diagram
draw_3tap_diagram(ax_diag)

# Panel 2: Constant 100 + ±20 Noise
ax_flat.axhline(100, color="green", linestyle="--", linewidth=1.2, alpha=0.7, label="Target Clean Level (100)")
ax_flat.plot(clocks_a, flat_inputs, marker="o", color="tab:blue", alpha=0.65, label="Noisy Input (100 ± 20 zig-zag)")
ax_flat.plot(clocks_a, flat_outputs, marker="s", linewidth=2.4, color="tab:orange", label="Filtered Output (Flattens to 100)")
ax_flat.axvspan(1, 3.8, color="gray", alpha=0.12)
ax_flat.text(2.4, 25, "Warm-Up\n(3 cycles)", ha="center", fontsize=8.5, color="dimgray", style="italic")
ax_flat.set_title("2. Hand-Calculated Example: Steady 100 with ±20 Noise", fontweight="bold")
ax_flat.set_xlabel("Clock Cycle")
ax_flat.set_ylabel("Amplitude")
ax_flat.set_xticks(clocks_a)
ax_flat.set_ylim(0, 140)
ax_flat.grid(True, linestyle=":", alpha=0.7)
ax_flat.legend(loc="lower right")

# Panel 3: Curved Sine Wave + ±20 Noise -> Smooth Output Wave
ax_wave.plot(n, noisy_wave, marker="o", markersize=3.5, color="tab:blue", alpha=0.55, label="Noisy Input Wave (Sine wave + ±20 zig-zag)")
ax_wave.plot(n, smooth_wave_out, linewidth=2.6, color="tab:orange", label="Smooth Output Wave (Noise erased, curve preserved!)")
ax_wave.axvspan(0, 3, color="gray", alpha=0.12)
ax_wave.text(1.5, 25, "Warm-up", ha="center", fontsize=8, color="dimgray", style="italic")
ax_wave.set_title("3. Live Wave Demo: Jagged Noisy Sine Wave Turning into a Smooth Wave", fontweight="bold")
ax_wave.set_xlabel("Sample / Clock Cycle")
ax_wave.set_ylabel("Amplitude")
ax_wave.set_ylim(0, 195)
ax_wave.grid(True, linestyle=":", alpha=0.7)
ax_wave.legend(loc="upper right")

plt.tight_layout()
plt.savefig("mini_fir_result.png", dpi=150)
print("\nSaved 3-panel visual plot to 'mini_fir_result.png'!")
