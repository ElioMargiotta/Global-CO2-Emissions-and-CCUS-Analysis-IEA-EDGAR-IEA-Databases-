#!/usr/bin/env python3
"""
Two publication-quality figures for chapters 4-5:
  Fig 1: CCUS capture capacity by sector (from IEA_CCUS.csv)
  Fig 2: IEA Clean Energy Demo projects by capture technology family (from IEA_new_project.csv)
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import Patch

plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 9,
    'axes.labelsize': 10,
    'axes.titlesize': 11,
    'legend.fontsize': 8,
    'xtick.labelsize': 8,
    'ytick.labelsize': 9,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'axes.linewidth': 0.6,
    'xtick.major.width': 0.5,
    'ytick.major.width': 0.5,
    'xtick.major.size': 3,
    'ytick.major.size': 3,
})

# ══════════════════════════════════════════════════════════════════════════
#  FIGURE 1: CCUS capture by sector (stacked bar, operational/UC/planned)
# ══════════════════════════════════════════════════════════════════════════
df1 = pd.read_csv('/Users/eliomargiotta/Documents/Master Project/sources/introduction/code/data/processed/IEA_CCUS.csv', encoding='utf-8')

capture_types = ['Capture', 'Full chain', 'CCU', 'Full Chain']
cdf = df1[df1['Project type'].isin(capture_types)].copy()
exclude = ['T&S', 'Transport', 'Storage', 'TBD', 'North America', 'Europe', 'Australia and New Zealand']
cdf = cdf[~cdf['Sector'].isin(exclude)].dropna(subset=['Sector'])
cdf['Capacity'] = pd.to_numeric(cdf['Estimated capacity by IEA (Mt CO2/yr)'], errors='coerce')

status_order = ['Operational', 'Under construction', 'Planned']
cdf = cdf[cdf['Project Status'].isin(status_order)]

sector_rename = {
    'Natural gas processing/LNG': 'Natural gas\nprocessing',
    'Other fuel transformation': 'Fuel\ntransformation',
    'Power and heat': 'Power\n& heat',
    'Hydrogen or ammonia': r'H$_2$/NH$_3$',
    'Iron and steel': 'Iron\n& steel',
    'Other industry': 'Other\nindustry',
    'DAC': 'DAC', 'Biofuels': 'Biofuels', 'Cement': 'Cement', 'Chemicals': 'Chemicals',
}
cdf['Sector_label'] = cdf['Sector'].map(sector_rename)

pivot = cdf.groupby(['Sector_label', 'Project Status'])['Capacity'].sum().unstack(fill_value=0)
pivot = pivot.reindex(columns=status_order, fill_value=0)
pivot['Total'] = pivot.sum(axis=1)
pivot = pivot.sort_values('Total', ascending=False).drop(columns='Total')

colors1 = {'Operational': '#2c6e49', 'Under construction': '#e07a2f', 'Planned': '#a0b8d0'}

fig1, ax1 = plt.subplots(figsize=(7.0, 4.0))
x = np.arange(len(pivot))
bar_width = 0.62
bottom = np.zeros(len(pivot))
for status in status_order:
    vals = pivot[status].values
    ax1.bar(x, vals, bar_width, bottom=bottom, color=colors1[status],
            edgecolor='white', linewidth=0.4, label=status, zorder=3)
    bottom += vals

totals = pivot.sum(axis=1).values
for i, total in enumerate(totals):
    if total > 5:
        ax1.text(i, total + 2.5, f'{total:.0f}', ha='center', va='bottom',
                fontsize=7, color='#333333', fontweight='medium')

for i, val in enumerate(pivot['Operational'].values):
    if val >= 2:
        ax1.text(i, val / 2, f'{val:.1f}', ha='center', va='center',
                fontsize=6.5, color='white', fontweight='bold', zorder=5)

ax1.set_xticks(x)
ax1.set_xticklabels(pivot.index, ha='center', linespacing=1.1)
ax1.set_ylabel(r'Capture capacity (Mt CO$_2$ yr$^{-1}$)')
ax1.set_xlim(-0.6, len(pivot) - 0.4)
ax1.set_ylim(0, max(totals) * 1.12)
ax1.yaxis.set_major_locator(mticker.MaxNLocator(6, integer=True))
ax1.yaxis.grid(True, linestyle='-', linewidth=0.3, alpha=0.5, color='#cccccc', zorder=0)
ax1.set_axisbelow(True)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)

total_operational = pivot['Operational'].sum()
ax1.axhline(y=total_operational, color='#2c6e49', linestyle='--', linewidth=0.7, alpha=0.6, zorder=2)
ax1.text(len(pivot) - 0.5, total_operational + 1.5,
        f'Total operational\n$\\approx${total_operational:.0f} Mt CO$_2$ yr$^{{-1}}$',
        fontsize=7, color='#2c6e49', ha='right', va='bottom', style='italic')

legend = ax1.legend(loc='upper right', frameon=True, fancybox=False,
                   edgecolor='#cccccc', framealpha=0.95, borderpad=0.5,
                   handlelength=1.2, handletextpad=0.5)
legend.get_frame().set_linewidth(0.5)
ax1.set_title(r'Global CO$_2$ capture capacity by industrial sector', pad=10, fontweight='medium', fontsize=10.5)
fig1.text(0.99, -0.02, 'Data: IEA CCUS Projects Database (2025)', fontsize=6.5, color='#888888', ha='right', style='italic')

plt.tight_layout()
fig1.savefig('/Users/eliomargiotta/Documents/Master Project/sources/introduction/code/plots/IEA/fig_ccus_by_sector.pdf', format='pdf', bbox_inches='tight', pad_inches=0.15)
fig1.savefig('/Users/eliomargiotta/Documents/Master Project/sources/introduction/code/plots/IEA/fig_ccus_by_sector.png', format='png', bbox_inches='tight', pad_inches=0.15, dpi=300)
plt.close(fig1)

# ══════════════════════════════════════════════════════════════════════════
#  FIGURE 2: IEA Demo projects — capture technology breakdown
# ══════════════════════════════════════════════════════════════════════════
df2 = pd.read_csv('/Users/eliomargiotta/Documents/Master Project/sources/introduction/code/data/processed/IEA_new_project.csv')

def classify_tech(t):
    t = str(t).lower()
    if 'chemical absorption' in t:
        return 'Chemical\nabsorption'
    elif 'oxy-fuel' in t:
        return 'Oxy-fuelling'
    elif 'cryogenic' in t:
        return 'Cryogenic'
    elif 'direct separation' in t:
        return 'Direct\nseparation'
    elif 'membrane' in t:
        return 'Membrane'
    elif 'calcium looping' in t:
        return 'Calcium\nlooping'
    elif 'physical a' in t:
        return 'Physical\nabs./ads.'
    elif 'solid adsorption' in t:
        return 'Solid\nadsorption'
    elif 'conversion' in t or 'fermentation' in t:
        return 'Gas\nconversion'
    else:
        return 'Other'

df2['Tech_Family'] = df2['Capture_Technology'].apply(classify_tech)
df2['Capacity_MtCO2'] = df2['Capacity_ktCO2_yr'] / 1000

# Status mapping
status_map = {
    'Operational': 'Operational',
    'Under construction': 'Under construction',
    'Concept and Feasibility': 'Planned/concept',
    'Ended': 'Ended',
}
df2['Status_clean'] = df2['Status'].map(status_map).fillna('Planned/concept')

status_order2 = ['Operational', 'Under construction', 'Planned/concept']
df2 = df2[df2['Status_clean'].isin(status_order2)]

pivot2 = df2.groupby(['Tech_Family', 'Status_clean'])['Capacity_MtCO2'].sum().unstack(fill_value=0)
pivot2 = pivot2.reindex(columns=status_order2, fill_value=0)
pivot2['Total'] = pivot2.sum(axis=1)
pivot2 = pivot2.sort_values('Total', ascending=False)
pivot2 = pivot2.drop(columns='Total')

# Count projects per tech
counts2 = df2.groupby('Tech_Family')['Project_Name'].count()

colors2 = {'Operational': '#2c6e49', 'Under construction': '#e07a2f', 'Planned/concept': '#a0b8d0'}

fig2, ax2 = plt.subplots(figsize=(7.0, 4.0))
x2 = np.arange(len(pivot2))
bottom2 = np.zeros(len(pivot2))
for status in status_order2:
    vals = pivot2[status].values
    ax2.bar(x2, vals, 0.62, bottom=bottom2, color=colors2[status],
            edgecolor='white', linewidth=0.4, label=status, zorder=3)
    bottom2 += vals

totals2 = pivot2.sum(axis=1).values
for i, (total, tech) in enumerate(zip(totals2, pivot2.index)):
    n = counts2.get(tech, 0)
    label = f'{total:.1f}\n({n})'
    ax2.text(i, total + 0.3, label, ha='center', va='bottom', fontsize=6.5, color='#333333')

# Highlight chemical absorption bar
rect = ax2.patches[0]  # first bar in first group
from matplotlib.patches import FancyBboxPatch
# Add bracket/annotation
chem_idx = list(pivot2.index).index('Chemical\nabsorption')
chem_total = totals2[chem_idx]
chem_pct = chem_total / sum(totals2) * 100
ax2.annotate(f'{chem_pct:.0f}\\% of total\ndemonstration capacity',
             xy=(chem_idx, chem_total + 0.3), xytext=(chem_idx + 2.2, chem_total * 0.88),
             fontsize=7.5, color='#2c6e49', fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='#2c6e49', lw=1.0),
             ha='center', va='center')

ax2.set_xticks(x2)
ax2.set_xticklabels(pivot2.index, ha='center', linespacing=1.1)
ax2.set_ylabel(r'Capture capacity (Mt CO$_2$ yr$^{-1}$)')
ax2.set_xlim(-0.6, len(pivot2) - 0.4)
ax2.set_ylim(0, max(totals2) * 1.25)
ax2.yaxis.set_major_locator(mticker.MaxNLocator(6))
ax2.yaxis.grid(True, linestyle='-', linewidth=0.3, alpha=0.5, color='#cccccc', zorder=0)
ax2.set_axisbelow(True)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)

legend2 = ax2.legend(loc='upper right', frameon=True, fancybox=False,
                    edgecolor='#cccccc', framealpha=0.95, borderpad=0.5,
                    handlelength=1.2, handletextpad=0.5)
legend2.get_frame().set_linewidth(0.5)
ax2.set_title(r'IEA Clean Energy Demonstration Projects: CO$_2$ capture by technology',
              pad=10, fontweight='medium', fontsize=10.5)
fig2.text(0.99, -0.02, 'Data: IEA Clean Energy Demonstration Projects Database (2025)',
          fontsize=6.5, color='#888888', ha='right', style='italic')

plt.tight_layout()
fig2.savefig('/Users/eliomargiotta/Documents/Master Project/sources/introduction/code/plots/IEA/fig_iea_demo_by_tech.pdf', format='pdf', bbox_inches='tight', pad_inches=0.15)
fig2.savefig('/Users/eliomargiotta/Documents/Master Project/sources/introduction/code/plots/IEA/fig_iea_demo_by_tech.png', format='png', bbox_inches='tight', pad_inches=0.15, dpi=300)
plt.close(fig2)

print("Both figures saved successfully.")

# Summary stats
print(f"\n=== Figure 2 stats ===")
print(f"Chemical absorption: {chem_total:.1f} Mt/yr, {chem_pct:.0f}% of total, {counts2.get('Chemical'+chr(10)+'absorption',0)} projects")
print(f"Total demo capacity: {sum(totals2):.1f} Mt/yr across {len(df2)} projects")
