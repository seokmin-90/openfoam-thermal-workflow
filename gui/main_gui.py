import re
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, scrolledtext, ttk


class OpenFOAMThermalGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("OpenFOAM Thermal Workflow GUI")
        self.root.geometry("760x560")

        self.repo_root = Path(__file__).resolve().parent.parent
        self.case_dir = self.repo_root / "cases" / "01_channel_heated_block"

        self._build_ui()
        self._load_current_values()

    def _build_ui(self) -> None:
        pad = {"padx": 10, "pady": 6}

        info_frame = ttk.LabelFrame(self.root, text="Target Case")
        info_frame.pack(fill="x", **pad)

        ttk.Label(info_frame, text=f"Case Path: {self.case_dir}").pack(
            anchor="w", padx=8, pady=6
        )

        param_frame = ttk.LabelFrame(self.root, text="Simulation Parameters")
        param_frame.pack(fill="x", **pad)

        ttk.Label(param_frame, text="Inlet Velocity U_in [m/s]:").grid(
            row=0, column=0, sticky="w", padx=8, pady=6
        )
        self.u_in_var = tk.StringVar(value="1.0")
        ttk.Entry(param_frame, textvariable=self.u_in_var, width=16).grid(
            row=0, column=1, sticky="w", padx=8, pady=6
        )

        ttk.Label(param_frame, text="Heated Wall Heat Flux q'' [W/m^2]:").grid(
            row=0, column=2, sticky="w", padx=8, pady=6
        )
        self.q_flux_var = tk.StringVar(value="5000")
        ttk.Entry(param_frame, textvariable=self.q_flux_var, width=16).grid(
            row=0, column=3, sticky="w", padx=8, pady=6
        )

        ttk.Label(param_frame, text="End Time / Iterations:").grid(
            row=1, column=0, sticky="w", padx=8, pady=6
        )
        self.end_time_var = tk.StringVar(value="1000")
        ttk.Entry(param_frame, textvariable=self.end_time_var, width=16).grid(
            row=1, column=1, sticky="w", padx=8, pady=6
        )

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", **pad)

        ttk.Button(
            btn_frame, text="Reload from Case", command=self._load_current_values
        ).pack(side="left", padx=4)
        ttk.Button(
            btn_frame, text="Apply to Case", command=self._apply_parameters
        ).pack(side="left", padx=4)
        ttk.Button(
            btn_frame, text="Run Case (Allrun)", command=self._run_case_async
        ).pack(side="left", padx=4)
        ttk.Button(
            btn_frame, text="Clean Case (Allclean)", command=self._clean_case
        ).pack(side="left", padx=4)

        log_frame = ttk.LabelFrame(self.root, text="Execution Log")
        log_frame.pack(fill="both", expand=True, **pad)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=16, state="disabled")
        self.log_text.pack(fill="both", expand=True, padx=6, pady=6)

    def _append_log(self, message: str) -> None:
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _load_current_values(self) -> None:
        try:
            u_file = self.case_dir / "0" / "U"
            t_file = self.case_dir / "0" / "T"
            ctrl_file = self.case_dir / "system" / "controlDict"

            if u_file.exists():
                text = u_file.read_text(encoding="utf-8")
                match = re.search(
                    r"inlet\s*\{[^}]*?value\s+uniform\s+\(\s*([0-9.eE+-]+)",
                    text,
                    re.DOTALL,
                )
                if match:
                    self.u_in_var.set(match.group(1))

            if t_file.exists():
                text = t_file.read_text(encoding="utf-8")
                match = re.search(
                    r"heated_wall\s*\{[^}]*?heatFlux\s+uniform\s+([0-9.eE+-]+)",
                    text,
                    re.DOTALL,
                )
                if match:
                    self.q_flux_var.set(match.group(1))

            if ctrl_file.exists():
                text = ctrl_file.read_text(encoding="utf-8")
                match = re.search(r"\bendTime\s+([0-9.eE+-]+)\s*;", text)
                if match:
                    self.end_time_var.set(match.group(1))

            self._append_log("[INFO] Loaded current parameters from case dictionaries.")
        except Exception as exc:
            messagebox.showerror("Load Error", str(exc))

    def _apply_parameters(self) -> None:
        try:
            u_in = float(self.u_in_var.get())
            q_flux = float(self.q_flux_var.get())
            end_time = self.end_time_var.get().strip()
            float(end_time)
        except ValueError:
            messagebox.showwarning("Invalid Input", "Please enter valid numeric values.")
            return

        try:
            u_file = self.case_dir / "0" / "U"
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

            t_file = self.case_dir / "0" / "T"
            t_text = t_file.read_text(encoding="utf-8")
            t_text = re.sub(
                r"(heated_wall\s*\{[^}]*?heatFlux\s+uniform\s+)[0-9.eE+-]+(\s*;)",
                rf"\g<1>{q_flux}\g<2>",
                t_text,
                count=1,
                flags=re.DOTALL,
            )
            t_file.write_text(t_text, encoding="utf-8")

            ctrl_file = self.case_dir / "system" / "controlDict"
            ctrl_text = ctrl_file.read_text(encoding="utf-8")
            ctrl_text = re.sub(
                r"(\bendTime\s+)[0-9.eE+-]+(\s*;)",
                rf"\g<1>{end_time}\g<2>",
                ctrl_text,
                count=1,
            )
            ctrl_file.write_text(ctrl_text, encoding="utf-8")

            self._append_log(
                f"[APPLIED] U_in={u_in} m/s, q''={q_flux} W/m^2, endTime={end_time}"
            )
        except Exception as exc:
            messagebox.showerror("Apply Error", str(exc))

    def _run_script(self, script_name: str) -> None:
        script_path = self.case_dir / script_name
        if not script_path.exists():
            self.root.after(0, self._append_log, f"[ERROR] Missing {script_path}")
            return

        self.root.after(0, self._append_log, f"[RUN] Executing {script_name}...")
        proc = subprocess.Popen(
            ["sh", str(script_path)],
            cwd=str(self.case_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            self.root.after(0, self._append_log, line.rstrip())
        proc.wait()
        self.root.after(
            0, self._append_log, f"[DONE] {script_name} exited with code {proc.returncode}"
        )

    def _run_case_async(self) -> None:
        self._apply_parameters()
        threading.Thread(target=self._run_script, args=("Allrun",), daemon=True).start()

    def _clean_case(self) -> None:
        threading.Thread(
            target=self._run_script, args=("Allclean",), daemon=True
        ).start()


def main() -> None:
    root = tk.Tk()
    app = OpenFOAMThermalGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
