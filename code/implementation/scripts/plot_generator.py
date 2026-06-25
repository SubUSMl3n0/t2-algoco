from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt


FILENAME_PATTERN = re.compile(
    r"^measurements_(\d+)_(\d+)_(brute-force|dynamic-programming|greedy1|greedy2)\.txt$"
)

PROFILE_VALUES = ["1", "2", "3"]
PROFILE_LABELS = {
    "1": "perfil 1 - recursos ajustados",
    "2": "perfil 2 - bonos altos",
    "3": "perfil 3 - mixto",
}
TIER_VALUES = ["pequeno", "mediano", "grande"]
TIER_LABELS = {
    "pequeno": "n pequeno (3, 5, 8)",
    "mediano": "n mediano (20, 40, 80)",
    "grande": "n grande (100, 150, 200)",
}
TIER_NS = {
    "pequeno": ["3", "5", "8"],
    "mediano": ["20", "40", "80"],
    "grande": ["100", "150", "200"],
}
ALGORITHM_VALUES = ["brute-force", "dynamic-programming", "greedy1", "greedy2"]
ALGORITHM_LABELS = {
    "brute-force": "Fuerza Bruta",
    "dynamic-programming": "DP",
    "greedy1": "Greedy 1",
    "greedy2": "Greedy 2",
}
TIME_LABEL = "Tiempo (s)"
MEMORY_LABEL = "Memoria (KB)"
TIME_COLOR = "#57c7ff"
MEMORY_COLOR = "#ff9f43"


@dataclass
class Measurement:
    n: int
    profile: str
    algorithm: str
    time_sec: float
    memory_kb: float


def parse_filename(file_name: str) -> tuple[int, str, str] | None:
    match = FILENAME_PATTERN.match(file_name)
    if not match:
        return None

    n = int(match.group(1))
    profile = match.group(2)
    algorithm = match.group(3)
    return n, profile, algorithm


