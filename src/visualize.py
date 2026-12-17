# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only

import pathlib as pl
import matplotlib.pyplot as plt
import pandas as pd


PROCESSED_DIR = pl.Path("datasets/processed/")
if not PROCESSED_DIR.exists():
    raise FileNotFoundError(PROCESSED_DIR)


def plot_aggregates(tables: dict[str, pd.DataFrame]):
    total = (
        len(tables["mmo_rpgs"])
        + len(tables["sp_coop_both"])
        + len(tables["sp_only"])
    )
    category_counts = {
        "MMO + RPG": len(tables["mmo_rpgs"]),
        "Co-op + SP": len(tables["sp_coop_both"]),
        "SP only": len(tables["sp_only"]),
        "Others": len(tables["rpgs"]) - total,
    }
    category_mean_owners = {
        "MMO + RPG": tables["mmo_rpgs"]["estimated_owners"].mean(),
        "Co-op + SP": tables["sp_coop_both"]["estimated_owners"].mean(),
        "SP only": tables["sp_only"]["estimated_owners"].mean(),
        "Others": tables["excluded"]["estimated_owners"].mean(),
    }
    category_median_owners = {
        "MMO + RPG": tables["mmo_rpgs"]["estimated_owners"].median(),
        "Co-op + SP": tables["sp_coop_both"]["estimated_owners"].median(),
        "SP only": tables["sp_only"]["estimated_owners"].median(),
        "Others": tables["excluded"]["estimated_owners"].median(),
    }

    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 6))
    ax1.pie(
        category_counts.values(),
        labels=[
            f"{label} ({count})"
            for label, count in category_counts.items()
        ],
        autopct="%1.1f%%",
        startangle=90,
    )
    ax1.set_title("RPG game counts by category")
    ax1.axis("equal")
    
    ax2.bar(
        category_mean_owners.keys(),
        height=category_mean_owners.values(),
    )
    ax2.set_title("Mean estimated owners by category")
    ax2.set_ylabel("Estimated owners")
    ax2.tick_params(axis="x", rotation=30)
    
    ax3.bar(
        category_median_owners.keys(),
        height=category_median_owners.values(),
    )
    ax3.set_title("Median estimated owners by category")
    ax3.set_ylabel("Estimated owners")
    ax3.tick_params(axis='x', rotation=30)
    
    fig.tight_layout()
    return fig


def plot_distributions(tables: dict[str, pd.DataFrame]):
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 10))

    axes = (ax1, ax2, ax3, ax4)
    table_names = ("mmo_rpgs", "sp_coop_both", "sp_only", "excluded")
    titles = ("MMO + RPG", "Co-op + SP", "SP only", "Others")

    for ax, table_name, title in zip(axes, table_names, titles):
        counts = (
            tables[table_name]["estimated_owners"]
            .value_counts()
            .sort_index()
        )
        positions = range(len(counts))
        median = tables[table_name]["estimated_owners"].median()
        median_position = min(
            positions,
            key=lambda position: abs(counts.index[position] - median),
        )
        bars = ax.bar(
            positions,
            counts,
            width=0.7,
        )
        ax.axvline(
            median_position,
            color="red",
            linestyle="--",
            linewidth=1.5,
            label=f"Median: {median:,.0f}",
        )

        labels = [f"{int(value):,}" for value in counts.index]
        ax.set_xticks(list(positions), labels, rotation=35, ha="right")
        for bar, count in zip(bars, counts):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                f"{int(count):,}",
                ha="center",
                va="bottom",
                fontsize=8,
            )

        ax.set_title(title)
        ax.set_xlabel("Estimated owners bucket")
        ax.set_ylabel("Count")
        ax.legend()

    fig.tight_layout()
    return fig


def load_tables() -> dict[str, pd.DataFrame]:
    df_mmo_rpg = pd.read_json(PROCESSED_DIR / "rpgs_mmo.json")
    df_sp_coop_both = pd.read_json(PROCESSED_DIR / "rpgs_sp_coop_both.json")
    df_sp_only = pd.read_json(PROCESSED_DIR / "rpgs_sp_only.json")
    df_rpgs_excluded = pd.read_json(PROCESSED_DIR / "rpgs_excluded.json")
    return {
        "mmo_rpgs": df_mmo_rpg,
        "sp_coop_both": df_sp_coop_both,
        "sp_only": df_sp_only,
        "excluded": df_rpgs_excluded,
        "rpgs": pd.concat([df_mmo_rpg, df_sp_coop_both, df_sp_only, df_rpgs_excluded])
    }


def main():
    print("Loading tables...")
    tables = load_tables()
    
    print(f"Loaded total {len(tables['rpgs'])} entries. Plotting data.")
    
    plot_aggregates(tables)
    plot_distributions(tables)
    plt.show()


if __name__ == "__main__":
    main()
