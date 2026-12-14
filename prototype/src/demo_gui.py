"""Read the SQLite demo and run the actual Python and Java checks."""
from pathlib import Path
import os
import sqlite3
import subprocess
import tempfile
import tkinter as tk
from tkinter import ttk

from studio import ROOT, evaluate, load_delivery, write_case


def launch():
    app = tk.Tk()
    app.title("Студия графического дизайна — проверка комплекта")
    app.geometry("1040x690")
    ui = ttk.Frame(app, padding=18)
    ui.pack(fill="both", expand=True)
    style = ttk.Style(app)
    style.configure("Treeview", rowheight=27, font=("Segoe UI", 11))
    style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))
    ttk.Label(ui, text="Проверка комплекта к сдаче", font=("Segoe UI", 21, "bold")).pack(anchor="w")
    db_path = ROOT / "db" / "design-studio.sqlite"
    attempts = ttk.Frame(ui, padding=(0, 10))
    attempts.pack(fill="x")
    status = tk.StringVar()
    ttk.Label(ui, textvariable=status, font=("Segoe UI", 12)).pack(anchor="w", pady=(1, 8))
    columns = ("slot", "expected", "received", "version")
    table = ttk.Treeview(ui, columns=columns, show="headings", height=5, selectmode="none")
    widths = (260, 240, 240, 160)
    for col, heading, width in zip(columns, ["Позиция", "Формат по спецификации",
                                            "Формат в ведомости", "Редакция файла"], widths):
        table.heading(col, text=heading)
        table.column(col, width=width, stretch=True)
    table.pack(fill="x")
    reports = ttk.Frame(ui)
    reports.pack(fill="both", expand=True, pady=(15, 0))
    outputs = []
    for side in ("Python", "Java"):
        panel = ttk.LabelFrame(reports, text=side, padding=8)
        panel.pack(side="left", fill="both", expand=True, padx=4)
        output = tk.Text(panel, font=("Consolas", 12), width=40, height=8,
                         state="disabled", wrap="word", takefocus=False, bg="white")
        output.pack(fill="both", expand=True)
        outputs.append(output)

    def set_text(widget, lines):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", "\n".join(lines))
        widget.configure(state="disabled")

    java = os.environ.get("JAVA_BIN", "java")
    javac = os.environ.get("JAVAC_BIN", "javac")
    build = tempfile.TemporaryDirectory(prefix="studio-demo-")
    compiled = False

    def show(attempt):
        nonlocal compiled
        table.delete(*table.get_children())
        try:
            with sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True) as db:
                requirements, files, approved = load_delivery(db, 1, attempt)
        except (sqlite3.Error, ValueError) as error:
            status.set(f"Ошибка чтения SQLite: {error}")
            return
        status.set(f"SQLite {sqlite3.sqlite_version}   ·   Айдентика кофейни   ·   "
                   f"Попытка {attempt}   ·   Утверждена редакция {approved}")
        for slot, fmt, version in files:
            table.insert("", "end", values=(slot, requirements.get(slot, "—"), fmt, version))
        set_text(outputs[0], evaluate(requirements, files, approved))
        try:
            if not compiled:
                subprocess.run([javac, "-encoding", "UTF-8", "-d", build.name,
                                str(ROOT / "src" / "Main.java")], capture_output=True,
                               text=True, encoding="utf-8", check=True, timeout=15)
                compiled = True
            case_path = Path(build.name) / "case.tsv"
            write_case(case_path, requirements, files, approved)
            result = subprocess.run([java, "-cp", build.name, "Main", str(case_path)],
                                    capture_output=True, text=True, encoding="utf-8",
                                    check=True, timeout=15)
            set_text(outputs[1], result.stdout.splitlines())
        except (OSError, subprocess.SubprocessError) as error:
            set_text(outputs[1], [f"Ошибка запуска Java: {error}"])

    ttk.Button(attempts, text="Попытка 1", command=lambda: show(1)).pack(side="left", padx=(0, 8))
    ttk.Button(attempts, text="Попытка 2", command=lambda: show(2)).pack(side="left")
    app.after(120, lambda: show(1))
    try:
        app.mainloop()
    finally:
        build.cleanup()


if __name__ == "__main__":
    launch()

