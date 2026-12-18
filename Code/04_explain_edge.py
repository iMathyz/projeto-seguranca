# -*- coding: utf-8 -*-
"""
Passos 6 e 8 do Tema 8 — Explicabilidade (SHAP TreeExplainer) e Viabilidade em Borda.

Gera automaticamente:
  - results/shap_feature_ranking.csv (importância média absoluta |SHAP| dos atributos)
  - results/shap_beeswarm_xgb.png, results/shap_bar_xgb.png, results/shap_bar_rf.png
  - results/shap_waterfall_fp.png e results/shap_waterfall_fn.png (auditoria local de erros)
  - results/metrics_edge.json e results/tabela3_edge.csv (Tabela 3 do artigo:
    Tamanho Disco MB, RAM Pico MB, Latência Média e P95 em µs/fluxo e Macro-F1)
"""

from __future__ import annotations

import argparse
import json
import os
import time
import tracemalloc
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score
from sklearn.preprocessing import RobustScaler

from utils import (
    SEED,
    get_hardware_info,
    has_package,
    load_dataframe,
    save_json,
    stratified_cap,
)


def extract_positive_shap(shap_values) -> np.ndarray:
    """Normaliza saída do TreeExplainer para matriz 2D (n_samples, n_features) da classe Ataque."""
    if isinstance(shap_values, list):
        return np.asarray(shap_values[1], dtype=np.float64)
    arr = np.asarray(shap_values, dtype=np.float64)
    if arr.ndim == 3:
        return arr[:, :, 1]
    return arr


