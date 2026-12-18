# -*- coding: utf-8 -*-
"""Orquestrador sequencial dos Passos 1 a 8 do Tema 8 (CICIoT2023)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def run_step(cmd: list[str]) -> None:
    print("\n>>> Executando:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Executa o pipeline completo (Passos 1–8).")
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--out-root", type=Path, default=Path("."), help="Raiz para data/processed, models e results.")
    parser.add_argument("--max-files", type=int, default=0)
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--train-mlp", action="store_true")
    parser.add_argument("--demo-synthetic", action="store_true", help="Smoke-test sintético (NUNCA usar no artigo).")
    args = parser.parse_args()

    py = sys.executable
    code_dir = Path(__file__).resolve().parent
    raw_dir = (args.out_root / "data/raw") if args.demo_synthetic else args.raw_dir
    proc_dir = args.out_root / "data/processed"
    models_dir = args.out_root / "models"
    results_dir = args.out_root / "results"

    step1 = [
        py, str(code_dir / "01_prepare_data.py"),
        "--raw-dir", str(raw_dir),
        "--out-dir", str(proc_dir),
        "--results-dir", str(results_dir),
    ]
    if args.max_files > 0:
        step1 += ["--max-files", str(args.max_files)]
    if args.demo_synthetic:
        step1.append("--demo-synthetic")
    run_step(step1)

    step2 = [
        py, str(code_dir / "02_train_models.py"),
        "--data-dir", str(proc_dir),
        "--models-dir", str(models_dir),
        "--results-dir", str(results_dir),
    ]
    if args.demo_synthetic:
        step2 += ["--rf-trees", "30", "--xgb-trees", "30"]
    if args.train_mlp:
        step2.append("--train-mlp")
    run_step(step2)

    step3 = [
        py, str(code_dir / "03_evaluate.py"),
        "--data-dir", str(proc_dir),
        "--models-dir", str(models_dir),
        "--results-dir", str(results_dir),
    ]
    if args.demo_synthetic:
        step3 += ["--loco-rf-trees", "25", "--loco-xgb-trees", "25"]
    run_step(step3)

    step4 = [
        py, str(code_dir / "04_explain_edge.py"),
        "--data-dir", str(proc_dir),
        "--models-dir", str(models_dir),
        "--results-dir", str(results_dir),
        "--top-k", str(args.top_k),
    ]
    if args.demo_synthetic:
        step4 += ["--shap-sample", "100", "--rf-shap-sample", "60", "--latency-flows", "150"]
    run_step(step4)

    print("\nPipeline completo finalizado! Resultados em:", results_dir.resolve())


if __name__ == "__main__":
    main()
