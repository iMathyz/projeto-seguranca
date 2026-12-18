# -*- coding: utf-8 -*-
"""Utilitários compartilhados do pipeline experimental CICIoT2023 (Tema 8)."""

from __future__ import annotations

import importlib.util
import json
import os
import platform
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

SEED = 42

# 8 classes canônicas (Benigno + 7 macrocategorias oficiais do CICIoT2023)
CATEGORY_NAMES: List[str] = [
    "Benign",
    "DDoS",
    "DoS",
    "Mirai",
    "Recon",
    "Spoofing",
    "Web-based",
    "Brute Force",
]
CATEGORY_TO_ID: Dict[str, int] = {name: i for i, name in enumerate(CATEGORY_NAMES)}
ID_TO_CATEGORY: Dict[int, str] = {i: name for i, name in enumerate(CATEGORY_NAMES)}

# Categorias avaliadas no Protocolo B (Leave-One-Category-Out)
LOCO_CATEGORIES: List[str] = ["Mirai", "Recon", "Spoofing", "Web-based"]

# Mapeamento exato das 34 classes originais do CICIoT2023 (Neto et al., 2023) -> 8 categorias
EXACT_LABEL_MAP: Dict[str, str] = {
    "BenignTraffic": "Benign",
    "Benign": "Benign",
    # DDoS (12 variantes)
    "DDoS-ICMP_Flood": "DDoS",
    "DDoS-UDP_Flood": "DDoS",
    "DDoS-TCP_Flood": "DDoS",
    "DDoS-PSHACK_Flood": "DDoS",
    "DDoS-SYN_Flood": "DDoS",
    "DDoS-RSTFINFlood": "DDoS",
    "DDoS-SynonymousIP_Flood": "DDoS",
    "DDoS-ICMP_Fragmentation": "DDoS",
    "DDoS-UDP_Fragmentation": "DDoS",
    "DDoS-ACK_Fragmentation": "DDoS",
    "DDoS-HTTP_Flood": "DDoS",
    "DDoS-SlowLoris": "DDoS",
    # DoS (4 variantes)
    "DoS-UDP_Flood": "DoS",
    "DoS-TCP_Flood": "DoS",
    "DoS-SYN_Flood": "DoS",
    "DoS-HTTP_Flood": "DoS",
    # Mirai (3 variantes)
    "Mirai-greeth_flood": "Mirai",
    "Mirai-udpplain": "Mirai",
    "Mirai-greip_flood": "Mirai",
    # Recon (5 variantes)
    "Recon-HostDiscovery": "Recon",
    "Recon-OSScan": "Recon",
    "Recon-PortScan": "Recon",
    "Recon-PingSweep": "Recon",
    "VulnerabilityScan": "Recon",
    # Spoofing (2 variantes)
    "MITM-ArpSpoofing": "Spoofing",
    "DNS_Spoofing": "Spoofing",
    # Web-based (6 variantes)
    "SqlInjection": "Web-based",
    "CommandInjection": "Web-based",
    "Backdoor_Malware": "Web-based",
    "Uploading_Attack": "Web-based",
    "XSS": "Web-based",
    "BrowserHijacking": "Web-based",
    # Brute Force (1 variante)
    "DictionaryBruteForce": "Brute Force",
}

# 46 features canônicas do CICIoT2023 (usadas no modo sintético ou como referência)
CANONICAL_FEATURES_46: List[str] = [
    "flow_duration", "Header_Length", "Protocol Type", "Duration", "Rate", "Srate",
    "Drate", "fin_flag_number", "syn_flag_number", "rst_flag_number", "psh_flag_number",
    "ack_flag_number", "ece_flag_number", "cwr_flag_number", "ack_count", "syn_count",
    "fin_count", "urg_count", "rst_count", "HTTP", "HTTPS", "DNS", "Telnet", "SMTP",
    "SSH", "IRC", "TCP", "UDP", "DHCP", "ARP", "ICMP", "IPv", "LLC", "Tot sum",
    "Min", "Max", "AVG", "Std", "Tot size", "IAT", "Number", "Magnitue", "Radius",
    "Covariance", "Variance", "Weight",
]


