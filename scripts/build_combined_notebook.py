"""Combine the five executed task notebooks into one recording-friendly notebook."""

from copy import deepcopy
from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"
OUTPUT = NOTEBOOKS / "apexplanet_all_tasks.ipynb"

TASKS = [
    ("Task 1 — Exploratory Data Analysis", "task_1_eda.ipynb"),
    ("Task 2 — SQL Analysis", "task_2_sql_analysis.ipynb"),
    ("Task 3 — Visualization and Dashboarding", "task_3_visualization.ipynb"),
    ("Task 4 — Advanced Analytics and Machine Learning", "task_4_advanced_analytics.ipynb"),
    ("Task 5 — Final Pipeline, Report and Automation", "task_5_final_pipeline.ipynb"),
]


def main() -> None:
    cells = [
        nbformat.v4.new_markdown_cell(
            """# Complete ApexPlanet Data Analytics Internship Project

**Student:** Soham Gaikwad  
**Dataset:** Tableau Sample Superstore  

This recording-friendly notebook contains all five completed internship tasks, including
their executed code, calculated outputs, charts, SQL results, modelling metrics and final
automation pipeline.
"""
        )
    ]

    metadata = {}
    for position, (title, filename) in enumerate(TASKS, start=1):
        source = nbformat.read(NOTEBOOKS / filename, as_version=4)
        if not metadata:
            metadata = deepcopy(source.metadata)
        cells.append(
            nbformat.v4.new_markdown_cell(
                f"""---

# Part {position}: {title}

Source notebook: `{filename}`
"""
            )
        )
        cells.extend(deepcopy(source.cells))

    combined = nbformat.v4.new_notebook(cells=cells, metadata=metadata)
    nbformat.validate(combined)
    nbformat.write(combined, OUTPUT)
    print(f"Created {OUTPUT} with {len(cells)} cells.")


if __name__ == "__main__":
    main()
