# Notebooks

This directory contains Jupyter notebooks for analysis and visualization.

## experiment_master.ipynb

Main notebook for:
- Loading all experiment results
- Computing aggregated metrics
- Generating publication-quality figures:
  - `success_rate.png` - Success rate by scenario
  - `duration_boxplot.png` - Duration distribution
  - `messages_bar.png` - Average messages exchanged
  - `adaptation_scatter.png` - Adaptation score vs duration
- Exporting LaTeX table: `latex_table_metrics.tex`

## Usage

```bash
jupyter notebook notebooks/experiment_master.ipynb
```

Or execute programmatically:
```bash
jupyter nbconvert --to notebook --execute notebooks/experiment_master.ipynb
```

