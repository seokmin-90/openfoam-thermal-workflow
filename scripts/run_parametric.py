import re
import shutil
import subprocess
from pathlib import Path


def update_case_parameters(case_dir: Path, u_in: float, q_flux: float) -> None:
    u_file = case_dir / "0" / "U"
    u_text = u_file.read_text(encoding="utf-8")
    u_text = re.sub(
        r"(internalField\s+uniform\s+\()\s*[0-9.eE+-]+(\s+[0-9.eE+-]+\s+[0-9.eE+-]+\s*\))",
        rf"\g<1>{u_in}\g<2>",
        u_text,
        count=1,
    )
    u_text = re.sub(
        r"(inlet\s*\{[^}]*?value\s+uniform\s+\()\s*[0-9.eE+-]+(\s+[0-9.eE+-]+\s+[0-9.eE+-]+\s*\))",
        rf"\g<1>{u_in}\g<2>",
        u_text,
        count=1,
        flags=re.DOTALL,
    )
    u_file.write_text(u_text, encoding="utf-8")

    t_file = case_dir / "0" / "T"
    t_text = t_file.read_text(encoding="utf-8")
    t_text = re.sub(
        r"(heated_wall\s*\{[^}]*?heatFlux\s+uniform\s+)[0-9.eE+-]+(\s*;)",
        rf"\g<1>{q_flux}\g<2>",
        t_text,
        count=1,
        flags=re.DOTALL,
    )
    t_file.write_text(t_text, encoding="utf-8")


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    base_case = repo_root / "cases" / "01_channel_heated_block"
    out_root = repo_root / "results_parametric"
    out_root.mkdir(parents=True, exist_ok=True)

    u_values = [0.5, 1.0, 2.0]
    q_values = [3000.0, 5000.0]

    for u_in in u_values:
        for q_flux in q_values:
            tag = f"U_{u_in:.1f}_q_{int(q_flux)}"
            run_dir = out_root / tag
            if run_dir.exists():
                shutil.rmtree(run_dir)
            shutil.copytree(base_case, run_dir)

            update_case_parameters(run_dir, u_in, q_flux)
            print(f"[RUN] {tag} (U_in={u_in} m/s, q''={q_flux} W/m^2)")

            subprocess.run(["sh", "Allclean"], cwd=str(run_dir), check=False)
            subprocess.run(["sh", "Allrun"], cwd=str(run_dir), check=False)


if __name__ == "__main__":
    main()
