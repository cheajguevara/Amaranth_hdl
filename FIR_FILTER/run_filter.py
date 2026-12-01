import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import firwin

from amaranth import *
from amaranth.sim import Simulator


class FIRFilter(Elaboratable):
    def __init__(self, coeffs, input_width=12, coeff_width=12):
        scale = (1 << (coeff_width - 1)) - 1
        self.coeffs = [int(round(c * scale)) for c in coeffs]
        self.num_taps = len(self.coeffs)

        self.input_width = input_width
        self.coeff_width = coeff_width
        self.output_width = input_width + coeff_width + (self.num_taps - 1).bit_length()

        self.data_in = Signal(signed(input_width))
        self.valid_in = Signal()
        self.data_out = Signal(signed(self.output_width))
        self.valid_out = Signal()

    def elaborate(self, platform):
        m = Module()

        taps = [
            Signal(signed(self.input_width), name=f"tap_{i}")
            for i in range(self.num_taps)
        ]

        with m.If(self.valid_in):
            m.d.sync += taps[0].eq(self.data_in)
            for i in range(1, self.num_taps):
                m.d.sync += taps[i].eq(taps[i - 1])

        products = [taps[i] * self.coeffs[i] for i in range(self.num_taps)]
        m.d.sync += [
            self.data_out.eq(sum(products)),
            self.valid_out.eq(self.valid_in),
        ]

        return m


