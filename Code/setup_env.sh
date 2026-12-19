#!/usr/bin/env bash
# Script de configuração do ambiente isolado — Sprint 4 (Linux / macOS / Colab)
set -euo pipefail

echo "=== [1/4] Verificando Python ==="
python3 --version

echo "=== [2/4] Configurando ambiente isolado ==="
USE_VENV=0
if [ -n "${COLAB_RELEASE_TAG:-}" ] || [ -d "/content" ]; then
    echo "Google Colab detectado (container em nuvem já isolado) — usando o runtime Python do Colab."
elif python3 -m venv .venv 2>/dev/null; then
    # shellcheck disable=SC1091
    source .venv/bin/activate
    USE_VENV=1
    echo "Ambiente virtual (.venv) criado e ativado."
else
    rm -rf .venv
    echo "Aviso: módulo ensurepip indisponível neste container; instalando no ambiente Python atual."
fi

PY_BIN="$(command -v python || command -v python3)"

echo "=== [3/4] Instalando dependências (requirements.txt) ==="
"$PY_BIN" -m pip install -q --upgrade pip
"$PY_BIN" -m pip install -q -r requirements.txt

echo "=== [4/4] Validando bibliotecas e hardware ==="
"$PY_BIN" - << 'EOF'
import os, platform, importlib
pkgs = ["numpy", "pandas", "pyarrow", "sklearn", "xgboost", "imblearn", "shap", "matplotlib", "seaborn", "joblib", "psutil"]
for p in pkgs:
    m = importlib.import_module(p)
    print(f"  [OK] {p:<12} {getattr(m, '__version__', 'installed')}")
import psutil
mem_gb = psutil.virtual_memory().total / (1024 ** 3)
print(f"Hardware: OS={platform.platform()} | CPU cores={os.cpu_count()} | RAM={mem_gb:.2f} GB")
EOF

if [ "$USE_VENV" -eq 1 ]; then
    echo "Ambiente configurado com sucesso! Ative com: source .venv/bin/activate"
else
    echo "Ambiente configurado com sucesso no runtime em nuvem!"
fi
