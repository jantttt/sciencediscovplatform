from __future__ import annotations

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def save_basic_numeric_plots(csv_path: Path, output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(csv_path)
    numeric = df.select_dtypes(include="number")
    paths: list[Path] = []
    for col in numeric.columns[:5]:
        fig = plt.figure()
        numeric[col].dropna().hist()
        plt.title(f"Distribution of {col}")
        plt.xlabel(col)
        plt.ylabel("count")
        out = output_dir / f"{csv_path.stem}_{col}_hist.png"
        fig.savefig(out, bbox_inches="tight")
        plt.close(fig)
        paths.append(out)
    return paths
