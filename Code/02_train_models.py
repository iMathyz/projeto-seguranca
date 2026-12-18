# -*- coding: utf-8 -*-
"""
Passo 4 do Tema 8 — Treinamento dos Modelos (Random Forest, XGBoost e MLP opcional).

Garantia anti-vazamento:
  - O RobustScaler é ajustado (fit) EXCLUSIVAMENTE no conjunto de treino.
  - O tratamento de desbalanceamento (class_weight, scale_pos_weight, subamostragem
    estratificada ou SMOTE opcional) é aplicado EXCLUSIVAMENTE no treino.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import RobustScaler
from sklearn.utils.class_weight import compute_sample_weight

from utils import (
    CATEGORY_NAMES,
    SEED,
    get_hardware_info,
    has_package,
    load_dataframe,
    save_json,
    stratified_cap,
)


def train_mlp_pytorch(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    epochs: int = 12,
    batch_size: int = 1024,
) -> Dict[str, object]:
    """Treina uma MLP compacta binária em PyTorch (extensão opcional do Passo 4)."""
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, TensorDataset

    torch.manual_seed(SEED)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    in_dim = X_train.shape[1]

    class CompactMLP(nn.Module):
        def __init__(self, d_in: int):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(d_in, 64),
                nn.ReLU(),
                nn.Dropout(0.15),
                nn.Linear(64, 32),
                nn.ReLU(),
                nn.Linear(32, 1),
            )

        def forward(self, x):
            return self.net(x).squeeze(-1)

    model = CompactMLP(in_dim).to(device)
    n_pos = max(1, int((y_train == 1).sum()))
    n_neg = max(1, int((y_train == 0).sum()))
    pos_weight = torch.tensor([n_neg / n_pos], dtype=torch.float32, device=device)
    criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)

    ds = TensorDataset(
        torch.tensor(X_train, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.float32),
    )
    loader = DataLoader(ds, batch_size=batch_size, shuffle=True)

    t0 = time.perf_counter()
    model.train()
    for _ in range(epochs):
        for bx, by in loader:
            bx, by = bx.to(device), by.to(device)
            optimizer.zero_grad()
            loss = criterion(model(bx), by)
            loss.backward()
            optimizer.step()
    elapsed = time.perf_counter() - t0
    model.eval()
    return {
        "state_dict": model.cpu().state_dict(),
        "in_dim": in_dim,
        "train_seconds": round(elapsed, 3),
        "device": str(device),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Treinamento de RF, XGBoost e MLP opcional (Passo 4).")
    parser.add_argument("--data-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--models-dir", type=Path, default=Path("models"))
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--max-train-rows", type=int, default=400_000, help="Limite estratificado no treino (0 = tudo).")
    parser.add_argument("--rf-trees", type=int, default=150, help="Número de árvores no Random Forest.")
    parser.add_argument("--rf-max-depth", type=int, default=24, help="Profundidade máxima do Random Forest.")
    parser.add_argument("--xgb-trees", type=int, default=200, help="Número de árvores no XGBoost.")
    parser.add_argument("--xgb-max-depth", type=int, default=8, help="Profundidade máxima do XGBoost.")
    parser.add_argument("--use-smote", action="store_true", help="Aplica SMOTE exclusivamente no conjunto de treino.")
    parser.add_argument("--train-mlp", action="store_true", help="Treina também a MLP compacta em PyTorch.")
    args = parser.parse_args()

    args.models_dir.mkdir(parents=True, exist_ok=True)
    with open(args.results_dir / "split_manifest.json", "r", encoding="utf-8") as f:
        manifest = json.load(f)
    feature_cols = manifest["feature_columns"]

    print("Carregando partições de treino e validação...")
    df_train = load_dataframe(args.data_dir / "train")
    df_val = load_dataframe(args.data_dir / "val")

    X_tr_raw = df_train[feature_cols].to_numpy(dtype=np.float32)
    y_tr_8 = df_train["label_8"].to_numpy(dtype=np.int32)
    y_tr_bin = df_train["label_bin"].to_numpy(dtype=np.int32)

    X_va_raw = df_val[feature_cols].to_numpy(dtype=np.float32)
    y_va_bin = df_val["label_bin"].to_numpy(dtype=np.int32)

    # Subamostragem estratificada APENAS no treino (preservando classes minoritárias)
    X_tr_raw, y_tr_8 = stratified_cap(X_tr_raw, y_tr_8, max_rows=args.max_train_rows, seed=SEED)
    y_tr_bin = (y_tr_8 != 0).astype(np.int32)
    print(f"Amostras efetivas de treino: {len(y_tr_8):,} | validação: {len(y_va_bin):,}")

    # BARREIRA ANTI-VAZAMENTO: fit() EXCLUSIVO no conjunto de treino
    scaler = RobustScaler()
    X_tr = scaler.fit_transform(X_tr_raw).astype(np.float32)
    X_va = scaler.transform(X_va_raw).astype(np.float32)
    joblib.dump(scaler, args.models_dir / "scaler.joblib")

    if args.use_smote:
        if not has_package("imblearn"):
            raise ImportError("Instale imbalanced-learn para usar --use-smote.")
        from imblearn.over_sampling import SMOTE
        print("Aplicando SMOTE exclusivamente no conjunto de treino (binário)...")
        sm = SMOTE(random_state=SEED)
        X_tr_bin_fit, y_tr_bin_fit = sm.fit_resample(X_tr, y_tr_bin)
    else:
        X_tr_bin_fit, y_tr_bin_fit = X_tr, y_tr_bin

    summary: Dict[str, object] = {
        "seed": SEED,
        "hardware": get_hardware_info(),
        "train_rows_used": int(len(y_tr_8)),
        "use_smote": bool(args.use_smote),
        "n_features": len(feature_cols),
        "models": {},
    }

    # ------------------------------------------------------------------
    # 1. Random Forest — Binário e 8 Classes
    # ------------------------------------------------------------------
    print("Treinando Random Forest (Binário)...")
    t0 = time.perf_counter()
    rf_bin = RandomForestClassifier(
        n_estimators=args.rf_trees,
        max_depth=args.rf_max_depth,
        min_samples_leaf=2,
        class_weight="balanced_subsample",
        n_jobs=-1,
        random_state=SEED,
    )
    rf_bin.fit(X_tr_bin_fit, y_tr_bin_fit)
    dt = time.perf_counter() - t0
    joblib.dump(rf_bin, args.models_dir / "rf_binary.joblib", compress=3)
    summary["models"]["rf_binary"] = {"train_seconds": round(dt, 3)}
    print(f"  -> RF Binário concluído em {dt:.2f}s")

    print("Treinando Random Forest (8 Classes)...")
    t0 = time.perf_counter()
    rf_mc = RandomForestClassifier(
        n_estimators=args.rf_trees,
        max_depth=args.rf_max_depth,
        min_samples_leaf=2,
        class_weight="balanced_subsample",
        n_jobs=-1,
        random_state=SEED,
    )
    rf_mc.fit(X_tr, y_tr_8)
    dt = time.perf_counter() - t0
    joblib.dump(rf_mc, args.models_dir / "rf_multiclass.joblib", compress=3)
    summary["models"]["rf_multiclass"] = {"train_seconds": round(dt, 3)}
    print(f"  -> RF 8 Classes concluído em {dt:.2f}s")

    # ------------------------------------------------------------------
    # 2. XGBoost — Binário e 8 Classes
    # ------------------------------------------------------------------
    if has_package("xgboost"):
        from xgboost import XGBClassifier

        n_pos = max(1, int((y_tr_bin_fit == 1).sum()))
        n_neg = max(1, int((y_tr_bin_fit == 0).sum()))
        spw = float(n_neg / n_pos)

        print("Treinando XGBoost (Binário)...")
        t0 = time.perf_counter()
        xgb_bin = XGBClassifier(
            n_estimators=args.xgb_trees,
            max_depth=args.xgb_max_depth,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_alpha=0.1,
            reg_lambda=1.0,
            tree_method="hist",
            scale_pos_weight=spw,
            eval_metric="logloss",
            n_jobs=-1,
            random_state=SEED,
        )
        xgb_bin.fit(X_tr_bin_fit, y_tr_bin_fit)
        dt = time.perf_counter() - t0
        xgb_bin.save_model(args.models_dir / "xgb_binary.ubj")
        summary["models"]["xgb_binary"] = {"train_seconds": round(dt, 3), "scale_pos_weight": round(spw, 4)}
        print(f"  -> XGBoost Binário concluído em {dt:.2f}s")

        print("Treinando XGBoost (8 Classes)...")
        t0 = time.perf_counter()
        sw_mc = compute_sample_weight(class_weight="balanced", y=y_tr_8)
        xgb_mc = XGBClassifier(
            n_estimators=args.xgb_trees,
            max_depth=args.xgb_max_depth,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_alpha=0.1,
            reg_lambda=1.0,
            tree_method="hist",
            objective="multi:softprob",
            num_class=len(CATEGORY_NAMES),
            eval_metric="mlogloss",
            n_jobs=-1,
            random_state=SEED,
        )
        xgb_mc.fit(X_tr, y_tr_8, sample_weight=sw_mc)
        dt = time.perf_counter() - t0
        xgb_mc.save_model(args.models_dir / "xgb_multiclass.ubj")
        summary["models"]["xgb_multiclass"] = {"train_seconds": round(dt, 3)}
        print(f"  -> XGBoost 8 Classes concluído em {dt:.2f}s")
    else:
        print("[AVISO] Pacote 'xgboost' não instalado. Instale via requirements.txt para treinar XGBoost.")

    # ------------------------------------------------------------------
    # 3. MLP Compacta (PyTorch — opcional)
    # ------------------------------------------------------------------
    if args.train_mlp:
        if not has_package("torch"):
            print("[AVISO] --train-mlp solicitado, mas PyTorch não está instalado. Pulando MLP.")
        else:
            import torch
            print("Treinando MLP compacta (PyTorch, Binário)...")
            mlp_bundle = train_mlp_pytorch(X_tr_bin_fit, y_tr_bin_fit, X_va, y_va_bin)
            torch.save(mlp_bundle, args.models_dir / "mlp_binary.pt")
            summary["models"]["mlp_binary"] = {
                "train_seconds": mlp_bundle["train_seconds"],
                "device": mlp_bundle["device"],
            }
            print(f"  -> MLP Binário concluído em {mlp_bundle['train_seconds']:.2f}s")

    save_json(summary, args.results_dir / "train_summary.json")
    print("Treinamento finalizado! Resumo salvo em:", (args.results_dir / "train_summary.json").resolve())


if __name__ == "__main__":
    main()
