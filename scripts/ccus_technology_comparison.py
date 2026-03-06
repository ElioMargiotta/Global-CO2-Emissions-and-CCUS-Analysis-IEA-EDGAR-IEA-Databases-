"""
CCUS Technology Comparison — IEA Clean Energy Demonstration Projects Database
Source: https://www.iea.org/data-and-statistics/data-tools/
       clean-energy-demonstration-projects-database?subsector=CCUS
Data extracted: 2025 (72 projects)

Plots follow academic paper requirements: LaTeX legends, no grid.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
import matplotlib.ticker as mticker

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
DATA_PATH = "/Users/eliomargiotta/Documents/Master Project/sources/introduction/code/data/processed/IEA_new_project.csv"
df = pd.read_csv(DATA_PATH)

# Robust numeric conversion
df["Capacity_ktCO2_yr"] = pd.to_numeric(df["Capacity_ktCO2_yr"], errors="coerce")
df["Public_Funding_MUSD"] = pd.to_numeric(df["Public_Funding_MUSD"], errors="coerce")
df["Total_Investment_MUSD"] = pd.to_numeric(df["Total_Investment_MUSD"], errors="coerce")

# Short capture-technology names (no newlines — LaTeX handles wrapping)
tech_rename = {
    "Chemical absorption (full capture rates)": "Chem. abs. (full)",
    "Chemical absorption (partial capture rates)": "Chem. abs. (partial)",
    "Chemical absorption (high value chemicals)": "Chem. abs. (HVC)",
    "Chemical absorption (blast furnace)": "Chem. abs. (BF)",
    "Cryogenic capture": "Cryogenic",
    "Cryogenic capture (ammonia)": "Cryogenic (NH$_3$)",
    "Direct separation": "Direct separation",
    "Membrane separation": "Membrane",
    "Oxy-fuelling": "Oxy-fuelling",
    "Oxy-fuelling (coal)": "Oxy-fuelling (coal)",
    "Calcium looping": "Calcium looping",
    "Physical absorption (high value chemicals)": "Phys. abs. (HVC)",
    "Physical absorption (methanol)": "Phys. abs. (MeOH)",
    "Physical adsorption (methanol)": "Phys. ads. (MeOH)",
    "Gas fermentation-to-ethanol-to-ethylene": "Gas fermentation",
    "Conversion of steel offgases to chemicals": "Off-gas to chemicals",
    "Conversion of steel offgases to fuel": "Off-gas to fuel",
    "Post-combustion: chemical absorption (biomass with CCUS)":
        "Post-comb. (biomass)",
    "Post-combustion: chemical absorption (coal with CCUS)":
        "Post-comb. (coal)",
    "Post-combustion: chemical absorption (natural gas with CCUS)":
        "Post-comb. (nat.~gas)",
    "Post-combustion: solid adsorption (coal with CCUS)":
        "Post-comb. solid ads. (coal)",
}
df["Tech_Short"] = (
    df["Capture_Technology"].map(tech_rename).fillna(df["Capture_Technology"])
)

# Sector short names for grouping
sector_map = {
    "Cement and concrete": "Cement \\& Concrete",
    "Chemicals and plastics": "Chemicals \\& Plastics",
    "Iron and steel": "Iron \\& Steel",
    "Power": "Power",
}
df["Sector_Short"] = df["Sector"].map(sector_map).fillna(df["Sector"])

# ── Colour palettes ─────────────────────────────────────────────────────────
sector_colors = {
    "Cement \\& Concrete": "#2196F3",
    "Chemicals \\& Plastics": "#4CAF50",
    "Iron \\& Steel": "#FF9800",
    "Power": "#E91E63",
}
status_colors = {
    "Operational": "#4CAF50",
    "Under construction": "#FF9800",
    "Concept and Feasibility": "#2196F3",
    "Ended": "#9E9E9E",
}
sectors_ordered = [
    "Cement \\& Concrete", "Chemicals \\& Plastics",
    "Iron \\& Steel", "Power",
]


# ── Helper: clean axis (paper style) ────────────────────────────────────────
def clean_ax(ax):
    """Remove grid and top/right spines — academic paper style."""
    ax.grid(False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def save(fig, stem):
    """Save both PDF (vector) and PNG (300 dpi)."""
    fig.savefig(f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(f"{stem}.png", dpi=300, bbox_inches="tight")
    print(f"[✓] Saved {stem}.pdf/.png")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 1 — Number of projects per capture technology (stacked by sector)
# ═══════════════════════════════════════════════════════════════════════════════
fig1, ax1 = plt.subplots(figsize=(9, 6.5))

tech_sector = (
    df.groupby(["Tech_Short", "Sector_Short"]).size().unstack(fill_value=0)
)
tech_sector = tech_sector.loc[
    tech_sector.sum(axis=1).sort_values(ascending=True).index
]
sectors_present = [s for s in sectors_ordered if s in tech_sector.columns]

bottoms = np.zeros(len(tech_sector))
for sec in sectors_present:
    vals = tech_sector[sec].values
    ax1.barh(
        range(len(tech_sector)), vals, left=bottoms,
        label=sec, color=sector_colors[sec],
        edgecolor="black", linewidth=0.3,
    )
    bottoms += vals

ax1.set_yticks(range(len(tech_sector)))
ax1.set_yticklabels(tech_sector.index, fontsize=8)
ax1.set_xlabel(r"Number of projects")
ax1.set_title(r"CCUS demonstration projects by capture technology \& sector")
ax1.legend(frameon=False, loc="lower right")
ax1.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
clean_ax(ax1)
fig1.tight_layout()
save(fig1, "plots/ccus/ccus_projects_per_technology")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 — Project status distribution per capture technology
# ═══════════════════════════════════════════════════════════════════════════════
fig2, ax2 = plt.subplots(figsize=(9, 6.5))

df_ws = df[df["Status"].notna()]
tech_status = (
    df_ws.groupby(["Tech_Short", "Status"]).size().unstack(fill_value=0)
)
tech_status = tech_status.loc[
    tech_status.sum(axis=1).sort_values(ascending=True).index
]
statuses_ordered = [
    "Operational", "Under construction", "Concept and Feasibility", "Ended",
]
statuses_present = [s for s in statuses_ordered if s in tech_status.columns]

bottoms = np.zeros(len(tech_status))
for st in statuses_present:
    vals = tech_status[st].values
    ax2.barh(
        range(len(tech_status)), vals, left=bottoms,
        label=st, color=status_colors.get(st, "#607D8B"),
        edgecolor="black", linewidth=0.3,
    )
    bottoms += vals

ax2.set_yticks(range(len(tech_status)))
ax2.set_yticklabels(tech_status.index, fontsize=8)
ax2.set_xlabel(r"Number of projects")
ax2.set_title(r"Project status by capture technology")
ax2.legend(frameon=False, loc="lower right")
ax2.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
clean_ax(ax2)
fig2.tight_layout()
save(fig2, "plots/ccus/ccus_status_per_technology")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 3 — Total planned capture capacity by technology
# ═══════════════════════════════════════════════════════════════════════════════
fig3, ax3 = plt.subplots(figsize=(9, 6.5))

cap = (
    df[df["Capacity_ktCO2_yr"] > 0]
    .groupby("Tech_Short")["Capacity_ktCO2_yr"]
    .sum()
    .sort_values(ascending=True)
)
colors3 = plt.cm.Set2(np.linspace(0, 1, len(cap)))
bars3 = ax3.barh(
    range(len(cap)), cap.values / 1000,
    color=colors3, edgecolor="black", linewidth=0.4,
)
ax3.set_yticks(range(len(cap)))
ax3.set_yticklabels(cap.index, fontsize=8)
ax3.set_xlabel(r"Total planned capture capacity (MtCO$_2$/yr)")
ax3.set_title(r"Aggregate planned CO$_2$ capture capacity by technology")
clean_ax(ax3)
fig3.tight_layout()
save(fig3, "plots/ccus/ccus_capacity_per_technology")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 4 — Average capacity per project (bubble = # projects)
# ═══════════════════════════════════════════════════════════════════════════════
fig4, ax4 = plt.subplots(figsize=(9, 6.5))

cap_df = (
    df[df["Capacity_ktCO2_yr"] > 0]
    .groupby("Tech_Short")["Capacity_ktCO2_yr"]
    .agg(["mean", "count"])
    .sort_values("mean")
)

ax4.scatter(
    cap_df["mean"] / 1000, range(len(cap_df)),
    s=cap_df["count"] * 80, alpha=0.75,
    c="#E91E63", edgecolors="black", linewidth=0.4,
)
ax4.set_yticks(range(len(cap_df)))
ax4.set_yticklabels(cap_df.index, fontsize=8)
ax4.set_xlabel(r"Average capture capacity per project (MtCO$_2$/yr)")
ax4.set_title(r"Average CCUS project scale by technology")

# Bubble-size legend
for n in [1, 3, 7]:
    ax4.scatter(
        [], [], s=n * 80, c="#E91E63", alpha=0.5,
        edgecolors="black", linewidth=0.4,
        label=r"%d project(s)" % n,
    )
ax4.legend(frameon=False, loc="lower right")
clean_ax(ax4)
fig4.tight_layout()
save(fig4, "plots/ccus/ccus_avg_capacity_bubble")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 5 — Sector-level summary: projects, capacity, public funding
# ═══════════════════════════════════════════════════════════════════════════════
fig5, axes5 = plt.subplots(1, 3, figsize=(14, 4.5))

# 5a — project count
sec_count = df.groupby("Sector_Short").size().sort_values(ascending=True)
axes5[0].barh(
    sec_count.index, sec_count.values,
    color=[sector_colors.get(s, "#607D8B") for s in sec_count.index],
    edgecolor="black", linewidth=0.4,
)
axes5[0].set_xlabel(r"Number of projects")
axes5[0].set_title(r"Projects")
axes5[0].xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
clean_ax(axes5[0])

# 5b — total capacity
sec_cap = (
    df.groupby("Sector_Short")["Capacity_ktCO2_yr"]
    .sum().dropna().sort_values(ascending=True)
)
axes5[1].barh(
    sec_cap.index, sec_cap.values / 1000,
    color=[sector_colors.get(s, "#607D8B") for s in sec_cap.index],
    edgecolor="black", linewidth=0.4,
)
axes5[1].set_xlabel(r"Capture capacity (MtCO$_2$/yr)")
axes5[1].set_title(r"Total capacity")
clean_ax(axes5[1])

# 5c — public funding
sec_fund = (
    df.groupby("Sector_Short")["Public_Funding_MUSD"]
    .sum().dropna().sort_values(ascending=True)
)
axes5[2].barh(
    sec_fund.index, sec_fund.values,
    color=[sector_colors.get(s, "#607D8B") for s in sec_fund.index],
    edgecolor="black", linewidth=0.4,
)
axes5[2].set_xlabel(r"Public funding (M\,USD)")
axes5[2].set_title(r"Public funding")
clean_ax(axes5[2])

fig5.suptitle(
    r"CCUS demonstration projects --- sector-level comparison",
    fontsize=12, y=1.02,
)
fig5.tight_layout()
save(fig5, "plots/ccus/ccus_sector_summary")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 6 — Capture capacity by country (top 15)
# ═══════════════════════════════════════════════════════════════════════════════
fig6, ax6 = plt.subplots(figsize=(8, 5))

cap_country = (
    df.groupby("Country")["Capacity_ktCO2_yr"]
    .sum().sort_values(ascending=False).head(15)
    .sort_values(ascending=True)
)
colors6 = plt.cm.tab20(np.linspace(0, 1, len(cap_country)))
ax6.barh(
    cap_country.index, cap_country.values / 1000,
    color=colors6, edgecolor="black", linewidth=0.4,
)
ax6.set_xlabel(r"Total planned capture capacity (MtCO$_2$/yr)")
ax6.set_title(r"CCUS capture capacity by country (top~15)")
clean_ax(ax6)
fig6.tight_layout()
save(fig6, "plots/ccus/ccus_capacity_by_country")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 7 — Project status breakdown (pie chart)
# ═══════════════════════════════════════════════════════════════════════════════
fig7, ax7 = plt.subplots(figsize=(7, 5))

status_counts = df["Status"].fillna("Unknown").value_counts()
pie_colors = ["#2ca02c", "#1f77b4", "#ff7f0e", "#d62728", "#9467bd", "#8c564b"]
wedges, texts, autotexts = ax7.pie(
    status_counts.values,
    labels=None,
    autopct=r"%.1f\%%",
    colors=pie_colors[: len(status_counts)],
    startangle=140,
    pctdistance=0.75,
    wedgeprops={"edgecolor": "black", "linewidth": 0.4},
)
for t in autotexts:
    t.set_fontsize(8)

legend_labels7 = [
    r"%s (%d)" % (s, n)
    for s, n in zip(status_counts.index, status_counts.values)
]
ax7.legend(
    wedges, legend_labels7,
    loc="center left", bbox_to_anchor=(1.0, 0.5),
    frameon=False, fontsize=8,
)
ax7.set_title(r"CCUS project status breakdown")
fig7.tight_layout()
save(fig7, "plots/ccus/ccus_status_pie")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 8 — Stacked bar: capture-technology mix per sector
# ═══════════════════════════════════════════════════════════════════════════════
pivot = df.pivot_table(
    index="Sector_Short",
    columns="Tech_Short",
    values="Capacity_ktCO2_yr",
    aggfunc="sum",
    fill_value=0,
)
pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=True).index]
tech_order = pivot.sum(axis=0).sort_values(ascending=False).index
pivot = pivot[tech_order]

fig8, ax8 = plt.subplots(figsize=(10, 4.5))
cmap8 = plt.cm.tab20
bottom = np.zeros(len(pivot))
for i, tech in enumerate(pivot.columns):
    vals = pivot[tech].values / 1000
    ax8.barh(
        range(len(pivot)), vals, left=bottom,
        label=tech, color=cmap8(i / max(len(pivot.columns) - 1, 1)),
        edgecolor="black", linewidth=0.2,
    )
    bottom += vals

ax8.set_yticks(range(len(pivot)))
ax8.set_yticklabels(pivot.index, fontsize=9)
ax8.set_xlabel(r"Total planned capture capacity (MtCO$_2$/yr)")
ax8.set_title(r"Capture-technology mix by sector")
ax8.legend(
    loc="upper center", bbox_to_anchor=(0.5, -0.15),
    frameon=False, ncol=3, fontsize=6.5,
)
clean_ax(ax8)
fig8.tight_layout()
save(fig8, "plots/ccus/ccus_tech_mix_by_sector")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 9 — Investment vs. capacity scatter (colour = sector)
# ═══════════════════════════════════════════════════════════════════════════════
df_inv = df.dropna(subset=["Total_Investment_MUSD"]).copy()
df_inv = df_inv[df_inv["Capacity_ktCO2_yr"] > 0]

if not df_inv.empty:
    fig9, ax9 = plt.subplots(figsize=(8, 5))
    for sec in sectors_ordered:
        mask = df_inv["Sector_Short"] == sec
        if mask.any():
            ax9.scatter(
                df_inv.loc[mask, "Capacity_ktCO2_yr"] / 1000,
                df_inv.loc[mask, "Total_Investment_MUSD"],
                label=sec, color=sector_colors.get(sec, "#607D8B"),
                s=80, alpha=0.85, edgecolors="black", linewidth=0.4,
            )
    ax9.set_xlabel(r"Capture capacity (MtCO$_2$/yr)")
    ax9.set_ylabel(r"Total investment (M\,USD)")
    ax9.set_title(r"CCUS project investment vs.\ capture capacity")
    ax9.legend(frameon=False, fontsize=7, loc="upper left")
    clean_ax(ax9)
    fig9.tight_layout()
    save(fig9, "plots/ccus/ccus_investment_vs_capacity")
else:
    print("[!] No projects with both investment and capacity — skipping Fig 9.")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 10 — Aggregate CO₂ capture capacity for DEPLOYED projects only
#              (Operational + Under construction)
# ═══════════════════════════════════════════════════════════════════════════════
deployed_statuses = ["Operational", "Under construction"]
df_deployed = df[
    (df["Status"].isin(deployed_statuses)) & (df["Capacity_ktCO2_yr"] > 0)
].copy()

if not df_deployed.empty:
    fig10, ax10 = plt.subplots(figsize=(9, 6.5))

    # Aggregate by capture technology, stacked by status
    dep_tech = (
        df_deployed.groupby(["Tech_Short", "Status"])["Capacity_ktCO2_yr"]
        .sum()
        .unstack(fill_value=0)
    )
    dep_tech = dep_tech.loc[dep_tech.sum(axis=1).sort_values(ascending=True).index]
    statuses_dep = [s for s in deployed_statuses if s in dep_tech.columns]

    bottoms = np.zeros(len(dep_tech))
    for st in statuses_dep:
        vals = dep_tech[st].values / 1000  # convert to MtCO2/yr
        ax10.barh(
            range(len(dep_tech)), vals, left=bottoms,
            label=st, color=status_colors.get(st, "#607D8B"),
            edgecolor="black", linewidth=0.3,
        )
        # Value labels on each segment
        for i, v in enumerate(vals):
            if v > 0:
                ax10.text(
                    bottoms[i] + v / 2, i,
                    r"%.2f" % v if v < 1 else r"%.1f" % v,
                    ha="center", va="center", fontsize=6.5, color="white",
                    fontweight="bold",
                )
        bottoms += vals

    # Total label at the end of each bar
    for i, tot in enumerate(bottoms):
        ax10.text(
            tot + bottoms.max() * 0.02, i,
            r"%.2f" % tot,
            va="center", fontsize=7,
        )

    ax10.set_yticks(range(len(dep_tech)))
    ax10.set_yticklabels(dep_tech.index, fontsize=8)
    ax10.set_xlabel(r"Aggregate capture capacity (MtCO$_2$/yr)")
    ax10.set_title(
        r"CO$_2$ capture capacity of deployed CCUS projects "
        r"(operational \& under construction)"
    )
    ax10.legend(frameon=False, loc="lower right")
    ax10.set_xlim(0, bottoms.max() * 1.15)
    clean_ax(ax10)
    fig10.tight_layout()
    save(fig10, "plots/ccus/ccus_deployed_capacity")
else:
    print("[!] No deployed projects with capacity data — skipping Fig 10.")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 11 — Chemical absorption projects deep-dive
#              (all "Chemical absorption" and "Post-combustion: chemical
#               absorption" entries — i.e. solvent-based CO₂ capture)
# ═══════════════════════════════════════════════════════════════════════════════
chemabs_keywords = ["Chemical absorption", "chemical absorption"]
df_chemabs = df[
    df["Capture_Technology"].str.contains("|".join(chemabs_keywords), na=False)
].copy()

# Shorter sub-technology label for within chemical-absorption comparison
chemabs_sub = {
    "Chemical absorption (full capture rates)":       r"Full capture",
    "Chemical absorption (partial capture rates)":    r"Partial capture ($<$20\%)",
    "Chemical absorption (high value chemicals)":     r"HVC process",
    "Chemical absorption (blast furnace)":            r"Blast-furnace",
    "Post-combustion: chemical absorption (biomass with CCUS)":
        r"Post-comb.\ biomass",
    "Post-combustion: chemical absorption (coal with CCUS)":
        r"Post-comb.\ coal",
    "Post-combustion: chemical absorption (natural gas with CCUS)":
        r"Post-comb.\ natural gas",
}
df_chemabs["Sub_Type"] = (
    df_chemabs["Capture_Technology"].map(chemabs_sub)
    .fillna(df_chemabs["Capture_Technology"])
)

if not df_chemabs.empty:
    fig11, axes11 = plt.subplots(1, 2, figsize=(14, 5.5))

    # ── 11a: Number of projects per chem. abs. sub-technology, stacked by status
    ax11a = axes11[0]
    ca_status = (
        df_chemabs[df_chemabs["Status"].notna()]
        .groupby(["Sub_Type", "Status"]).size()
        .unstack(fill_value=0)
    )
    ca_status = ca_status.loc[
        ca_status.sum(axis=1).sort_values(ascending=True).index
    ]
    statuses_ca = [s for s in statuses_ordered if s in ca_status.columns]
    bottoms = np.zeros(len(ca_status))
    for st in statuses_ca:
        vals = ca_status[st].values
        ax11a.barh(
            range(len(ca_status)), vals, left=bottoms,
            label=st, color=status_colors.get(st, "#607D8B"),
            edgecolor="black", linewidth=0.3,
        )
        bottoms += vals
    ax11a.set_yticks(range(len(ca_status)))
    ax11a.set_yticklabels(ca_status.index, fontsize=8)
    ax11a.set_xlabel(r"Number of projects")
    ax11a.set_title(r"Chemical absorption --- project count by status")
    ax11a.legend(frameon=False, loc="lower right", fontsize=7)
    ax11a.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    clean_ax(ax11a)

    # ── 11b: Capture capacity per chem. abs. sub-technology, stacked by status
    ax11b = axes11[1]
    ca_cap = (
        df_chemabs[
            (df_chemabs["Status"].notna()) & (df_chemabs["Capacity_ktCO2_yr"] > 0)
        ]
        .groupby(["Sub_Type", "Status"])["Capacity_ktCO2_yr"]
        .sum()
        .unstack(fill_value=0)
    )
    ca_cap = ca_cap.loc[ca_cap.sum(axis=1).sort_values(ascending=True).index]
    statuses_cap = [s for s in statuses_ordered if s in ca_cap.columns]
    bottoms = np.zeros(len(ca_cap))
    for st in statuses_cap:
        vals = ca_cap[st].values / 1000
        ax11b.barh(
            range(len(ca_cap)), vals, left=bottoms,
            label=st, color=status_colors.get(st, "#607D8B"),
            edgecolor="black", linewidth=0.3,
        )
        bottoms += vals
    # Total labels
    for i, tot in enumerate(bottoms):
        ax11b.text(
            tot + bottoms.max() * 0.02, i,
            r"%.1f" % tot, va="center", fontsize=7,
        )
    ax11b.set_yticks(range(len(ca_cap)))
    ax11b.set_yticklabels(ca_cap.index, fontsize=8)
    ax11b.set_xlabel(r"Capture capacity (MtCO$_2$/yr)")
    ax11b.set_title(r"Chemical absorption --- capacity by status")
    ax11b.legend(frameon=False, loc="lower right", fontsize=7)
    ax11b.set_xlim(0, bottoms.max() * 1.15)
    clean_ax(ax11b)

    fig11.suptitle(
        r"Chemical absorption for CO$_2$ capture",
        fontsize=12, y=1.02,
    )
    fig11.tight_layout()
    save(fig11, "plots/ccus/ccus_chemical_absorption")

    # ── 11c (separate figure): country breakdown for chem. abs. projects ─────
    fig11c, ax11c = plt.subplots(figsize=(8, 5))
    ca_country = (
        df_chemabs[df_chemabs["Capacity_ktCO2_yr"] > 0]
        .groupby("Country")["Capacity_ktCO2_yr"]
        .sum()
        .sort_values(ascending=True)
    )
    colors11c = plt.cm.tab20(np.linspace(0, 1, len(ca_country)))
    ax11c.barh(
        ca_country.index, ca_country.values / 1000,
        color=colors11c, edgecolor="black", linewidth=0.4,
    )
    for i, v in enumerate(ca_country.values / 1000):
        ax11c.text(
            v + ca_country.values.max() / 1000 * 0.02, i,
            r"%.1f" % v, va="center", fontsize=7,
        )
    ax11c.set_xlabel(r"Capture capacity (MtCO$_2$/yr)")
    ax11c.set_title(
        r"Chemical absorption CO$_2$ capture --- capacity by country"
    )
    ax11c.set_xlim(0, ca_country.values.max() / 1000 * 1.15)
    clean_ax(ax11c)
    fig11c.tight_layout()
    save(fig11c, "plots/ccus/ccus_chem_abs_by_country")
else:
    print("[!] No chemical absorption projects found — skipping Fig 11.")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 12 — Is chemical absorption the best CCUS method?
#              Head-to-head comparison: chem. abs. vs. every other technology
# ═══════════════════════════════════════════════════════════════════════════════

# ── Tag every project as "Chemical absorption" or its specific alternative ───
chemabs_kw = ["Chemical absorption", "chemical absorption"]
df["Is_ChemAbs"] = df["Capture_Technology"].str.contains(
    "|".join(chemabs_kw), na=False
)

# Group name for the comparison
def tech_family(row):
    if row["Is_ChemAbs"]:
        return r"Chemical absorption"
    ct = str(row["Capture_Technology"])
    if "Cryogenic" in ct:
        return r"Cryogenic capture"
    if "Direct separation" in ct:
        return r"Direct separation"
    if "Membrane" in ct:
        return r"Membrane separation"
    if "Oxy-fuelling" in ct or "Oxy-fuel" in ct:
        return r"Oxy-fuelling"
    if "Calcium looping" in ct:
        return r"Calcium looping"
    if "Physical" in ct:
        return r"Physical absorption/adsorption"
    if "solid adsorption" in ct.lower():
        return r"Solid adsorption"
    if "fermentation" in ct.lower():
        return r"Gas fermentation"
    if "offgas" in ct.lower() or "Off-gas" in ct:
        return r"Steel off-gas conversion"
    return r"Other"

df["Tech_Family"] = df.apply(tech_family, axis=1)

families = df["Tech_Family"].value_counts()
families = families[families.index != "Other"]  # drop tiny "Other"
family_order = families.sort_values(ascending=True).index.tolist()

# Colours — highlight chem. abs. in a strong colour, others in grey-ish tones
fam_colors = {}
grey_cycle = plt.cm.Set2(np.linspace(0.1, 0.9, len(family_order)))
for i, f in enumerate(family_order):
    if f == r"Chemical absorption":
        fam_colors[f] = "#D32F2F"   # bold red
    else:
        fam_colors[f] = grey_cycle[i]

# ── 12a — Number of projects by technology family ────────────────────────────
fig12, axes12 = plt.subplots(2, 2, figsize=(14, 10))

# Panel (a): Project count
ax = axes12[0, 0]
proj_count = df[df["Tech_Family"] != "Other"].groupby("Tech_Family").size()
proj_count = proj_count.reindex(family_order, fill_value=0)
bars_a = ax.barh(
    range(len(proj_count)), proj_count.values,
    color=[fam_colors[f] for f in proj_count.index],
    edgecolor="black", linewidth=0.4,
)
for i, v in enumerate(proj_count.values):
    ax.text(v + 0.3, i, str(v), va="center", fontsize=8)
ax.set_yticks(range(len(proj_count)))
ax.set_yticklabels(proj_count.index, fontsize=8)
ax.set_xlabel(r"Number of projects")
ax.set_title(r"(a) Project count")
ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
clean_ax(ax)

# Panel (b): Total planned capacity
ax = axes12[0, 1]
cap_family = (
    df[(df["Tech_Family"] != "Other") & (df["Capacity_ktCO2_yr"] > 0)]
    .groupby("Tech_Family")["Capacity_ktCO2_yr"]
    .sum()
)
cap_family = cap_family.reindex(family_order, fill_value=0) / 1000
ax.barh(
    range(len(cap_family)), cap_family.values,
    color=[fam_colors[f] for f in cap_family.index],
    edgecolor="black", linewidth=0.4,
)
for i, v in enumerate(cap_family.values):
    ax.text(v + cap_family.max() * 0.02, i, r"%.1f" % v, va="center", fontsize=8)
ax.set_yticks(range(len(cap_family)))
ax.set_yticklabels(cap_family.index, fontsize=8)
ax.set_xlabel(r"Total planned capacity (MtCO$_2$/yr)")
ax.set_title(r"(b) Aggregate capture capacity")
clean_ax(ax)

# Panel (c): Deployed (operational + under construction) capacity only
ax = axes12[1, 0]
deployed = ["Operational", "Under construction"]
cap_deployed = (
    df[
        (df["Tech_Family"] != "Other")
        & (df["Status"].isin(deployed))
        & (df["Capacity_ktCO2_yr"] > 0)
    ]
    .groupby("Tech_Family")["Capacity_ktCO2_yr"]
    .sum()
)
cap_deployed = cap_deployed.reindex(family_order, fill_value=0) / 1000
ax.barh(
    range(len(cap_deployed)), cap_deployed.values,
    color=[fam_colors[f] for f in cap_deployed.index],
    edgecolor="black", linewidth=0.4,
)
for i, v in enumerate(cap_deployed.values):
    ax.text(v + cap_deployed.max() * 0.02, i, r"%.2f" % v, va="center", fontsize=8)
ax.set_yticks(range(len(cap_deployed)))
ax.set_yticklabels(cap_deployed.index, fontsize=8)
ax.set_xlabel(r"Deployed capacity (MtCO$_2$/yr)")
ax.set_title(r"(c) Deployed capacity (operational \& under construction)")
clean_ax(ax)

# Panel (d): Maturity — share of projects that are operational
ax = axes12[1, 1]
op_count = (
    df[(df["Tech_Family"] != "Other") & (df["Status"] == "Operational")]
    .groupby("Tech_Family").size()
)
total_count = (
    df[(df["Tech_Family"] != "Other") & (df["Status"].notna())]
    .groupby("Tech_Family").size()
)
maturity = (op_count / total_count * 100).reindex(family_order, fill_value=0)
ax.barh(
    range(len(maturity)), maturity.values,
    color=[fam_colors[f] for f in maturity.index],
    edgecolor="black", linewidth=0.4,
)
for i, v in enumerate(maturity.values):
    ax.text(v + 1.5, i, r"%.0f\%%" % v, va="center", fontsize=8)
ax.set_yticks(range(len(maturity)))
ax.set_yticklabels(maturity.index, fontsize=8)
ax.set_xlabel(r"Share of operational projects (\%)")
ax.set_title(r"(d) Technology maturity")
ax.set_xlim(0, 110)
clean_ax(ax)

fig12.suptitle(
    r"\textbf{Is chemical absorption the leading CCUS method?}",
    fontsize=13, y=1.01,
)
fig12.tight_layout()
save(fig12, "plots/ccus/ccus_chem_abs_vs_alternatives")

# ── 12-extra: single focused bar chart — chem. abs. share of total ───────────
fig12e, ax12e = plt.subplots(figsize=(8, 4.5))

metrics = [
    r"Projects",
    r"Total capacity",
    r"Deployed capacity",
    r"Public funding",
]
n_chemabs = df["Is_ChemAbs"].sum()
n_total = len(df)
cap_chemabs = df.loc[df["Is_ChemAbs"], "Capacity_ktCO2_yr"].sum()
cap_total = df["Capacity_ktCO2_yr"].sum()
dep_chemabs = df.loc[
    df["Is_ChemAbs"] & df["Status"].isin(deployed), "Capacity_ktCO2_yr"
].sum()
dep_total = df.loc[
    df["Status"].isin(deployed), "Capacity_ktCO2_yr"
].sum()
fund_chemabs = df.loc[df["Is_ChemAbs"], "Public_Funding_MUSD"].sum()
fund_total = df["Public_Funding_MUSD"].sum()

shares = [
    n_chemabs / n_total * 100 if n_total else 0,
    cap_chemabs / cap_total * 100 if cap_total else 0,
    dep_chemabs / dep_total * 100 if dep_total else 0,
    fund_chemabs / fund_total * 100 if fund_total else 0,
]

y_pos = range(len(metrics))
# Chemical absorption share
ax12e.barh(
    y_pos, shares, color="#D32F2F",
    edgecolor="black", linewidth=0.4, label=r"Chemical absorption",
)
# Remainder
ax12e.barh(
    y_pos, [100 - s for s in shares], left=shares,
    color="#BDBDBD", edgecolor="black", linewidth=0.4,
    label=r"All other technologies",
)
for i, s in enumerate(shares):
    ax12e.text(s / 2, i, r"%.0f\%%" % s, ha="center", va="center",
               fontsize=9, fontweight="bold", color="white")
    ax12e.text(s + (100 - s) / 2, i, r"%.0f\%%" % (100 - s),
               ha="center", va="center", fontsize=9, color="#424242")
ax12e.set_yticks(y_pos)
ax12e.set_yticklabels(metrics, fontsize=9)
ax12e.set_xlabel(r"Share (\%)")
ax12e.set_title(
    r"Chemical absorption share of total CCUS portfolio"
)
ax12e.set_xlim(0, 100)
ax12e.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12),
             ncol=2, fontsize=8)
clean_ax(ax12e)
fig12e.tight_layout()
save(fig12e, "plots/ccus/ccus_chem_abs_share")


# ═══════════════════════════════════════════════════════════════════════════════
# Summary table (console)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 90)
print("CCUS Technology Comparison — Summary")
print("=" * 90)
summary = (
    df.groupby("Tech_Short")
    .agg(
        n_projects=("Project_Name", "count"),
        total_capacity_kt=("Capacity_ktCO2_yr", "sum"),
        avg_capacity_kt=("Capacity_ktCO2_yr", "mean"),
        total_invest_MUSD=("Total_Investment_MUSD", "sum"),
        public_fund_MUSD=("Public_Funding_MUSD", "sum"),
    )
    .sort_values("total_capacity_kt", ascending=False)
)
summary["total_cap_Mt"] = summary["total_capacity_kt"] / 1000
summary["avg_cap_Mt"] = summary["avg_capacity_kt"] / 1000
print(
    summary[
        ["n_projects", "total_cap_Mt", "avg_cap_Mt",
         "total_invest_MUSD", "public_fund_MUSD"]
    ].to_string()
)
print("\nAll plots generated.")
