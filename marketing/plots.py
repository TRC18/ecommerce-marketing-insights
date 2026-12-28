"""Visual summaries for aggregate monthly results."""
import matplotlib.pyplot as plt


def plot_monthly(kpis, destination, subtitle="Local input data"):
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True, constrained_layout=True)
    months = kpis.index.astype(str)
    axes[0].plot(months, kpis["revenue"], color="#176b87", marker="o")
    axes[0].set_ylabel("Revenue")
    axes[1].bar(months, kpis["marketing_spend"], color="#d97732")
    axes[1].set_ylabel("Marketing spend")
    axes[1].tick_params(axis="x", rotation=45)
    for ax in axes:
        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)
    fig.suptitle("Monthly revenue and marketing spend · " + subtitle)
    fig.savefig(destination, bbox_inches="tight")
    plt.close(fig)