def load_measurements(measurements_dir: Path) -> tuple[list[Measurement], list[str], list[str]]:
    measurements: list[Measurement] = []
    skipped_files: list[str] = []
    failed_files: list[str] = []

    for file_path in sorted(measurements_dir.glob("*.txt")):
        parsed = parse_filename(file_path.name)
        if parsed is None:
            skipped_files.append(file_path.name)
            continue

        try:
            lines = [
                line.strip()
                for line in file_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            if len(lines) < 2:
                raise ValueError("expected 2 non-empty lines")

            time_sec = float(lines[0])
            memory_kb = float(lines[1])
        except (OSError, ValueError) as exc:
            failed_files.append(f"{file_path.name}: {exc}")
            continue

        n, profile, algorithm = parsed
        measurements.append(
            Measurement(
                n=n,
                profile=profile,
                algorithm=algorithm,
                time_sec=time_sec,
                memory_kb=memory_kb,
            )
        )

    return measurements, skipped_files, failed_files


def build_lookup(measurements: list[Measurement]) -> dict[tuple[int, str, str], Measurement]:
    lookup: dict[tuple[int, str, str], Measurement] = {}
    for item in measurements:
        key = (item.n, item.profile, item.algorithm)
        lookup[key] = item
    return lookup


def tier_for_n(n: int) -> str | None:
    n_text = str(n)
    for tier, values in TIER_NS.items():
        if n_text in values:
            return tier
    return None


def collect_series_for_n(
    lookup: dict[tuple[int, str, str], Measurement],
    profile: str,
    tier: str,
    n_value: str,
    algo_positions: dict[str, int],
    n_offsets: dict[str, float],
) -> tuple[list[float], list[float], list[float]]:
    x_values: list[float] = []
    y_time: list[float] = []
    y_memory: list[float] = []

    n_int = int(n_value)
    for algorithm in ALGORITHM_VALUES:
        measurement = lookup.get((n_int, profile, algorithm))
        if measurement is None:
            continue

        x_values.append(algo_positions[algorithm] + n_offsets[n_value])
        y_time.append(measurement.time_sec)
        y_memory.append(measurement.memory_kb)

    return x_values, y_time, y_memory


def draw_n_bars(
    axis: plt.Axes,
    x_values: list[float],
    y_values: list[float],
    n_value: str,
    color: str,
    n_hatches: dict[str, str],
) -> None:
    if not x_values:
        return

    axis.bar(
        x_values,
        y_values,
        width=0.18,
        color=color,
        edgecolor="black",
        linewidth=0.8,
        hatch=n_hatches[n_value],
        label=f"n={n_value}",
    )


def style_axes(
    ax_time: plt.Axes,
    ax_memory: plt.Axes,
    tier: str,
    is_last_row: bool,
) -> None:
    tick_positions = list(range(len(ALGORITHM_VALUES)))
    tick_labels = [ALGORITHM_LABELS[algorithm] for algorithm in ALGORITHM_VALUES]

    for axis in (ax_time, ax_memory):
        axis.set_xticks(tick_positions)
        axis.set_xticklabels(tick_labels, rotation=15, ha="right")
        axis.grid(True, linestyle="--", alpha=0.3)

    ax_time.set_title(f"{TIER_LABELS[tier]} | Tiempo", fontsize=11)
    ax_time.set_ylabel(TIME_LABEL)
    ax_memory.set_title(f"{TIER_LABELS[tier]} | Memoria", fontsize=11)
    ax_memory.set_ylabel(MEMORY_LABEL)

    if is_last_row:
        ax_time.set_xlabel("Algoritmo")
        ax_memory.set_xlabel("Algoritmo")

    ax_time.legend(loc="best", fontsize=9)
    ax_memory.legend(loc="best", fontsize=9)


def plot_by_profile(measurements: list[Measurement], plots_dir: Path) -> list[Path]:
    lookup = build_lookup(measurements)
    created_plots: list[Path] = []

    n_offsets = {"3": -0.2, "5": 0.0, "8": 0.2, "20": -0.2, "40": 0.0, "80": 0.2, "100": -0.2, "150": 0.0, "200": 0.2}
    n_hatches = {
        "3": "//",
        "5": "xx",
        "8": "..",
        "20": "//",
        "40": "xx",
        "80": "..",
        "100": "//",
        "150": "xx",
        "200": "..",
    }
    algo_positions = {algo: idx for idx, algo in enumerate(ALGORITHM_VALUES)}

    for profile in PROFILE_VALUES:
        fig, axes = plt.subplots(nrows=3, ncols=2, figsize=(14, 11), constrained_layout=True)
        fig.suptitle(
            f"Comparacion de algoritmos para {PROFILE_LABELS[profile]}",
            fontsize=16,
        )

        for row_index, tier in enumerate(TIER_VALUES):
            ax_time = axes[row_index][0]
            ax_memory = axes[row_index][1]

            for n_value in TIER_NS[tier]:
                x_values, y_time, y_memory = collect_series_for_n(
                    lookup,
                    profile,
                    tier,
                    n_value,
                    algo_positions,
                    n_offsets,
                )
                draw_n_bars(ax_time, x_values, y_time, n_value, TIME_COLOR, n_hatches)
                draw_n_bars(ax_memory, x_values, y_memory, n_value, MEMORY_COLOR, n_hatches)

            style_axes(ax_time, ax_memory, tier, row_index == len(TIER_VALUES) - 1)

        output_path = plots_dir / f"animarathon_plots_perfil_{profile}.png"
        fig.savefig(output_path, dpi=180)
        plt.close(fig)
        created_plots.append(output_path)

    return created_plots


def plot_by_n(measurements: list[Measurement], plots_dir: Path) -> list[Path]:
    lookup = build_lookup(measurements)
    created_plots: list[Path] = []
    algo_positions = {algo: idx for idx, algo in enumerate(ALGORITHM_VALUES)}

    sizes = sorted({item.n for item in measurements})
    for n in sizes:
        fig, axes = plt.subplots(nrows=3, ncols=2, figsize=(14, 11), constrained_layout=True)
        fig.suptitle(f"Comparacion de algoritmos para n={n}", fontsize=16)

        for row_index, profile in enumerate(PROFILE_VALUES):
            ax_time = axes[row_index][0]
            ax_memory = axes[row_index][1]

            x_values: list[float] = []
            y_time: list[float] = []
            y_memory: list[float] = []

            for algorithm in ALGORITHM_VALUES:
                measurement = lookup.get((n, profile, algorithm))
                if measurement is None:
                    continue
                x_values.append(float(algo_positions[algorithm]))
                y_time.append(measurement.time_sec)
                y_memory.append(measurement.memory_kb)

            if x_values:
                ax_time.bar(
                    x_values,
                    y_time,
                    width=0.6,
                    color=TIME_COLOR,
                    edgecolor="black",
                    linewidth=0.8,
                )
                ax_memory.bar(
                    x_values,
                    y_memory,
                    width=0.6,
                    color=MEMORY_COLOR,
                    edgecolor="black",
                    linewidth=0.8,
                )

            tick_positions = [
                idx for idx, algo in enumerate(ALGORITHM_VALUES) if (n, profile, algo) in lookup
            ]
            tick_labels = [
                ALGORITHM_LABELS[algo]
                for algo in ALGORITHM_VALUES
                if (n, profile, algo) in lookup
            ]

            for axis in (ax_time, ax_memory):
                if tick_positions:
                    axis.set_xticks(tick_positions)
                    axis.set_xticklabels(tick_labels, rotation=15, ha="right")
                axis.grid(True, linestyle="--", alpha=0.3)

            ax_time.set_title(f"{PROFILE_LABELS[profile]} | Tiempo", fontsize=11)
            ax_time.set_ylabel(TIME_LABEL)
            ax_memory.set_title(f"{PROFILE_LABELS[profile]} | Memoria", fontsize=11)
            ax_memory.set_ylabel(MEMORY_LABEL)

            if row_index == len(PROFILE_VALUES) - 1:
                ax_time.set_xlabel("Algoritmo")
                ax_memory.set_xlabel("Algoritmo")

        output_path = plots_dir / f"animarathon_plots_n_{n}.png"
        fig.savefig(output_path, dpi=180)
        plt.close(fig)
        created_plots.append(output_path)

    return created_plots


def compute_average_summary(
    measurements: list[Measurement],
) -> dict[int, dict[str, tuple[float, float]]]:
    summary: dict[int, dict[str, tuple[float, float]]] = {}
    for n in sorted({item.n for item in measurements}):
        summary[n] = {}
        for algorithm in ALGORITHM_VALUES:
            filtered = [m for m in measurements if m.n == n and m.algorithm == algorithm]
            if not filtered:
                continue

            avg_time = sum(m.time_sec for m in filtered) / len(filtered)
            avg_memory = sum(m.memory_kb for m in filtered) / len(filtered)
            summary[n][algorithm] = (avg_time, avg_memory)

    return summary


def plot_average_summary_by_n(
    summary: dict[int, dict[str, tuple[float, float]]],
    plots_dir: Path,
) -> list[Path]:
    created_plots: list[Path] = []

    for n, algo_values in summary.items():
        algorithms = [algo for algo in ALGORITHM_VALUES if algo in algo_values]
        if not algorithms:
            continue

        x_positions = list(range(len(algorithms)))
        times = [algo_values[algorithm][0] for algorithm in algorithms]
        memories = [algo_values[algorithm][1] for algorithm in algorithms]
        labels = [ALGORITHM_LABELS[algorithm] for algorithm in algorithms]

        fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(12, 4.8), constrained_layout=True)
        fig.suptitle(f"Resumen promedio para n={n}", fontsize=14)

        axes[0].bar(x_positions, times, width=0.6, color=TIME_COLOR, edgecolor="black", linewidth=0.8)
        axes[0].set_title("Tiempo promedio")
        axes[0].set_xticks(x_positions)
        axes[0].set_xticklabels(labels, rotation=15, ha="right")
        axes[0].set_xlabel("Algoritmo")
        axes[0].set_ylabel(TIME_LABEL)
        axes[0].grid(True, linestyle="--", alpha=0.3, axis="y")

        axes[1].bar(x_positions, memories, width=0.6, color=MEMORY_COLOR, edgecolor="black", linewidth=0.8)
        axes[1].set_title("Memoria promedio")
        axes[1].set_xticks(x_positions)
        axes[1].set_xticklabels(labels, rotation=15, ha="right")
        axes[1].set_xlabel("Algoritmo")
        axes[1].set_ylabel(MEMORY_LABEL)
        axes[1].grid(True, linestyle="--", alpha=0.3, axis="y")

        output_path = plots_dir / f"animarathon_summary_n_{n}.png"
        fig.savefig(output_path, dpi=180)
        plt.close(fig)
        created_plots.append(output_path)

    return created_plots


