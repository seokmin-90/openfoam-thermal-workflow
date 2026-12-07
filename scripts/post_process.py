import csv
import re
from pathlib import Path


def parse_latest_surface_value(dat_file: Path) -> float | None:
    if not dat_file.exists():
        return None
    last_val = None
    for line in dat_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            try:
                last_val = float(parts[-1])
            except ValueError:
                continue
    return last_val


def parse_final_residuals(log_file: Path) -> dict[str, float | None]:
    residuals: dict[str, float | None] = {"p_rgh": None, "Ux": None, "h": None}
    if not log_file.exists():
        return residuals

    text = log_file.read_text(encoding="utf-8", errors="ignore")
    for field in ("p_rgh", "Ux", "h"):
        matches = re.findall(
            rf"Solving for {re.escape(field)}, Initial residual = ([0-9.eE+-]+)",
            text,
        )
        if matches:
            try:
                residuals[field] = float(matches[-1])
            except ValueError:
                pass
    return residuals


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    results_dir = repo_root / "results_parametric"
    output_csv = repo_root / "docs" / "parametric_summary.csv"
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    if results_dir.exists():
        for case_path in sorted(results_dir.iterdir()):
            if not case_path.is_dir():
                continue

            avg_files = list(
                case_path.glob("postProcessing/heatedWallStats/*/surfaceFieldValue.dat")
            )
            max_files = list(
                case_path.glob("postProcessing/heatedWallMaxT/*/surfaceFieldValue.dat")
            )
            log_files = list(case_path.glob("log.*"))

            t_avg = parse_latest_surface_value(avg_files[0]) if avg_files else None
            t_max = parse_latest_surface_value(max_files[0]) if max_files else None
            res = parse_final_residuals(log_files[0]) if log_files else {
                "p_rgh": None,
                "Ux": None,
                "h": None,
            }

            rows.append(
                {
                    "case": case_path.name,
                    "T_heated_avg_K": t_avg,
                    "T_heated_max_K": t_max,
                    "res_p_rgh": res["p_rgh"],
                    "res_Ux": res["Ux"],
                    "res_h": res["h"],
                }
            )

    with output_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "case",
                "T_heated_avg_K",
                "T_heated_max_K",
                "res_p_rgh",
                "res_Ux",
                "res_h",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"[DONE] Wrote summary to {output_csv} ({len(rows)} cases)")


if __name__ == "__main__":
    main()
