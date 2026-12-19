# Notebooks Exploratórios (EDA / Google Colab)

Esta pasta destina-se a notebooks exploratórios (`.ipynb`) utilizados durante as Sprints 4 e 5 para inspeção visual do dataset CICIoT2023.

* **Regra de engenharia do projeto:** toda lógica definitiva de pré-processamento, treinamento, avaliação, SHAP e medição de borda deve permanecer versionada em scripts reproduzíveis dentro de [`Code/`](../Code/).
* **Google Colab:** caso rode no Colab, monte o Google Drive com os CSVs do CICIoT2023 e chame diretamente os scripts de `Code/` (ex.: `!python Code/run_all.py --raw-dir /content/drive/MyDrive/CICIoT2023 --max-files 25`).

## Validação de Ambiente no Google Colab (Issue #14)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/iMathyz/projeto-seguranca/blob/main/notebooks/validacao_ambiente_colab.ipynb)

* Notebook: [`validacao_ambiente_colab.ipynb`](validacao_ambiente_colab.ipynb) — clona o repositório, executa `Code/setup_env.sh` com `requirements.txt` e valida o pipeline completo via `--demo-synthetic`.
