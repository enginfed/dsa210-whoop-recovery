"""Plot settings used in all notebooks."""
import matplotlib as mpl
import matplotlib.pyplot as plt

BLUE = "#4a74a8"      # main colour
ORANGE = "#8c8c8c"    # second group (grey)
AQUA = "#4a74a8"
TEXT2 = "#444444"
GREEN_ZONE = YELLOW_ZONE = RED_ZONE = "#999999"
DIVERGING = "Greys"


def setup():
    plt.style.use("default")
    mpl.rcParams.update({"figure.dpi": 100, "savefig.dpi": 130, "savefig.bbox": "tight", "font.size": 10})


def save(fig, name):
    fig.savefig(f"../figures/{name}.png")
    plt.show()
