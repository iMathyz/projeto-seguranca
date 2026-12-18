# Resultados Empíricos (`results/`)

Esta pasta armazena os artefatos **reais** produzidos pelos scripts em [`Code/`](../Code/) após execução sobre o dataset **CICIoT2023** (nenhum arquivo sintético deve ser versionado aqui).

## Mapeamento direto para o Artigo Científico

| Arquivo gerado | Script | Destino no Artigo |
| :--- | :--- | :--- |
| `eda_summary.json` | `01_prepare_data.py` | Seção 3.1 (contagem real de fluxos, `NaN`/`Inf`, duplicatas e classes) |
| `eda_class_distribution.png` | `01_prepare_data.py` | Figura complementar / Sprint Review 5 |
| `split_manifest.json` | `01_prepare_data.py` | Seção 3.2 (prova auditável dos arquivos em treino/val/teste) |
| `train_summary.json` | `02_train_models.py` | Seção 3.3 (hiperparâmetros e tempos de treinamento) |
| `metrics_protocolo_a.json` e `tabela1_protocolo_a.csv` | `03_evaluate.py` | **Tabela 1** (Seção 4.1 — ataques conhecidos) |
| `cm_binary_*.png`, `cm_multiclass_*.png`, `curves_binary.png` | `03_evaluate.py` | Figuras da Seção 4.1 (matrizes de confusão e curvas ROC/PR) |
| `metrics_loco.json`, `tabela2_loco.csv`, `loco_degradation.png` | `03_evaluate.py` | **Tabela 2** e figura (Seção 4.2 — generalização LOCO) |
| `shap_feature_ranking.csv`, `shap_beeswarm_xgb.png`, `shap_bar_*.png`, `shap_waterfall_*.png` | `04_explain_edge.py` | Figuras e ranking da Seção 4.3 (explicabilidade SHAP) |
| `metrics_edge.json` e `tabela3_edge.csv` | `04_explain_edge.py` | **Tabela 3** (Seção 4.4 — viabilidade em borda: MB, RAM, µs) |
