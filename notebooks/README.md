# Notebooks Exploratórios (EDA / Google Colab)

Esta pasta destina-se a notebooks exploratórios (`.ipynb`) utilizados durante as Sprints 4 e 5 para inspeção visual do dataset CICIoT2023.

* **Regra de engenharia do projeto:** toda lógica definitiva de pré-processamento, treinamento, avaliação, SHAP e medição de borda deve permanecer versionada em scripts reproduzíveis dentro de [`Code/`](../Code/).
* **Google Colab:** caso rode no Colab, monte o Google Drive com os CSVs do CICIoT2023 e chame diretamente os scripts de `Code/` (ex.: `!python Code/run_all.py --raw-dir /content/drive/MyDrive/CICIoT2023 --max-files 25`).