def should_create_combined_summary(summary: dict[int, dict[str, tuple[float, float]]]) -> bool:
    return len(summary) > 1


def plot_combined_average_summary(
    summary: dict[int, dict[str, tuple[float, float]]],
    plots_dir: Path,
) -> Path | None:
    sizes = sorted(summary.keys())
    if not sizes:
        return None

    fig, axes = plt.subplots(
        nrows=len(sizes),
        ncols=2,
        figsize=(12, 3.8 * len(sizes)),
        constrained_layout=True,
    )
    fig.suptitle("Resumen promedio combinado por n", fontsize=16)

    if len(sizes) == 1:
        axes = [axes]

    for row_index, n in enumerate(sizes):
        algo_values = summary[n]
        algorithms = [algo for algo in ALGORITHM_VALUES if algo in algo_values]
        if not algorithms:
            continue

        x_positions = list(range(len(algorithms)))
        times = [algo_values[algorithm][0] for algorithm in algorithms]
        memories = [algo_values[algorithm][1] for algorithm in algorithms]
        labels = [ALGORITHM_LABELS[algorithm] for algorithm in algorithms]

        ax_time = axes[row_index][0]
        ax_memory = axes[row_index][1]

        ax_time.bar(x_positions, times, width=0.6, color=TIME_COLOR, edgecolor="black", linewidth=0.8)
        ax_time.set_title(f"n={n} | Tiempo promedio")
        ax_time.set_xticks(x_positions)
        ax_time.set_xticklabels(labels, rotation=15, ha="right")
        ax_time.set_ylabel(TIME_LABEL)
        ax_time.grid(True, linestyle="--", alpha=0.3, axis="y")

        ax_memory.bar(x_positions, memories, width=0.6, color=MEMORY_COLOR, edgecolor="black", linewidth=0.8)
        ax_memory.set_title(f"n={n} | Memoria promedio")
        ax_memory.set_xticks(x_positions)
        ax_memory.set_xticklabels(labels, rotation=15, ha="right")
        ax_memory.set_ylabel(MEMORY_LABEL)
        ax_memory.grid(True, linestyle="--", alpha=0.3, axis="y")

        if row_index == len(sizes) - 1:
            ax_time.set_xlabel("Algoritmo")
            ax_memory.set_xlabel("Algoritmo")

    output_path = plots_dir / "animarathon_summary_all_n.png"
    fig.savefig(output_path, dpi=180)
    plt.close(fig)
    return output_path


