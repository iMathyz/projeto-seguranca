# -*- coding: utf-8 -*-
"""
Passos 5 e 7 do Tema 8 — Avaliação (Protocolo A) e Generalização LOCO (Protocolo B).

Gera automaticamente:
  - results/metrics_protocolo_a.json e results/tabela1_protocolo_a.csv (Tabela 1 do artigo)
  - results/cm_binary_*.png, results/cm_multiclass_*.png e results/curves_binary.png
  - results/metrics_loco.json, results/tabela2_loco.csv (Tabela 2 do artigo)
    e results/loco_degradation.png
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.preprocessing import RobustScaler, label_binarize

from utils import (
    CATEGORY_NAMES,
    CATEGORY_TO_ID,
    LOCO_CATEGORIES,
    SEED,
    has_package,
    load_dataframe,
    save_json,
    stratified_cap,
)


def compute_binary_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray) -> Dict[str, float]:
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()
    fpr = (fp / (fp + tn)) if (fp + tn) > 0 else 0.0
    return {
        "accuracy_pct": round(float(accuracy_score(y_true, y_pred) * 100.0), 3),
        "precision_pct": round(float(precision_score(y_true, y_pred, zero_division=0) * 100.0), 3),
        "recall_pct": round(float(recall_score(y_true, y_pred, zero_division=0) * 100.0), 3),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "f1_attack": round(float(f1_score(y_true, y_pred, pos_label=1, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "pr_auc": round(float(average_precision_score(y_true, y_prob)), 4),
        "fpr_pct": round(float(fpr * 100.0), 3),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
    }


def compute_multiclass_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray) -> Dict[str, object]:
    n_cls = len(CATEGORY_NAMES)
    cm = confusion_matrix(y_true, y_pred, labels=list(range(n_cls)))
    # FPR para classe Benigno (0) confundida com ataque
    benign_total = cm[0].sum()
    fpr_benign = ((benign_total - cm[0, 0]) / benign_total) if benign_total > 0 else 0.0

    present = np.unique(y_true)
    y_bin = label_binarize(y_true, classes=list(range(n_cls)))
    pr_aucs = []
    roc_aucs = []
    for c in present:
        if y_bin[:, c].sum() > 0 and y_bin[:, c].sum() < len(y_true):
            pr_aucs.append(average_precision_score(y_bin[:, c], y_prob[:, c]))
            roc_aucs.append(roc_auc_score(y_bin[:, c], y_prob[:, c]))

    return {
        "accuracy_pct": round(float(accuracy_score(y_true, y_pred) * 100.0), 3),
        "precision_pct": round(float(precision_score(y_true, y_pred, average="macro", zero_division=0) * 100.0), 3),
        "recall_pct": round(float(recall_score(y_true, y_pred, average="macro", zero_division=0) * 100.0), 3),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "roc_auc": round(float(np.mean(roc_aucs)) if roc_aucs else 0.0, 4),
        "pr_auc": round(float(np.mean(pr_aucs)) if pr_aucs else 0.0, 4),
        "fpr_pct": round(float(fpr_benign * 100.0), 3),
        "per_class_report": classification_report(
            y_true, y_pred, labels=list(range(n_cls)), target_names=CATEGORY_NAMES, output_dict=True, zero_division=0
        ),
    }


def plot_confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray, labels: List[str], title: str, out_png: Path) -> None:
    cm = confusion_matrix(y_true, y_pred, labels=list(range(len(labels))), normalize="true")
    fig, ax = plt.subplots(figsize=(6.2 if len(labels) == 2 else 8.2, 5.2 if len(labels) == 2 else 6.8), dpi=300)
    im = ax.imshow(cm, interpolation="nearest", cmap="Blues", vmin=0.0, vmax=1.0)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set(
        xticks=np.arange(len(labels)),
        yticks=np.arange(len(labels)),
        xticklabels=labels,
        yticklabels=labels,
        ylabel="Classe Real",
        xlabel="Classe Predita",
        title=title,
    )
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            val = cm[i, j]
            ax.text(j, i, f"{val*100:.1f}%", ha="center", va="center",
                    color="white" if val > 0.5 else "black", fontsize=8)
    fig.tight_layout()
    fig.savefig(out_png, dpi=300)
    plt.close(fig)


def plot_binary_curves(curves: Dict[str, Tuple[np.ndarray, np.ndarray]], out_png: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4), dpi=300)
    for name, (y_true, y_prob) in curves.items():
        fpr, tpr, _ = roc_curve(y_true, y_prob)
        roc_a = roc_auc_score(y_true, y_prob)
        ax1.plot(fpr, tpr, lw=1.8, label=f"{name} (AUC={roc_a:.4f})")

        prec, rec, _ = precision_recall_curve(y_true, y_prob)
        pr_a = average_precision_score(y_true, y_prob)
        ax2.plot(rec, prec, lw=1.8, label=f"{name} (PR-AUC={pr_a:.4f})")

    ax1.plot([0, 1], [0, 1], "k--", lw=1.0, alpha=0.5)
    ax1.set_title("Curva ROC — Classificação Binária")
    ax1.set_xlabel("Taxa de Falsos Positivos (FPR)")
    ax1.set_ylabel("Sensibilidade (Recall / TPR)")
    ax1.grid(alpha=0.3)
    ax1.legend(loc="lower right")

    ax2.set_title("Curva Precision-Recall — Classificação Binária")
    ax2.set_xlabel("Recall")
    ax2.set_ylabel("Precisão")
    ax2.grid(alpha=0.3)
    ax2.legend(loc="lower left")

    fig.tight_layout()
    fig.savefig(out_png, dpi=300)
    plt.close(fig)


def plot_loco_degradation(loco_df: pd.DataFrame, out_png: Path) -> None:
    if loco_df.empty:
        return
    fig, ax = plt.subplots(figsize=(8.8, 4.6), dpi=300)
    models = loco_df["Modelo"].unique()
    cats = loco_df["Categoria Retida no Treino"].unique()
    x = np.arange(len(cats))
    width = 0.35 if len(models) > 1 else 0.45
    palette = ["#1F3A5F", "#2E7D6F", "#C05621"]
    for i, m in enumerate(models):
        sub = loco_df[loco_df["Modelo"] == m].set_index("Categoria Retida no Treino").reindex(cats)
        offset = (i - (len(models) - 1) / 2) * width
        ax.bar(x + offset, sub["Recall Não Visto (%)"].values, width=width, label=f"{m} (Não visto)", color=palette[i % len(palette)])
    ax.set_xticks(x)
    ax.set_xticklabels(cats)
    ax.set_ylim(0, 105)
    ax.set_ylabel("Recall na categoria não vista (%)")
    ax.set_title("Generalização para Ataques Não Vistos (Protocolo B – LOCO)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_png, dpi=300)
    plt.close(fig)


def run_loco_protocol(
    df_train: pd.DataFrame,
    df_test: pd.DataFrame,
    feature_cols: List[str],
    known_recall_by_model_cat: Dict[Tuple[str, str], float],
    max_train_rows: int,
    rf_trees: int,
    xgb_trees: int,
) -> Tuple[List[dict], pd.DataFrame]:
    """Protocolo B (LOCO): remove 1 categoria inteira do treino e testa na categoria retida + Benigno."""
    rows: List[dict] = []
    use_xgb = has_package("xgboost")
    if use_xgb:
        from xgboost import XGBClassifier

    for cat in LOCO_CATEGORIES:
        cat_id = CATEGORY_TO_ID[cat]
        mask_test = df_test["label_8"].isin([0, cat_id])
        df_te_sub = df_test.loc[mask_test]
        if (df_te_sub["label_8"] == cat_id).sum() == 0 or (df_te_sub["label_8"] == 0).sum() == 0:
            print(f"[LOCO] Categoria '{cat}' ausente no teste; pulando.")
            continue

        # Remove 100% da categoria retida do conjunto de treinamento
        df_tr_sub = df_train.loc[df_train["label_8"] != cat_id]
        X_tr_raw = df_tr_sub[feature_cols].to_numpy(dtype=np.float32)
        y_tr_8 = df_tr_sub["label_8"].to_numpy(dtype=np.int32)
        X_tr_raw, y_tr_8 = stratified_cap(X_tr_raw, y_tr_8, max_rows=max_train_rows, seed=SEED)
        y_tr_bin = (y_tr_8 != 0).astype(np.int32)

        X_te_raw = df_te_sub[feature_cols].to_numpy(dtype=np.float32)
        y_te_bin = (df_te_sub["label_8"].to_numpy(dtype=np.int32) == cat_id).astype(np.int32)

        # Novo scaler ajustado EXCLUSIVAMENTE no treino sem a categoria retida
        sc = RobustScaler()
        X_tr = sc.fit_transform(X_tr_raw).astype(np.float32)
        X_te = sc.transform(X_te_raw).astype(np.float32)

        # Random Forest LOCO
        rf = RandomForestClassifier(
            n_estimators=rf_trees, max_depth=24, min_samples_leaf=2,
            class_weight="balanced_subsample", n_jobs=-1, random_state=SEED,
        )
        rf.fit(X_tr, y_tr_bin)
        rf_prob = rf.predict_proba(X_te)[:, 1]
        rf_pred = (rf_prob >= 0.5).astype(np.int32)
        rf_m = compute_binary_metrics(y_te_bin, rf_pred, rf_prob)
        rec_known_rf = known_recall_by_model_cat.get(("Random Forest", cat), float("nan"))
        rows.append({
            "Categoria Retida no Treino": cat,
            "Modelo": "Random Forest",
            "Recall Conhecido (%)": round(rec_known_rf, 2) if not np.isnan(rec_known_rf) else None,
            "Recall Não Visto (%)": round(rf_m["recall_pct"], 2),
            "ΔRecall (p.p.)": round(rf_m["recall_pct"] - rec_known_rf, 2) if not np.isnan(rec_known_rf) else None,
            "F1 Não Visto": rf_m["f1_attack"],
            "PR-AUC Não Visto": rf_m["pr_auc"],
        })
        print(f"  [LOCO] {cat:<10} | RF  -> Recall Não Visto={rf_m['recall_pct']:.2f}% | F1={rf_m['f1_attack']:.4f}")

        if use_xgb:
            n_pos = max(1, int((y_tr_bin == 1).sum()))
            n_neg = max(1, int((y_tr_bin == 0).sum()))
            xgb = XGBClassifier(
                n_estimators=xgb_trees, max_depth=8, learning_rate=0.1,
                subsample=0.8, colsample_bytree=0.8, reg_alpha=0.1, reg_lambda=1.0,
                tree_method="hist", scale_pos_weight=n_neg / n_pos,
                eval_metric="logloss", n_jobs=-1, random_state=SEED,
            )
            xgb.fit(X_tr, y_tr_bin)
            xgb_prob = xgb.predict_proba(X_te)[:, 1]
            xgb_pred = (xgb_prob >= 0.5).astype(np.int32)
            xgb_m = compute_binary_metrics(y_te_bin, xgb_pred, xgb_prob)
            rec_known_xgb = known_recall_by_model_cat.get(("XGBoost", cat), float("nan"))
            rows.append({
                "Categoria Retida no Treino": cat,
                "Modelo": "XGBoost",
                "Recall Conhecido (%)": round(rec_known_xgb, 2) if not np.isnan(rec_known_xgb) else None,
                "Recall Não Visto (%)": round(xgb_m["recall_pct"], 2),
                "ΔRecall (p.p.)": round(xgb_m["recall_pct"] - rec_known_xgb, 2) if not np.isnan(rec_known_xgb) else None,
                "F1 Não Visto": xgb_m["f1_attack"],
                "PR-AUC Não Visto": xgb_m["pr_auc"],
            })
            print(f"  [LOCO] {cat:<10} | XGB -> Recall Não Visto={xgb_m['recall_pct']:.2f}% | F1={xgb_m['f1_attack']:.4f}")

    return rows, pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Avaliação Protocolo A e Protocolo B/LOCO (Passos 5 e 7).")
    parser.add_argument("--data-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--models-dir", type=Path, default=Path("models"))
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--loco-max-train-rows", type=int, default=250_000)
    parser.add_argument("--loco-rf-trees", type=int, default=120)
    parser.add_argument("--loco-xgb-trees", type=int, default=160)
    parser.add_argument("--skip-loco", action="store_true", help="Executa apenas o Protocolo A (Tabela 1).")
    args = parser.parse_args()

    with open(args.results_dir / "split_manifest.json", "r", encoding="utf-8") as f:
        manifest = json.load(f)
    feature_cols = manifest["feature_columns"]

    scaler = joblib.load(args.models_dir / "scaler.joblib")
    df_test = load_dataframe(args.data_dir / "test")
    X_te = scaler.transform(df_test[feature_cols].to_numpy(dtype=np.float32)).astype(np.float32)
    y_te_bin = df_test["label_bin"].to_numpy(dtype=np.int32)
    y_te_8 = df_test["label_8"].to_numpy(dtype=np.int32)

    proto_a: Dict[str, object] = {}
    tabela1_rows: List[dict] = []
    binary_curves: Dict[str, Tuple[np.ndarray, np.ndarray]] = {}
    known_recall_by_model_cat: Dict[Tuple[str, str], float] = {}

    # 1. RF Binário & 8 Classes
    rf_bin = joblib.load(args.models_dir / "rf_binary.joblib")
    p_rf_bin = rf_bin.predict_proba(X_te)[:, 1]
    y_rf_bin = (p_rf_bin >= 0.5).astype(np.int32)
    m_rf_bin = compute_binary_metrics(y_te_bin, y_rf_bin, p_rf_bin)
    proto_a["binary_rf"] = m_rf_bin
    binary_curves["Random Forest"] = (y_te_bin, p_rf_bin)
    for cat in LOCO_CATEGORIES:
        mask = y_te_8 == CATEGORY_TO_ID[cat]
        if mask.sum() > 0:
            known_recall_by_model_cat[("Random Forest", cat)] = float(y_rf_bin[mask].mean() * 100.0)
    tabela1_rows.append({"Tarefa / Modelo": "Binária – Random Forest", **{
        "Acurácia (%)": m_rf_bin["accuracy_pct"], "Precisão (%)": m_rf_bin["precision_pct"],
        "Recall (%)": m_rf_bin["recall_pct"], "Macro-F1": m_rf_bin["macro_f1"],
        "ROC-AUC": m_rf_bin["roc_auc"], "PR-AUC": m_rf_bin["pr_auc"], "FPR (%)": m_rf_bin["fpr_pct"],
    }})
    plot_confusion_matrix(y_te_bin, y_rf_bin, ["Benigno", "Ataque"], "Matriz de Confusão — RF (Binária)", args.results_dir / "cm_binary_rf.png")

    # 2. XGBoost Binário (se treinado)
    xgb_bin_path = args.models_dir / "xgb_binary.ubj"
    if xgb_bin_path.exists() and has_package("xgboost"):
        from xgboost import XGBClassifier
        xgb_bin = XGBClassifier()
        xgb_bin.load_model(xgb_bin_path)
        p_xgb_bin = xgb_bin.predict_proba(X_te)[:, 1]
        y_xgb_bin = (p_xgb_bin >= 0.5).astype(np.int32)
        m_xgb_bin = compute_binary_metrics(y_te_bin, y_xgb_bin, p_xgb_bin)
        proto_a["binary_xgb"] = m_xgb_bin
        binary_curves["XGBoost"] = (y_te_bin, p_xgb_bin)
        for cat in LOCO_CATEGORIES:
            mask = y_te_8 == CATEGORY_TO_ID[cat]
            if mask.sum() > 0:
                known_recall_by_model_cat[("XGBoost", cat)] = float(y_xgb_bin[mask].mean() * 100.0)
        tabela1_rows.append({"Tarefa / Modelo": "Binária – XGBoost", **{
            "Acurácia (%)": m_xgb_bin["accuracy_pct"], "Precisão (%)": m_xgb_bin["precision_pct"],
            "Recall (%)": m_xgb_bin["recall_pct"], "Macro-F1": m_xgb_bin["macro_f1"],
            "ROC-AUC": m_xgb_bin["roc_auc"], "PR-AUC": m_xgb_bin["pr_auc"], "FPR (%)": m_xgb_bin["fpr_pct"],
        }})
        plot_confusion_matrix(y_te_bin, y_xgb_bin, ["Benigno", "Ataque"], "Matriz de Confusão — XGBoost (Binária)", args.results_dir / "cm_binary_xgb.png")

    # 3. RF 8 Classes
    rf_mc = joblib.load(args.models_dir / "rf_multiclass.joblib")
    p_rf_mc = rf_mc.predict_proba(X_te)
    y_rf_mc = np.argmax(p_rf_mc, axis=1)
    m_rf_mc = compute_multiclass_metrics(y_te_8, y_rf_mc, p_rf_mc)
    proto_a["multiclass_rf"] = m_rf_mc
    tabela1_rows.append({"Tarefa / Modelo": "8 Classes – Random Forest", **{
        "Acurácia (%)": m_rf_mc["accuracy_pct"], "Precisão (%)": m_rf_mc["precision_pct"],
        "Recall (%)": m_rf_mc["recall_pct"], "Macro-F1": m_rf_mc["macro_f1"],
        "ROC-AUC": m_rf_mc["roc_auc"], "PR-AUC": m_rf_mc["pr_auc"], "FPR (%)": m_rf_mc["fpr_pct"],
    }})
    plot_confusion_matrix(y_te_8, y_rf_mc, CATEGORY_NAMES, "Matriz de Confusão — RF (8 Classes)", args.results_dir / "cm_multiclass_rf.png")

    # 4. XGBoost 8 Classes
    xgb_mc_path = args.models_dir / "xgb_multiclass.ubj"
    if xgb_mc_path.exists() and has_package("xgboost"):
        from xgboost import XGBClassifier
        xgb_mc = XGBClassifier()
        xgb_mc.load_model(xgb_mc_path)
        p_xgb_mc = xgb_mc.predict_proba(X_te)
        y_xgb_mc = np.argmax(p_xgb_mc, axis=1)
        m_xgb_mc = compute_multiclass_metrics(y_te_8, y_xgb_mc, p_xgb_mc)
        proto_a["multiclass_xgb"] = m_xgb_mc
        tabela1_rows.append({"Tarefa / Modelo": "8 Classes – XGBoost", **{
            "Acurácia (%)": m_xgb_mc["accuracy_pct"], "Precisão (%)": m_xgb_mc["precision_pct"],
            "Recall (%)": m_xgb_mc["recall_pct"], "Macro-F1": m_xgb_mc["macro_f1"],
            "ROC-AUC": m_xgb_mc["roc_auc"], "PR-AUC": m_xgb_mc["pr_auc"], "FPR (%)": m_xgb_mc["fpr_pct"],
        }})
        plot_confusion_matrix(y_te_8, y_xgb_mc, CATEGORY_NAMES, "Matriz de Confusão — XGBoost (8 Classes)", args.results_dir / "cm_multiclass_xgb.png")

    plot_binary_curves(binary_curves, args.results_dir / "curves_binary.png")
    save_json(proto_a, args.results_dir / "metrics_protocolo_a.json")
    pd.DataFrame(tabela1_rows).to_csv(args.results_dir / "tabela1_protocolo_a.csv", index=False)
    print("Protocolo A concluído! Tabela 1 salva em:", (args.results_dir / "tabela1_protocolo_a.csv").resolve())

    if not args.skip_loco:
        print("Executando Protocolo B (LOCO — Ataques Não Vistos)...")
        df_train = load_dataframe(args.data_dir / "train")
        loco_rows, loco_df = run_loco_protocol(
            df_train=df_train, df_test=df_test, feature_cols=feature_cols,
            known_recall_by_model_cat=known_recall_by_model_cat,
            max_train_rows=args.loco_max_train_rows,
            rf_trees=args.loco_rf_trees, xgb_trees=args.loco_xgb_trees,
        )
        save_json({"protocol": "LOCO", "results": loco_rows}, args.results_dir / "metrics_loco.json")
        loco_df.to_csv(args.results_dir / "tabela2_loco.csv", index=False)
        plot_loco_degradation(loco_df, args.results_dir / "loco_degradation.png")
        print("Protocolo B concluído! Tabela 2 salva em:", (args.results_dir / "tabela2_loco.csv").resolve())


if __name__ == "__main__":
    main()
