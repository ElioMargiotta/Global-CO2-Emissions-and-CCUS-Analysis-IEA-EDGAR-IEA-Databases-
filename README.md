# Introduction — Data Analysis & Figures

Scripts and data for the introductory figures of the master project, covering global CO₂ emissions and CCUS (Carbon Capture, Utilisation and Storage) technology trends.

## Project Structure

```
data/
  raw/              # Original source files (excluded from git)
  processed/        # Cleaned CSVs ready for analysis
    Edgar.csv         — IEA-EDGAR CO₂ emissions by sector and country
    IEA_CCUS.csv      — IEA CCUS Projects Database (capture capacities)
    IEA_new_project.csv — IEA Clean Energy Demonstration Projects (CCUS subsector)
plots/
  co2_emissions/    # Global CO₂ emission figures (sector breakdown, growth rates)
  ccus/             # CCUS technology comparison figures
  IEA/              # IEA CCUS capacity by sector & demo projects by technology
scripts/
  co2_emission.py               — Sector breakdown & growth-rate plots from EDGAR data
  ccus_technology_comparison.py — Technology-level analysis of IEA demo projects
  IEA.py                        — CCUS capacity by sector & demo projects by capture family
  convert_txt_to_csv.py         — Helper to convert raw tab-separated files to CSV
```

## Data Sources

| Dataset | Provider | Licence |
|---------|----------|---------|
| [IEA-EDGAR CO₂](https://edgar.jrc.ec.europa.eu/report_2025) | European Commission JRC & IEA | CC BY-NC-ND 4.0. |
| [CCUS Projects Database](https://www.iea.org/data-and-statistics/data-product/ccus-projects-database) | IEA, Paris | CC BY 4.0 |
| [Clean Energy Demonstration Projects Database](https://www.iea.org/data-and-statistics/data-tools/clean-energy-demonstration-projects-database) (subsector: CCUS) | IEA, Paris | CC BY 4.0 |

### Full citations

- **IEA-EDGAR CO₂** — European Commission, Joint Research Centre (JRC) and International Energy Agency (IEA). *IEA-EDGAR CO₂, a component of the EDGAR (Emissions Database for Global Atmospheric Research) Community GHG Database version EDGAR_2025_GHG (2025), including or based on data from IEA (2024) Greenhouse Gas Emissions from Energy, as modified by the Joint Research Centre.* European Commission, JRC (Datasets), 2025. <https://edgar.jrc.ec.europa.eu/report_2025>

- **IEA CCUS Projects Database** — International Energy Agency. *CCUS Projects Database.* IEA, Paris, 2025. Licence: CC BY 4.0. <https://www.iea.org/data-and-statistics/data-product/ccus-projects-database>

- **IEA Clean Energy Demonstration Projects Database** — International Energy Agency. *Clean Energy Demonstration Projects Database.* IEA, Paris, 2025. Subsector: CCUS. Licence: CC BY 4.0. <https://www.iea.org/data-and-statistics/data-tools/clean-energy-demonstration-projects-database>

## Requirements

- Python 3
- pandas, numpy, matplotlib

## Usage

Run any script from the repository root:

```bash
python scripts/co2_emission.py
python scripts/ccus_technology_comparison.py
python scripts/IEA.py
```

Figures are saved to the corresponding `plots/` subdirectory in both PDF and PNG formats.