def print_average_summary(measurements: list[Measurement]) -> None:
    print("\nResumen de promedios por n y algoritmo")
    summary = compute_average_summary(measurements)
    for n in sorted(summary.keys()):
        print(f"\nn={n}:")
        for algorithm in ALGORITHM_VALUES:
            if algorithm not in summary[n]:
                print(f"  - {ALGORITHM_LABELS[algorithm]}: sin datos")
                continue

            avg_time, avg_memory = summary[n][algorithm]
            print(
                f"  - {ALGORITHM_LABELS[algorithm]}: "
                f"tiempo_promedio={avg_time:.6f} s | memoria_promedio={avg_memory:.2f} KB"
            )


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    implementation_dir = script_dir.parent
    measurements_dir = implementation_dir / "data" / "measurements"
    plots_dir = implementation_dir / "data" / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    measurements, skipped_files, failed_files = load_measurements(measurements_dir)
    if not measurements:
        print("No se encontraron mediciones validas para graficar.")
        if skipped_files:
            print(f"Archivos ignorados por formato: {len(skipped_files)}")
        if failed_files:
            print(f"Archivos con error de lectura: {len(failed_files)}")
        return

    created_profile_plots = plot_by_profile(measurements, plots_dir)
    created_n_plots = plot_by_n(measurements, plots_dir)
    summary = compute_average_summary(measurements)
    created_summary_plots = plot_average_summary_by_n(summary, plots_dir)
    combined_summary_plot = None
    if should_create_combined_summary(summary):
        combined_summary_plot = plot_combined_average_summary(summary, plots_dir)

    print(f"Mediciones leidas: {len(measurements)}")
    print(f"Archivos ignorados por nombre: {len(skipped_files)}")
    print(f"Archivos con error de lectura: {len(failed_files)}")
    if failed_files:
        print("Detalle de errores:")
        for item in failed_files:
            print(f"  - {item}")

    print("Plots por perfil generados:")
    for plot_file in created_profile_plots:
        print(f"  - {plot_file}")

    print("Plots por n generados:")
    for plot_file in created_n_plots:
        print(f"  - {plot_file}")

    print("Plots de resumen generados:")
    for plot_file in created_summary_plots:
        print(f"  - {plot_file}")
    if combined_summary_plot is not None:
        print("Plot de resumen combinado generado:")
        print(f"  - {combined_summary_plot}")

    print_average_summary(measurements)


if __name__ == "__main__":
    main()
