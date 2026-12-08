"""Recreate Figure 1 as bust_probability.pdf. Requires Matplotlib.

Run sensitivity_analysis.py first to generate the plotted data.
"""
import csv

from sensitivity_analysis import GRID_FILE


def main():
    if not GRID_FILE.exists():
        raise SystemExit("Run python sensitivity_analysis.py to create the grid first.")

    try:
        import matplotlib.pyplot as plt
    except ImportError:
        raise SystemExit("Install Matplotlib with python -m pip install matplotlib.") from None

    with GRID_FILE.open(newline="", encoding="utf-8") as source:
        samples = list(csv.DictReader(source))
    p = [float(row["p"]) for row in samples]
    adaptive = [100 * float(row["adaptive"]) for row in samples]
    fixed = [100 * float(row["fixed"]) for row in samples]
    difference = [100 * float(row["advantage"]) for row in samples]

    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(5.1, 4.6), sharex=True)
    top.plot(p, adaptive, color="#193e5b", linewidth=1.8, label="Adaptive")
    top.plot(p, fixed, color="#a14b16", linestyle="--", linewidth=1.5,
             label="Best fixed threshold")
    top.set(ylabel="Win probability (%)", ylim=(-2, 104), yticks=[0, 25, 50, 75, 100])
    top.legend(loc="upper right", frameon=False, fontsize=9)

    bottom.plot(p, difference, color="#193e5b", linewidth=1.8)
    peak_index = max(range(len(p)), key=difference.__getitem__)
    peak_p = p[peak_index]
    peak_gap = difference[peak_index]
    bottom.scatter(peak_p, peak_gap, color="#a14b16", s=19, zorder=5)
    bottom.annotate(rf"{peak_gap:.2f} pp at $p \approx {peak_p:.3f}$",
                    (peak_p, peak_gap), xytext=(0.41, 3.20), va="center", fontsize=9,
                    arrowprops={"arrowstyle": "-", "color": "#637384", "linewidth": 0.8})
    bottom.set(xlabel="Bust probability $p$", ylabel="Advantage (pp)",
               xlim=(0, 1), ylim=(-0.08, 3.63), yticks=[0, 1, 2, 3])
    for axis in (top, bottom):
        axis.axvline(1 / 6, linestyle=":", color="#637384", linewidth=1, zorder=0)
        axis.grid(axis="y", alpha=0.19)
    fig.tight_layout(h_pad=0.95, pad=0.6)
    output = GRID_FILE.with_name("bust_probability.pdf")
    fig.savefig(output)
    plt.close(fig)
    print("Figure 1 written to", output)


if __name__ == "__main__":
    main()
