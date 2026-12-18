# -*- coding: utf-8 -*-
"""
Passos 1, 2 e 3 do Tema 8 — Preparação do CICIoT2023 com Barreira Anti-Vazamento.

O que este script executa:
  1. Carrega os arquivos CSV do CICIoT2023 em ordem determinística de partição.
  2. Separa os arquivos de captura em Treino / Validação / Teste ANTES de qualquer
     estatística de escalonamento ou balanceamento (Protocolo A — anti-vazamento).
  3. Limpa valores ausentes (NaN), infinitos (±Inf) e duplicatas exatas em cada partição.
  4. Mapeia os 33 ataques originais para as 7 macrocategorias + Benigno (8 classes + binário).
  5. Converte atributos numéricos para float32 e grava os conjuntos processados (.parquet).
  6. Gera relatório EDA (results/eda_summary.json), manifesto de partição
     (results/split_manifest.json) e gráfico de classes (results/eda_class_distribution.png).
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from utils import (
    CANONICAL_FEATURES_46,
    CATEGORY_NAMES,
    CATEGORY_TO_ID,
    SEED,
    detect_label_column,
    map_attack_to_category,
    save_dataframe,
    save_json,
)


def generate_synthetic_ciciot(out_raw_dir: Path, n_files: int = 10, rows_per_file: int = 600) -> List[Path]:
    """Gera CSVs sintéticos apenas para validação técnica (--demo-synthetic). NUNCA usar no artigo."""
    rng = np.random.default_rng(SEED)
    out_raw_dir.mkdir(parents=True, exist_ok=True)
    # Perfis distintos por categoria para tornar LOCO e SHAP verificáveis no smoke test
    raw_labels = [
        "BenignTraffic",
        "DDoS-ICMP_Flood",
        "DoS-UDP_Flood",
        "Mirai-greeth_flood",
        "Recon-PortScan",
        "MITM-ArpSpoofing",
        "SqlInjection",
        "DictionaryBruteForce",
    ]
    probs = [0.16, 0.36, 0.16, 0.10, 0.08, 0.06, 0.05, 0.03]
    class_centers = {
        "BenignTraffic": (0.0, 1.0),
        "DDoS-ICMP_Flood": (3.2, 1.1),
        "DoS-UDP_Flood": (2.6, 1.1),
        "Mirai-greeth_flood": (2.4, 1.2),
        "Recon-PortScan": (1.6, 1.3),
        "MITM-ArpSpoofing": (1.3, 1.3),
        "SqlInjection": (1.1, 1.2),
        "DictionaryBruteForce": (1.4, 1.2),
    }
    paths: List[Path] = []
    for fi in range(n_files):
        labels = rng.choice(raw_labels, size=rows_per_file, p=probs)
        X = rng.normal(0.0, 1.0, size=(rows_per_file, len(CANONICAL_FEATURES_46))).astype(np.float32)
        for idx, lbl in enumerate(labels):
            mu, sd = class_centers[lbl]
            # Primeiras 10 features carregam sinal de tráfego (Rate, IAT, flags TCP, Tot size)
            X[idx, :10] = rng.normal(mu, sd, size=10)
            if lbl == "Mirai-greeth_flood":
                X[idx, 4] += 2.5  # Rate
                X[idx, 22] += 2.0  # Telnet
            elif lbl == "Recon-PortScan":
                X[idx, 8] += 2.2  # syn_flag_number
            elif lbl == "SqlInjection":
                X[idx, 19] += 2.0  # HTTP
        # Injeta alguns NaN/Inf para validar rotina de limpeza
        X[0, 0] = np.nan
        X[1, 1] = np.inf
        df = pd.DataFrame(X, columns=CANONICAL_FEATURES_46)
        df["label"] = labels
        p = out_raw_dir / f"part-{fi:05d}-synthetic.csv"
        df.to_csv(p, index=False)
        paths.append(p)
    return paths


def clean_partition_files(
    files: List[Path],
    feature_cols: List[str],
    label_col: str,
    max_rows_per_file: int = 0,
) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Lê, limpa NaN/±Inf, mapeia rótulos e remove duplicatas exatas dentro de um split."""
    dfs: List[pd.DataFrame] = []
    stats = {
        "files_read": len(files),
        "rows_raw": 0,
        "rows_dropped_nan_inf": 0,
        "rows_dropped_duplicates": 0,
        "rows_final": 0,
    }
    for fp in files:
        read_kw = {"nrows": max_rows_per_file} if max_rows_per_file > 0 else {}
        df = pd.read_csv(fp, low_memory=False, **read_kw)
        stats["rows_raw"] += len(df)
        # Converte features para float32 e substitui ±Inf por NaN
        X = df[feature_cols].apply(pd.to_numeric, errors="coerce").replace([np.inf, -np.inf], np.nan)
        valid_mask = X.notna().all(axis=1) & df[label_col].notna()
        stats["rows_dropped_nan_inf"] += int((~valid_mask).sum())
        X = X.loc[valid_mask].astype(np.float32)
        raw_lbl = df.loc[valid_mask, label_col].astype(str)
        cat_lbl = raw_lbl.map(map_attack_to_category)
        out = X.copy()
        out["raw_label"] = raw_lbl.values
        out["category"] = cat_lbl.values
        out["label_8"] = cat_lbl.map(CATEGORY_TO_ID).astype(np.int8).values
        out["label_bin"] = (out["label_8"] != CATEGORY_TO_ID["Benign"]).astype(np.int8).values
        dfs.append(out)

    merged = pd.concat(dfs, ignore_index=True)
    before_dup = len(merged)
    merged = merged.drop_duplicates(subset=feature_cols + ["label_8"]).reset_index(drop=True)
    stats["rows_dropped_duplicates"] = int(before_dup - len(merged))
    stats["rows_final"] = int(len(merged))
    return merged, stats


