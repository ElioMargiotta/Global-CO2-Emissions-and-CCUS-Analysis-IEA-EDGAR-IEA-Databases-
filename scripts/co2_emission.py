"""
CO2 Emissions Analysis — Breakdown by Sector & Growth Rates
Plots follow academic paper requirements: LaTeX legends, no grid.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams.update({
    "text.usetex": True,
    "font.family": "serif",
    "font.serif": ["Computer Modern Roman"],
    "axes.labelsize": 11,
    "font.size": 11,
    "legend.fontsize": 9,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
})

# ── Load data ────────────────────────────────────────────────────────────────
DATA_PATH = "data/processed/Edgar.csv"
df = pd.read_csv(DATA_PATH)

# Year columns are strings; convert to numeric
year_cols = [c for c in df.columns if c.isdigit()]
df[year_cols] = df[year_cols].apply(pd.to_numeric, errors="coerce")

# Drop header-row artefact if present
df = df[df["Sector"] != "Sector"]

# ── 1) Global CO2 by sector (aggregate over all countries) ───────────────────
sector_totals = df.groupby("Sector")[year_cols].sum()

# Latest year available
latest_year = year_cols[-1]  # "2024"

# ── Figure 1: Sector breakdown (bar chart) for the latest year ───────────────
fig1, ax1 = plt.subplots(figsize=(7, 4.2))
sectors_sorted = sector_totals[latest_year].sort_values(ascending=True)
colors = plt.cm.Set2(np.linspace(0, 1, len(sectors_sorted)))
bars = ax1.barh(
    [r"$\mathrm{" + s.replace(" ", r"\ ") + r"}$" for s in sectors_sorted.index],
    sectors_sorted.values,
    color=colors,
    edgecolor="black",
    linewidth=0.4,
)
ax1.set_xlabel(r"CO$_2$ emissions (Mt)")
ax1.set_title(r"Global CO$_2$ emissions by sector (" + latest_year + r")")
ax1.grid(False)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
fig1.tight_layout()
fig1.savefig("plots/co2_emissions/sector_breakdown_bar.pdf", bbox_inches="tight")
fig1.savefig("plots/co2_emissions/sector_breakdown_bar.png", dpi=300, bbox_inches="tight")
print("[✓] Saved sector_breakdown_bar.pdf/.png")

# ── Figure 2: Sector breakdown (pie chart) for the latest year ───────────────
fig2, ax2 = plt.subplots(figsize=(7, 5.5))
sector_names_pie = list(sectors_sorted.index)
labels_pie = [r"$\mathrm{" + s.replace(" ", r"\ ") + r"}$" for s in sector_names_pie]

total = sectors_sorted.values.sum()
share_pct = sectors_sorted.values / total * 100

# Small slices: hide inline %, show % only in legend
small_threshold = 5.0  # percent
is_small = [s < small_threshold for s in share_pct]

def make_autopct(shares, small_flags):
    idx = [0]  # mutable counter
    def autopct_func(pct):
        i = idx[0]
        idx[0] += 1
        if small_flags[i]:
            return ""  # too small → percentage only in legend
        return r"%.1f\%%" % pct
    return autopct_func

# No explode to keep everything within the circle
wedges, texts, autotexts = ax2.pie(
    sectors_sorted.values,
    labels=None,
    autopct=make_autopct(share_pct, is_small),
    colors=colors,
    startangle=140,
    pctdistance=0.75,
    wedgeprops={"edgecolor": "black", "linewidth": 0.4},
)
for t in autotexts:
    t.set_fontsize(8)

# Legend: sector name only for large slices, sector name + % for small slices
legend_labels = []
for i in range(len(sector_names_pie)):
    if is_small[i]:
        legend_labels.append(r"%s (%.1f\%%)" % (labels_pie[i], share_pct[i]))
    else:
        legend_labels.append(labels_pie[i])

ax2.legend(
    wedges, legend_labels,
    loc="center left", bbox_to_anchor=(1.0, 0.5),
    frameon=False, fontsize=8,
)
ax2.set_title(r"Share of global CO$_2$ emissions by sector (" + latest_year + r")")
fig2.tight_layout()
fig2.savefig("plots/co2_emissions/sector_breakdown_pie.pdf", bbox_inches="tight")
fig2.savefig("plots/co2_emissions/sector_breakdown_pie.png", dpi=300, bbox_inches="tight")
print("[✓] Saved sector_breakdown_pie.pdf/.png")

# ── Figure 3: Temporal evolution by sector ───────────────────────────────────
fig3, ax3 = plt.subplots(figsize=(8, 4.5))
years_int = [int(y) for y in year_cols]
cmap_lines = plt.cm.tab10
for i, sector in enumerate(sector_totals.index):
    ax3.plot(
        years_int,
        sector_totals.loc[sector, year_cols].values,
        label=r"$\mathrm{" + sector.replace(" ", r"\ ") + r"}$",
        linewidth=1.3,
        color=cmap_lines(i / len(sector_totals)),
    )
ax3.set_xlabel(r"Year")
ax3.set_ylabel(r"CO$_2$ emissions (Mt)")
ax3.set_title(r"Global CO$_2$ emissions by sector (1970--2024)")
ax3.legend(loc="upper left", frameon=False, ncol=2)
ax3.grid(False)
ax3.spines["top"].set_visible(False)
ax3.spines["right"].set_visible(False)
fig3.tight_layout()
fig3.savefig("plots/co2_emissions/sector_evolution.pdf", bbox_inches="tight")
fig3.savefig("plots/co2_emissions/sector_evolution.png", dpi=300, bbox_inches="tight")
print("[✓] Saved sector_evolution.pdf/.png")

# ── 2) Growth rates by sector for selected periods ──────────────────────────
periods = {
    "1970--1990": ("1970", "1990"),
    "1990--2010": ("1990", "2010"),
    "2010--2020": ("2010", "2020"),
    "2020--2024": ("2020", "2024"),
}

growth_data = {}
for label, (y_start, y_end) in periods.items():
    start_vals = sector_totals[y_start]
    end_vals = sector_totals[y_end]
    n_years = int(y_end) - int(y_start)
    # Total percentage growth
    total_growth = ((end_vals - start_vals) / start_vals) * 100
    # Compound annual growth rate (CAGR)
    cagr = ((end_vals / start_vals) ** (1 / n_years) - 1) * 100
    growth_data[label] = {
        "total_pct": total_growth,
        "cagr_pct": cagr,
    }

# Print summary table
print("\n" + "=" * 80)
print("CO2 Emission Growth by Sector")
print("=" * 80)
for label, data in growth_data.items():
    print(f"\n── {label} ──")
    print(f"{'Sector':<25s} {'Total growth (%)':<20s} {'CAGR (%/yr)':<15s}")
    print("-" * 60)
    for sector in sector_totals.index:
        tg = data["total_pct"].get(sector, np.nan)
        ca = data["cagr_pct"].get(sector, np.nan)
        print(f"{sector:<25s} {tg:>+14.1f}      {ca:>+8.2f}")

# ── Figure 4: Grouped bar chart — Total growth (%) by period & sector ───────
fig4, ax4 = plt.subplots(figsize=(10, 5))
sector_names = list(sector_totals.index)
n_sectors = len(sector_names)
n_periods = len(periods)
bar_width = 0.18
x = np.arange(n_sectors)

period_colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]
for i, (label, data) in enumerate(growth_data.items()):
    vals = [data["total_pct"].get(s, 0) for s in sector_names]
    ax4.bar(
        x + i * bar_width,
        vals,
        bar_width,
        label=r"$" + label + r"$",
        color=period_colors[i],
        edgecolor="black",
        linewidth=0.3,
    )

ax4.set_xticks(x + bar_width * (n_periods - 1) / 2)
ax4.set_xticklabels(
    [r"$\mathrm{" + s.replace(" ", r"\ ") + r"}$" for s in sector_names],
    rotation=30,
    ha="right",
)
ax4.set_ylabel(r"Total growth (\%)")
ax4.set_title(r"CO$_2$ emission growth by sector and period")
ax4.legend(frameon=False)
ax4.grid(False)
ax4.spines["top"].set_visible(False)
ax4.spines["right"].set_visible(False)
ax4.axhline(0, color="black", linewidth=0.5)
fig4.tight_layout()
fig4.savefig("plots/co2_emissions/sector_growth_total.pdf", bbox_inches="tight")
fig4.savefig("plots/co2_emissions/sector_growth_total.png", dpi=300, bbox_inches="tight")
print("\n[✓] Saved sector_growth_total.pdf/.png")

# ── Figure 5: Grouped bar chart — CAGR (%/yr) by period & sector ────────────
fig5, ax5 = plt.subplots(figsize=(10, 5))
for i, (label, data) in enumerate(growth_data.items()):
    vals = [data["cagr_pct"].get(s, 0) for s in sector_names]
    ax5.bar(
        x + i * bar_width,
        vals,
        bar_width,
        label=r"$" + label + r"$",
        color=period_colors[i],
        edgecolor="black",
        linewidth=0.3,
    )

ax5.set_xticks(x + bar_width * (n_periods - 1) / 2)
ax5.set_xticklabels(
    [r"$\mathrm{" + s.replace(" ", r"\ ") + r"}$" for s in sector_names],
    rotation=30,
    ha="right",
)
ax5.set_ylabel(r"CAGR (\%/yr)")
ax5.set_title(r"CO$_2$ emission CAGR by sector and period")
ax5.legend(frameon=False)
ax5.grid(False)
ax5.spines["top"].set_visible(False)
ax5.spines["right"].set_visible(False)
ax5.axhline(0, color="black", linewidth=0.5)
fig5.tight_layout()
fig5.savefig("plots/co2_emissions/sector_growth_cagr.pdf", bbox_inches="tight")
fig5.savefig("plots/co2_emissions/sector_growth_cagr.png", dpi=300, bbox_inches="tight")
print("[✓] Saved sector_growth_cagr.pdf/.png")

# ── Figure 6: Total global CO2 emissions (Gt) over time ─────────────────────
total_global = sector_totals[year_cols].sum(axis=0)  # sum across all sectors
total_global_gt = total_global / 1000.0  # Mt → Gt

fig6, ax6 = plt.subplots(figsize=(8, 4.5))
ax6.plot(years_int, total_global_gt.values, color="black", linewidth=1.5)
ax6.fill_between(years_int, total_global_gt.values, alpha=0.15, color="black")
ax6.set_xlabel(r"Year")
ax6.set_ylabel(r"CO$_2$ emissions (Gt/yr)")
ax6.set_title(r"Total global fossil CO$_2$ emissions (1970--2024)")
ax6.grid(False)
ax6.spines["top"].set_visible(False)
ax6.spines["right"].set_visible(False)
fig6.tight_layout()
fig6.savefig("plots/co2_emissions/total_co2_emissions.pdf", bbox_inches="tight")
fig6.savefig("plots/co2_emissions/total_co2_emissions.png", dpi=300, bbox_inches="tight")
print("[✓] Saved total_co2_emissions.pdf/.png")

# ── Figure 7: Overall growth by period ───────────────────────────────────────
overall_growth = {}
for label, (y_start, y_end) in periods.items():
    v_start = total_global[y_start]
    v_end = total_global[y_end]
    n = int(y_end) - int(y_start)
    overall_growth[label] = {
        "total_pct": (v_end - v_start) / v_start * 100,
        "cagr_pct": ((v_end / v_start) ** (1 / n) - 1) * 100,
    }

print("\n── Overall CO2 growth ──")
print(f"{'Period':<20s} {'Total growth (%)':<20s} {'CAGR (%/yr)':<15s}")
print("-" * 55)
for label, d in overall_growth.items():
    print(f"{label:<20s} {d['total_pct']:>+14.1f}      {d['cagr_pct']:>+8.2f}")

fig7, (ax7a, ax7b) = plt.subplots(1, 2, figsize=(10, 4.5))

period_labels = list(overall_growth.keys())
total_pcts = [overall_growth[p]["total_pct"] for p in period_labels]
cagr_pcts = [overall_growth[p]["cagr_pct"] for p in period_labels]
x7 = np.arange(len(period_labels))

# Left: total growth %
bar_colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]
bars7a = ax7a.bar(x7, total_pcts, color=bar_colors, edgecolor="black", linewidth=0.4)
ax7a.set_xticks(x7)
ax7a.set_xticklabels([r"$" + p + r"$" for p in period_labels], rotation=20, ha="right")
ax7a.set_ylabel(r"Total growth (\%)")
ax7a.set_title(r"Overall CO$_2$ growth by period")
ax7a.grid(False)
ax7a.spines["top"].set_visible(False)
ax7a.spines["right"].set_visible(False)
ax7a.axhline(0, color="black", linewidth=0.5)
# Value labels on bars
for bar, val in zip(bars7a, total_pcts):
    ax7a.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
              r"$%+.1f\%%$" % val, ha="center", va="bottom", fontsize=8)

# Right: CAGR %/yr
bars7b = ax7b.bar(x7, cagr_pcts, color=bar_colors, edgecolor="black", linewidth=0.4)
ax7b.set_xticks(x7)
ax7b.set_xticklabels([r"$" + p + r"$" for p in period_labels], rotation=20, ha="right")
ax7b.set_ylabel(r"CAGR (\%/yr)")
ax7b.set_title(r"Overall CO$_2$ CAGR by period")
ax7b.grid(False)
ax7b.spines["top"].set_visible(False)
ax7b.spines["right"].set_visible(False)
ax7b.axhline(0, color="black", linewidth=0.5)
for bar, val in zip(bars7b, cagr_pcts):
    ax7b.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05,
              r"$%+.2f\%%$" % val, ha="center", va="bottom", fontsize=8)

fig7.tight_layout()
fig7.savefig("plots/co2_emissions/overall_growth.pdf", bbox_inches="tight")
fig7.savefig("plots/co2_emissions/overall_growth.png", dpi=300, bbox_inches="tight")
print("[✓] Saved overall_growth.pdf/.png")

