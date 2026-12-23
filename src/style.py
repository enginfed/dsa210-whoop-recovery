"""Shared plotting style so every figure in the project looks the same."""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
# WHOOP recovery zones (status colours, only used for the zones)
GREEN_ZONE, YELLOW_ZONE, RED_ZONE = "#008a17", "#f2a600", "#ec4647"
DIVERGING = LinearSegmentedColormap.from_list("div", ["#ec4647", "#ededed", "#257de0"])


def setup():
    mpl.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight",
        "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.labelcolor": TEXT2,
        "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "xtick.color": TEXT2, "ytick.color": TEXT2, "text.color": TEXT,
        "axes.prop_cycle": mpl.cycler(color=[BLUE, ORANGE, AQUA]),
        "lines.linewidth": 2, "legend.frameon": False,
    })


def save(fig, name):
    fig.savefig(f"../figures/{name}.png")
    plt.show()