def benchmark_model_edge(
    model,
    model_path: Path,
    X_sample: np.ndarray,
    y_true: np.ndarray,
    n_latency_flows: int = 51200,
    batch_size: int = 1024,
) -> Dict[str, object]:
    """Mede tamanho em disco (MB), pico de RAM (MB) e latência média/P95 (µs por fluxo).

    A latência primária (Tabela 3) usa lotes de 1.024 fluxos (throughput por fluxo em
    gateway, comparável à literatura como Almahaqeri et al., 2026); também registra a
    latência em chamada unitária (batch=1) no JSON para transparência de overhead Python.
    """
    disk_mb = round(os.path.getsize(model_path) / (1024 ** 2), 3)

    # Macro-F1 no conjunto de teste completo
    y_pred = model.predict(X_sample)
    macro_f1 = round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4)

    # Pico de RAM em inferência sobre janela de 10.000 fluxos
    tracemalloc.start()
    _ = model.predict(X_sample[: min(len(X_sample), 10_000)])
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    ram_peak_mb = round(peak_bytes / (1024 ** 2), 3)

    # Warm-up
    _ = model.predict(X_sample[: min(batch_size, len(X_sample))])

    # Latência por fluxo em micro-lotes (batch_size=1024, 50 rodadas)
    n_eval = min(max(n_latency_flows, batch_size * 10), len(X_sample))
    lat_batch_us: List[float] = []
    for start in range(0, n_eval, batch_size):
        chunk = X_sample[start : start + batch_size]
        if len(chunk) < min(128, len(X_sample)):
            continue
        t0 = time.perf_counter_ns()
        _ = model.predict(chunk)
        elapsed_ns = time.perf_counter_ns() - t0
        lat_batch_us.append((elapsed_ns / 1000.0) / len(chunk))

    # Latência unitária (1 fluxo por chamada — inclui overhead da API Python)
    lat_single_us: List[float] = []
    for i in range(min(100, len(X_sample))):
        chunk = X_sample[i : i + 1]
        t0 = time.perf_counter_ns()
        _ = model.predict(chunk)
        lat_single_us.append((time.perf_counter_ns() - t0) / 1000.0)

    return {
        "disk_mb": disk_mb,
        "ram_peak_mb": ram_peak_mb,
        "batch_size": batch_size,
        "latency_mean_us": round(float(np.mean(lat_batch_us)), 3),
        "latency_p95_us": round(float(np.percentile(lat_batch_us, 95)), 3),
        "latency_single_mean_us": round(float(np.mean(lat_single_us)), 3),
        "macro_f1": macro_f1,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="SHAP TreeExplainer e benchmark de borda (Passos 6 e 8).")
    parser.add_argument("--data-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--models-dir", type=Path, default=Path("models"))
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--shap-sample", type=int, default=2000, help="Amostra estratificada do teste para SHAP XGB.")
    parser.add_argument("--rf-shap-sample", type=int, default=400, help="Amostra estratificada do teste para SHAP RF.")
    parser.add_argument("--top-k", type=int, default=20, help="Quantidade k de atributos top-SHAP para modelo podado.")
    parser.add_argument("--max-train-rows", type=int, default=300_000, help="Limite estratificado ao retreinar top-k.")
    parser.add_argument("--latency-flows", type=int, default=51200, help="Fluxos avaliados na medição de latência em lote.")
    args = parser.parse_args()

    with open(args.results_dir / "split_manifest.json", "r", encoding="utf-8") as f:
        manifest = json.load(f)
    feature_cols: List[str] = manifest["feature_columns"]

    scaler = joblib.load(args.models_dir / "scaler.joblib")
    df_test = load_dataframe(args.data_dir / "test")
    X_te_df = pd.DataFrame(
        scaler.transform(df_test[feature_cols].to_numpy(dtype=np.float32)).astype(np.float32),
        columns=feature_cols,
    )
    X_te = X_te_df.to_numpy(dtype=np.float32)
    y_te_bin = df_test["label_bin"].to_numpy(dtype=np.int32)

    rf_bin_path = args.models_dir / "rf_binary.joblib"
    rf_bin = joblib.load(rf_bin_path)

    xgb_bin_path = args.models_dir / "xgb_binary.ubj"
    has_xgb = xgb_bin_path.exists() and has_package("xgboost")
    xgb_bin = None
    if has_xgb:
        from xgboost import XGBClassifier
        xgb_bin = XGBClassifier()
        xgb_bin.load_model(xgb_bin_path)

    # ------------------------------------------------------------------
    # 1. Explicabilidade SHAP (TreeExplainer) ou fallback de importância
    # ------------------------------------------------------------------
    ranking_df = None
    if has_package("shap"):
        import shap

        if has_xgb and xgb_bin is not None:
            print(f"Calculando SHAP (TreeExplainer) para XGBoost em amostra de até {args.shap_sample} fluxos...")
            X_sh, y_sh = stratified_cap(X_te_df, y_te_bin, max_rows=args.shap_sample, seed=SEED)
            explainer = shap.TreeExplainer(xgb_bin)
            sv = extract_positive_shap(explainer.shap_values(X_sh))
            mean_abs = np.abs(sv).mean(axis=0)
            ranking_df = pd.DataFrame({"feature": feature_cols, "mean_abs_shap_xgb": mean_abs}).sort_values(
                "mean_abs_shap_xgb", ascending=False
            )

            # Beeswarm global
            plt.figure(figsize=(8.8, 5.6), dpi=300)
            shap.summary_plot(sv, X_sh, max_display=15, show=False)
            plt.title("Importância Global SHAP (Beeswarm) — XGBoost")
            plt.tight_layout()
            plt.savefig(args.results_dir / "shap_beeswarm_xgb.png", dpi=300, bbox_inches="tight")
            plt.close()

            # Barras global
            plt.figure(figsize=(8.4, 5.2), dpi=300)
            shap.summary_plot(sv, X_sh, plot_type="bar", max_display=15, show=False)
            plt.title("Top-15 Atributos por |SHAP| Médio — XGBoost")
            plt.tight_layout()
            plt.savefig(args.results_dir / "shap_bar_xgb.png", dpi=300, bbox_inches="tight")
            plt.close()

            # Auditoria local (Waterfall em 1 FP e 1 FN, se existirem)
            preds_sh = xgb_bin.predict(X_sh.to_numpy(dtype=np.float32))
            base_val = explainer.expected_value
            if isinstance(base_val, (list, np.ndarray)):
                base_val = float(np.asarray(base_val).ravel()[-1])
            for err_name, cond in [
                ("fp", (y_sh == 0) & (preds_sh == 1)),
                ("fn", (y_sh == 1) & (preds_sh == 0)),
            ]:
                idxs = np.where(cond)[0]
                if len(idxs) > 0:
                    k_idx = int(idxs[0])
                    exp_local = shap.Explanation(
                        values=sv[k_idx],
                        base_values=base_val,
                        data=X_sh.iloc[k_idx].to_numpy(),
                        feature_names=feature_cols,
                    )
                    plt.figure(figsize=(8.5, 5.0), dpi=300)
                    shap.plots.waterfall(exp_local, max_display=12, show=False)
                    plt.tight_layout()
                    plt.savefig(args.results_dir / f"shap_waterfall_{err_name}.png", dpi=300, bbox_inches="tight")
                    plt.close()

        print(f"Calculando SHAP (TreeExplainer) para Random Forest em amostra de até {args.rf_shap_sample} fluxos...")
        X_sh_rf, _ = stratified_cap(X_te_df, y_te_bin, max_rows=args.rf_shap_sample, seed=SEED)
        rf_exp = shap.TreeExplainer(rf_bin)
        sv_rf = extract_positive_shap(rf_exp.shap_values(X_sh_rf, approximate=True))
        mean_abs_rf = np.abs(sv_rf).mean(axis=0)
        rf_rank = pd.DataFrame({"feature": feature_cols, "mean_abs_shap_rf": mean_abs_rf})
        if ranking_df is None:
            ranking_df = rf_rank.sort_values("mean_abs_shap_rf", ascending=False)
        else:
            ranking_df = ranking_df.merge(rf_rank, on="feature", how="left")

        plt.figure(figsize=(8.4, 5.2), dpi=300)
        shap.summary_plot(sv_rf, X_sh_rf, plot_type="bar", max_display=15, show=False)
        plt.title("Top-15 Atributos por |SHAP| Médio — Random Forest")
        plt.tight_layout()
        plt.savefig(args.results_dir / "shap_bar_rf.png", dpi=300, bbox_inches="tight")
        plt.close()
    else:
        print("[AVISO] Pacote 'shap' não instalado — usando feature_importances_ apenas como fallback de ordenação.")
        ranking_df = pd.DataFrame({
            "feature": feature_cols,
            "rf_gini_importance": rf_bin.feature_importances_,
        }).sort_values("rf_gini_importance", ascending=False)

    ranking_df.to_csv(args.results_dir / "shap_feature_ranking.csv", index=False)
    top_k = min(args.top_k, len(feature_cols))
    top_features = ranking_df["feature"].head(top_k).tolist()
    print(f"Top-{top_k} atributos selecionados: {top_features[:8]} ...")

    # ------------------------------------------------------------------
    # 2. Benchmark de Viabilidade em Borda (Tabela 3)
    # ------------------------------------------------------------------
    tabela3_rows: List[dict] = []
    edge_summary: Dict[str, object] = {
        "hardware": get_hardware_info(),
        "top_k": top_k,
        "top_features": top_features,
        "models": {},
    }

    print("Medindo custo de borda — Random Forest (46 atributos)...")
    rf_edge = benchmark_model_edge(rf_bin, rf_bin_path, X_te, y_te_bin, n_latency_flows=args.latency_flows)
    edge_summary["models"]["rf_full"] = rf_edge
    tabela3_rows.append({
        "Modelo / Configuração": f"Random Forest ({len(feature_cols)} atributos)",
        "Nº Atributos": len(feature_cols),
        "Tamanho Disco (MB)": rf_edge["disk_mb"],
        "RAM Pico (MB)": rf_edge["ram_peak_mb"],
        "Latência Média (µs/fluxo)": rf_edge["latency_mean_us"],
        "Latência P95 (µs/fluxo)": rf_edge["latency_p95_us"],
        "Macro-F1": rf_edge["macro_f1"],
    })

    if has_xgb and xgb_bin is not None:
        print("Medindo custo de borda — XGBoost (46 atributos)...")
        xgb_edge = benchmark_model_edge(xgb_bin, xgb_bin_path, X_te, y_te_bin, n_latency_flows=args.latency_flows)
        edge_summary["models"]["xgb_full"] = xgb_edge
        tabela3_rows.append({
            "Modelo / Configuração": f"XGBoost ({len(feature_cols)} atributos)",
            "Nº Atributos": len(feature_cols),
            "Tamanho Disco (MB)": xgb_edge["disk_mb"],
            "RAM Pico (MB)": xgb_edge["ram_peak_mb"],
            "Latência Média (µs/fluxo)": xgb_edge["latency_mean_us"],
            "Latência P95 (µs/fluxo)": xgb_edge["latency_p95_us"],
            "Macro-F1": xgb_edge["macro_f1"],
        })

        # Retreina XGBoost Podado (Top-k SHAP) respeitando barreira anti-vazamento
        print(f"Retreinando e medindo XGBoost Podado (Top-{top_k} SHAP)...")
        from xgboost import XGBClassifier
        df_train = load_dataframe(args.data_dir / "train")
        X_tr_k = df_train[top_features].to_numpy(dtype=np.float32)
        y_tr_8 = df_train["label_8"].to_numpy(dtype=np.int32)
        X_tr_k, y_tr_8 = stratified_cap(X_tr_k, y_tr_8, max_rows=args.max_train_rows, seed=SEED)
        y_tr_k = (y_tr_8 != 0).astype(np.int32)

        sc_k = RobustScaler()
        X_tr_ks = sc_k.fit_transform(X_tr_k).astype(np.float32)
        X_te_ks = sc_k.transform(df_test[top_features].to_numpy(dtype=np.float32)).astype(np.float32)

        n_pos = max(1, int((y_tr_k == 1).sum()))
        n_neg = max(1, int((y_tr_k == 0).sum()))
        xgb_k = XGBClassifier(
            n_estimators=150, max_depth=6, learning_rate=0.1,
            subsample=0.8, colsample_bytree=0.8, reg_alpha=0.1, reg_lambda=1.0,
            tree_method="hist", scale_pos_weight=n_neg / n_pos,
            eval_metric="logloss", n_jobs=-1, random_state=SEED,
        )
        xgb_k.fit(X_tr_ks, y_tr_k)
        xgb_k_path = args.models_dir / f"xgb_binary_top{top_k}.ubj"
        xgb_k.save_model(xgb_k_path)

        xgb_k_edge = benchmark_model_edge(xgb_k, xgb_k_path, X_te_ks, y_te_bin, n_latency_flows=args.latency_flows)
        edge_summary["models"]["xgb_pruned_topk"] = xgb_k_edge
        tabela3_rows.append({
            "Modelo / Configuração": f"XGBoost Podado (Top-{top_k} SHAP)",
            "Nº Atributos": top_k,
            "Tamanho Disco (MB)": xgb_k_edge["disk_mb"],
            "RAM Pico (MB)": xgb_k_edge["ram_peak_mb"],
            "Latência Média (µs/fluxo)": xgb_k_edge["latency_mean_us"],
            "Latência P95 (µs/fluxo)": xgb_k_edge["latency_p95_us"],
            "Macro-F1": xgb_k_edge["macro_f1"],
        })

    save_json(edge_summary, args.results_dir / "metrics_edge.json")
    pd.DataFrame(tabela3_rows).to_csv(args.results_dir / "tabela3_edge.csv", index=False)
    print("Concluído! Tabela 3 salva em:", (args.results_dir / "tabela3_edge.csv").resolve())


if __name__ == "__main__":
    main()
