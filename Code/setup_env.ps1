# Script de configuração do ambiente isolado — Sprint 4 (Windows PowerShell)
$ErrorActionPreference = "Stop"

Write-Host "=== [1/4] Verificando Python ==="
python --version

Write-Host "=== [2/4] Criando ambiente virtual (.venv) ==="
python -m venv .venv
& ".\.venv\Scripts\Activate.ps1"

Write-Host "=== [3/4] Instalando dependências ==="
python -m pip install --upgrade pip
pip install -r requirements.txt

Write-Host "=== [4/4] Validando bibliotecas e hardware ==="
python -c "import os, platform, importlib, psutil; pkgs=['numpy','pandas','pyarrow','sklearn','xgboost','imblearn','shap','matplotlib','seaborn','joblib','psutil']; [print(f'  [OK] {p:<12} {getattr(importlib.import_module(p), \"__version__\", \"ok\")}') for p in pkgs]; print(f'Hardware: OS={platform.platform()} | CPUs={os.cpu_count()} | RAM={psutil.virtual_memory().total/(1024**3):.2f} GB')"

Write-Host "Ambiente configurado com sucesso! Ative com: .\.venv\Scripts\Activate.ps1"