def plot_class_distribution(counts_by_split: Dict[str, Dict[str, int]], out_png: Path) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    df_plot = pd.DataFrame(counts_by_split).reindex(CATEGORY_NAMES).fillna(0)
    fig, ax = plt.subplots(figsize=(9.5, 4.6), dpi=300)
    x = np.arange(len(CATEGORY_NAMES))
    width = 0.26
    colors = {"train": "#1F3A5F", "val": "#2E7D6F", "test": "#C05621"}
    for i, split in enumerate(("train", "val", "test")):
        vals = df_plot[split].values
        ax.bar(x + (i - 1) * width, vals, width=width, label=split.capitalize(), color=colors[split])
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(CATEGORY_NAMES, rotation=20, ha="right")
    ax.set_ylabel("Número de fluxos (escala log)")
    ax.set_title("Distribuição das 8 classes por partição (CICIoT2023 — Protocolo A)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(frameon=True)
    fig.tight_layout()
    fig.savefig(out_png, dpi=300)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Preparação anti-vazamento do CICIoT2023 (Passos 1–3).")
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"), help="Diretório com CSVs do CICIoT2023.")
    parser.add_argument("--out-dir", type=Path, default=Path("data/processed"), help="Diretório de saída dos Parquets.")
    parser.add_argument("--results-dir", type=Path, default=Path("results"), help="Diretório de saída de EDA e manifestos.")
    parser.add_argument("--max-files", type=int, default=0, help="Limita quantidade de CSVs (0 = todos).")
    parser.add_argument("--max-rows-per-file", type=int, default=0, help="Limita linhas por CSV (0 = todas).")
    parser.add_argument("--train-ratio", type=float, default=0.70, help="Proporção de partições CSV para treino.")
    parser.add_argument("--val-ratio", type=float, default=0.15, help="Proporção de partições CSV para validação.")
    parser.add_argument("--demo-synthetic", action="store_true", help="Gera CSVs sintéticos para smoke-test.")
    args = parser.parse_args()

    if args.demo_synthetic:
        print("[AVISO] Modo --demo-synthetic ativo: dados artificiais apenas para validação técnica!")
        csv_files = generate_synthetic_ciciot(args.raw_dir)
    else:
        csv_files = sorted(args.raw_dir.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(
                f"Nenhum arquivo .csv encontrado em {args.raw_dir.resolve()}.\n"
                "Baixe o CICIoT2023 em https://www.unb.ca/cic/datasets/iotdataset-2023.html "
                "e coloque os CSVs em data/raw/ (ou use --demo-synthetic para testar o ambiente)."
            )

    if args.max_files > 0:
        csv_files = csv_files[: args.max_files]
    if len(csv_files) < 3:
        raise ValueError(
            f"São necessários pelo menos 3 arquivos CSV para split sem vazamento por partição; encontrados: {len(csv_files)}."
        )

    # Detecta esquema no primeiro arquivo
    sample_cols = list(pd.read_csv(csv_files[0], nrows=2).columns)
    label_col = detect_label_column(sample_cols)
    feature_cols = [c for c in sample_cols if c != label_col]
    print(f"Esquema detectado: {len(feature_cols)} atributos numéricos | coluna de rótulo: {label_col!r}")

    # BARREIRA ANTI-VAZAMENTO: separação contígua por arquivo de partição (ordem temporal/captura)
    n_total = len(csv_files)
    n_train = max(1, int(round(n_total * args.train_ratio)))
    n_val = max(1, int(round(n_total * args.val_ratio)))
    if n_train + n_val >= n_total:
        n_train = max(1, n_total - 2)
        n_val = 1

    split_files = {
        "train": csv_files[:n_train],
        "val": csv_files[n_train : n_train + n_val],
        "test": csv_files[n_train + n_val :],
    }
    print(
        f"Split por partição ({n_total} arquivos): "
        f"train={len(split_files['train'])}, val={len(split_files['val'])}, test={len(split_files['test'])}"
    )

    eda_summary: Dict[str, object] = {
        "seed": SEED,
        "demo_synthetic": bool(args.demo_synthetic),
        "n_features": len(feature_cols),
        "feature_columns": feature_cols,
        "label_column": label_col,
        "splits": {},
        "class_distribution": {},
    }
    manifest: Dict[str, object] = {
        "protocol": "Protocolo A — Split contíguo por arquivo/partição (barreira anti-vazamento)",
        "seed": SEED,
        "demo_synthetic": bool(args.demo_synthetic),
        "feature_columns": feature_cols,
        "files": {k: [f.name for f in v] for k, v in split_files.items()},
    }

    counts_by_split: Dict[str, Dict[str, int]] = {}
    for split_name, flist in split_files.items():
        print(f"Processando partição '{split_name}' ({len(flist)} arquivos)...")
        df_clean, st = clean_partition_files(
            flist, feature_cols=feature_cols, label_col=label_col, max_rows_per_file=args.max_rows_per_file
        )
        saved_path = save_dataframe(df_clean, args.out_dir / split_name)
        st["saved_file"] = str(saved_path)
        st["binary_attack_pct"] = round(float(df_clean["label_bin"].mean() * 100.0), 3)
        eda_summary["splits"][split_name] = st
        cls_counts = {c: int((df_clean["category"] == c).sum()) for c in CATEGORY_NAMES}
        counts_by_split[split_name] = cls_counts
        eda_summary["class_distribution"][split_name] = cls_counts
        print(
            f"  -> {split_name}: {st['rows_final']:,} linhas finais "
            f"(removidos NaN/Inf={st['rows_dropped_nan_inf']:,}, dup={st['rows_dropped_duplicates']:,}) -> {saved_path}"
        )

    save_json(eda_summary, args.results_dir / "eda_summary.json")
    save_json(manifest, args.results_dir / "split_manifest.json")
    plot_class_distribution(counts_by_split, args.results_dir / "eda_class_distribution.png")
    print("Concluído! Artefatos salvos em:", args.results_dir.resolve())


if __name__ == "__main__":
    main()