def draw_fir_block_diagram(ax, coeffs):
    """Draws a Direct-Form FIR block diagram matching the exact filter coefficients."""
    ax.set_xlim(-0.8, 6.6)
    ax.set_ylim(-0.35, 3.6)
    ax.axis("off")
    ax.set_title(
        "Hardware Architecture: Direct-Form 15-Tap FIR Filter (Weighted Moving Average)",
        fontsize=11,
        fontweight="bold",
        pad=8,
    )

    cols = [
        {"idx": 0, "x": 0.6, "label": "b0", "val": coeffs[0]},
        {"idx": 1, "x": 1.8, "label": "b1", "val": coeffs[1]},
        {"idx": 2, "x": 3.0, "label": "b2", "val": coeffs[2]},
        {"idx": 3, "x": 4.2, "label": "b3", "val": coeffs[3]},
        {"idx": 14, "x": 5.7, "label": "b14", "val": coeffs[-1]},
    ]

    y_top = 2.9   # Delay line (z^-1)
    y_mul = 1.65  # Multipliers (X)
    y_sum = 0.5   # Adders (Sigma)

    # Input x[n] entry arrow
    ax.text(-0.65, y_top, "x[n]\n(Noisy In)", va="center", ha="center", fontweight="bold", fontsize=9, color="tab:blue")
    ax.annotate("", xy=(cols[0]["x"], y_top), xytext=(-0.25, y_top), arrowprops=dict(arrowstyle="->", lw=1.5))

    for i, col in enumerate(cols):
        x = col["x"]

        # 1. Top Delay Line (z^-1 blocks between tap columns)
        if i > 0:
            prev_x = cols[i - 1]["x"]
            if col["idx"] == 14:
                ax.text(4.65, y_top, "...", fontsize=14, ha="center", va="center", fontweight="bold")
                z_x = 5.15
                ax.annotate("", xy=(z_x - 0.25, y_top), xytext=(4.85, y_top), arrowprops=dict(arrowstyle="->", lw=1.5))
            else:
                z_x = (prev_x + x) / 2
                ax.annotate("", xy=(z_x - 0.25, y_top), xytext=(prev_x, y_top), arrowprops=dict(arrowstyle="->", lw=1.5))

            rect = patches.FancyBboxPatch(
                (z_x - 0.25, y_top - 0.22), 0.5, 0.44,
                boxstyle="round,pad=0.03", facecolor="#e8f1fa", edgecolor="black", lw=1.3
            )
            ax.add_patch(rect)
            ax.text(z_x, y_top, r"$z^{-1}$", ha="center", va="center", fontsize=10, fontweight="bold")
            ax.annotate("", xy=(x, y_top), xytext=(z_x + 0.25, y_top), arrowprops=dict(arrowstyle="->", lw=1.5))

        # Tap node dot & vertical line down to multiplier
        ax.plot(x, y_top, "ko", markersize=4)
        ax.annotate("", xy=(x, y_mul + 0.22), xytext=(x, y_top), arrowprops=dict(arrowstyle="->", lw=1.3))

        # 2. Multiplier circle (X) + Coefficient label
        mul_circle = patches.Circle((x, y_mul), 0.2, facecolor="#fff5e6", edgecolor="black", lw=1.3)
        ax.add_patch(mul_circle)
        ax.text(x, y_mul, r"$\times$", ha="center", va="center", fontsize=11, fontweight="bold")

        ax.text(x - 0.52, y_mul, f"{col['label']}={col['val']}", ha="center", va="center", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.15", facecolor="#fffdf5", edgecolor="gray", lw=0.7))
        ax.annotate("", xy=(x - 0.2, y_mul), xytext=(x - 0.33, y_mul), arrowprops=dict(arrowstyle="->", lw=1.2))

        # 3. Bottom Adder Chain (Sigma)
        if i == 0:
            ax.plot([x, x], [y_mul - 0.2, y_sum], "k-", lw=1.3)
            ax.annotate("", xy=(cols[1]["x"] - 0.2, y_sum), xytext=(x, y_sum), arrowprops=dict(arrowstyle="->", lw=1.3))
        else:
            sum_circle = patches.Circle((x, y_sum), 0.2, facecolor="#eafaf1", edgecolor="black", lw=1.3)
            ax.add_patch(sum_circle)
            ax.text(x, y_sum, r"$\Sigma$", ha="center", va="center", fontsize=11, fontweight="bold")
            ax.annotate("", xy=(x, y_sum + 0.2), xytext=(x, y_mul - 0.2), arrowprops=dict(arrowstyle="->", lw=1.3))

            if col["idx"] == 14:
                ax.text(4.65, y_sum, "...", fontsize=14, ha="center", va="center", fontweight="bold")
                ax.annotate("", xy=(x - 0.2, y_sum), xytext=(4.85, y_sum), arrowprops=dict(arrowstyle="->", lw=1.3))
            elif i > 1:
                prev_x = cols[i - 1]["x"]
                ax.annotate("", xy=(x - 0.2, y_sum), xytext=(prev_x + 0.2, y_sum), arrowprops=dict(arrowstyle="->", lw=1.3))

            if i == 1:
                ax.annotate("", xy=(cols[2]["x"] - 0.2, y_sum), xytext=(x + 0.2, y_sum), arrowprops=dict(arrowstyle="->", lw=1.3))
            elif i == 2:
                ax.annotate("", xy=(cols[3]["x"] - 0.2, y_sum), xytext=(x + 0.2, y_sum), arrowprops=dict(arrowstyle="->", lw=1.3))
            elif i == 3:
                ax.annotate("", xy=(4.45, y_sum), xytext=(x + 0.2, y_sum), arrowprops=dict(arrowstyle="->", lw=1.3))

    # Final Output y[n]
    last_x = cols[-1]["x"]
    ax.annotate("", xy=(6.25, y_sum), xytext=(last_x + 0.2, y_sum), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.text(6.48, y_sum, "y[n]\n(Clean Out)", va="center", ha="center", fontweight="bold", fontsize=9, color="tab:orange")

    # Explanation callout box
    ax.text(
        3.0, -0.18,
        f"Center peak weight b7 = {coeffs[7]} (highest) | Edge weights b0, b14 = {coeffs[0]} (lowest) -> Smooths rapid jitter while preserving slow 30 Hz waves",
        ha="center", va="center", fontsize=8.5, style="italic",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#f4f4f4", edgecolor="lightgray")
    )


# --- 1. Design Filter Coefficients ---
sample_rate = 1000.0
cutoff_hz = 100.0
num_taps = 15
float_coeffs = firwin(num_taps, cutoff_hz, fs=sample_rate)

dut = FIRFilter(float_coeffs, input_width=12, coeff_width=12)

# --- 2. Generate Input Signal ---
duration = 0.25
t = np.arange(0, duration, 1 / sample_rate)
clean_signal = 0.6 * np.sin(2 * np.pi * 30 * t)
noise = 0.35 * np.sin(2 * np.pi * 250 * t)
noisy_signal = clean_signal + noise

input_samples = np.round(noisy_signal * 2047).astype(int)
output_samples = []


# --- 3. Simulate in Amaranth ---
async def testbench(ctx):
    for sample in input_samples:
        ctx.set(dut.data_in, int(sample))
        ctx.set(dut.valid_in, 1)
        await ctx.tick()
        raw_out = ctx.get(dut.data_out)
        output_samples.append(raw_out >> (dut.coeff_width - 1))


sim = Simulator(dut)
sim.add_clock(1e-6)
sim.add_testbench(testbench)
sim.run()

# --- 4. Generate Combined 3-Panel Visual Report ---
output_samples = np.array(output_samples)

fig = plt.figure(figsize=(11, 10))
gs = fig.add_gridspec(3, 1, height_ratios=[1.15, 1, 1])

# Panel 1: Hardware Block Diagram
ax_diag = fig.add_subplot(gs[0])
draw_fir_block_diagram(ax_diag, dut.coeffs)

# Panel 2: Time Domain
ax1 = fig.add_subplot(gs[1])
ax1.plot(t, input_samples, label="Input x[n] (30 Hz signal + 250 Hz noise)", alpha=0.55, color="tab:blue")
ax1.plot(t, output_samples, label="Output y[n] (Smooth 30 Hz signal)", linewidth=2.2, color="tab:orange")
ax1.set_title("Time Domain: Jagged Noisy Wave vs. Smooth Filtered Output", fontweight="bold")
ax1.set_xlabel("Time (seconds)")
ax1.set_ylabel("Amplitude (12-bit int)")
ax1.legend(loc="upper right")
ax1.grid(True)

# Panel 3: Frequency Domain (FFT)
ax2 = fig.add_subplot(gs[2])
freqs = np.fft.rfftfreq(len(input_samples), d=1 / sample_rate)
fft_in = np.abs(np.fft.rfft(input_samples)) / len(input_samples)
fft_out = np.abs(np.fft.rfft(output_samples)) / len(output_samples)

ax2.plot(freqs, fft_in, label="Input Spectrum (Spikes at 30 Hz & 250 Hz)", alpha=0.65, color="tab:blue")
ax2.plot(freqs, fft_out, label="Output Spectrum (250 Hz spike erased!)", linewidth=2.2, color="tab:orange")
ax2.set_title("Frequency Domain (FFT): Proof that 250 Hz Noise is Blocked", fontweight="bold")
ax2.set_xlabel("Frequency (Hz)")
ax2.set_ylabel("Magnitude")
ax2.legend(loc="upper right")
ax2.grid(True)

plt.tight_layout()
plt.savefig("filter_result.png", dpi=150)
print("Saved 3-panel visual report to 'filter_result.png'!")