def map_attack_to_category(raw_label: str) -> str:
    """Mapeia qualquer rótulo das 34 classes do CICIoT2023 para uma das 8 macrocategorias."""
    s = str(raw_label).strip()
    if s in EXACT_LABEL_MAP:
        return EXACT_LABEL_MAP[s]
    low = s.lower()
    if "benign" in low:
        return "Benign"
    if low.startswith("ddos"):
        return "DDoS"
    if low.startswith("dos"):
        return "DoS"
    if "mirai" in low:
        return "Mirai"
    if "recon" in low or "scan" in low:
        return "Recon"
    if "spoof" in low or "mitm" in low:
        return "Spoofing"
    if "brute" in low or "dictionary" in low:
        return "Brute Force"
    if any(k in low for k in ("sql", "xss", "command", "backdoor", "upload", "hijack", "web")):
        return "Web-based"
    raise ValueError(f"Rótulo desconhecido no CICIoT2023: {raw_label!r}")


def detect_label_column(columns: List[str]) -> str:
    """Detecta a coluna de rótulo no CSV do CICIoT2023 (normalmente 'label')."""
    for candidate in ("label", "Label", "Attack", "attack", "class", "Class"):
        if candidate in columns:
            return candidate
    raise ValueError(f"Coluna de rótulo não encontrada entre: {columns}")


def has_package(pkg: str) -> bool:
    return importlib.util.find_spec(pkg) is not None


def save_dataframe(df: pd.DataFrame, base_path: Path) -> Path:
    """Salva DataFrame em Parquet (se pyarrow instalado) ou pickle comprimido como fallback."""
    base_path.parent.mkdir(parents=True, exist_ok=True)
    if has_package("pyarrow"):
        out = base_path.with_suffix(".parquet")
        df.to_parquet(out, index=False, engine="pyarrow")
        return out
    out = base_path.with_suffix(".pkl.gz")
    df.to_pickle(out, compression="gzip")
    return out


def load_dataframe(base_path: Path) -> pd.DataFrame:
    """Carrega DataFrame salvo por save_dataframe (.parquet prioritário, .pkl.gz fallback)."""
    pq = base_path.with_suffix(".parquet")
    if pq.exists():
        return pd.read_parquet(pq)
    pk = base_path.with_suffix(".pkl.gz")
    if pk.exists():
        return pd.read_pickle(pk, compression="gzip")
    raise FileNotFoundError(f"Nenhum arquivo encontrado em {pq} ou {pk}. Execute 01_prepare_data.py primeiro.")


def save_json(obj: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def get_hardware_info() -> Dict[str, object]:
    info: Dict[str, object] = {
        "os": platform.platform(),
        "processor": platform.processor(),
        "python": platform.python_version(),
        "cpu_count": os.cpu_count(),
    }
    if has_package("psutil"):
        import psutil
        info["ram_total_gb"] = round(psutil.virtual_memory().total / (1024 ** 3), 2)
    return info


def stratified_cap(
    X: pd.DataFrame | np.ndarray,
    y: np.ndarray,
    max_rows: int,
    seed: int = SEED,
) -> Tuple[pd.DataFrame | np.ndarray, np.ndarray]:
    """Subamostragem estratificada que preserva integralmente classes minoritárias."""
    n = len(y)
    if max_rows <= 0 or n <= max_rows:
        return X, y
    rng = np.random.default_rng(seed)
    classes, counts = np.unique(y, return_counts=True)
    # Aloca cota proporcional mantendo no mínimo min(count, max_rows // len(classes)) para raras
    min_quota = max(500, max_rows // (len(classes) * 2))
    selected_idx = []
    remaining_budget = max_rows
    # Primeiro preserva classes menores que min_quota
    large_classes = []
    for c, cnt in zip(classes, counts):
        idx = np.where(y == c)[0]
        if cnt <= min_quota:
            selected_idx.append(idx)
            remaining_budget -= cnt
        else:
            large_classes.append((c, idx))
    if large_classes and remaining_budget > 0:
        total_large = sum(len(idx) for _, idx in large_classes)
        for c, idx in large_classes:
            take = max(min_quota, int(round(remaining_budget * (len(idx) / total_large))))
            take = min(take, len(idx))
            chosen = rng.choice(idx, size=take, replace=False)
            selected_idx.append(chosen)
    all_idx = np.concatenate(selected_idx)
    rng.shuffle(all_idx)
    if isinstance(X, pd.DataFrame):
        return X.iloc[all_idx].reset_index(drop=True), y[all_idx]
    return X[all_idx], y[all_idx]
