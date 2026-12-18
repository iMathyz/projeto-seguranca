#!/usr/bin/env bash
# Script de configuração do ambiente isolado — Sprint 4 (Linux / macOS / Colab)
set -euo pipefail

echo "=== [1/4] Verificando Python ==="
python3 --version

echo "=== [2/4] Criando ambiente virtual (.venv) ==="
python3 -m venv .venv
source .venv/bin/activate

echo "=== [3/4] Instalando dependências ==="
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "=== [4/4] Validando bibliotecas e hardware ==="
python - << 'EOF'
import os, platform, importlib
pkgs = ["numpy", "pandas", "pyarrow", "sklearn", "xgboost", "imblearn", "shap", "matplotlib", "seaborn", "joblib", "psutil"]
for p in pkgs:
    m = importlib.import_module(p)
    print(f"  [OK] {p:<12} {getattr(m, '__version__', 'installed')}")
import psutil
mem_gb = psutil.virtual_memory().total / (1024 ** 3)
print(f"Hardware: OS={platform.platform()} | CPU cores={os.cpu_count()} | RAM={mem_gb:.2f} GB")
EOF

echo "Ambiente configurado com sucesso! Ative com: source .venv/bin/activate"
