# Notas Metodológicas Complementares — Arp et al. (2022), Flood et al. (2024) e Lundberg et al. (2020)

* **Issue relacionada:** `#11` (Sprint 3)
* **Revisão coletiva:** Matheus Windson Libório Araújo, Vinicius Freire Pereira, Fernando Vinicius dos Santos Almeida
* **Data:** 18/12/2026
* **Status:** `[x] Concluído e incorporado à Metodologia (Seção 3)`

---

## 1. Arp et al. (2022) — *Dos and Don'ts of Machine Learning in Computer Security* (USENIX Security '22)
* **Link verificado:** <https://www.usenix.org/conference/usenixsecurity22/presentation/arp>
* **Armadilhas mapeadas e como nosso pipeline as mitiga:**
  1. ***Data snooping* (vazamento de dados):** proibido ajustar `Scaler`, selecionar atributos ou aplicar SMOTE antes do split. **Mitigação no código:** `Code/01_prepare_data.py` separa arquivos inteiros de partição antes de qualquer transformação; `Code/02_train_models.py` executa `RobustScaler.fit()` e balanceamento exclusivamente sobre `train`.
  2. ***Spurious correlations* (atalhos espúrios):** modelos de segurança frequentemente aprendem artefatos do *testbed* em vez do ataque real. **Mitigação:** auditoria global e local via `shap.TreeExplainer` em `Code/04_explain_edge.py`.
  3. ***Base rate fallacy* (falácia da taxa base):** em redes reais com 99%+ de tráfego benigno, mesmo FPR = 1% gera excesso de falsos alarmes. **Mitigação:** reportamos explicitamente `FPR (%)`, `PR-AUC` (Saito; Rehmsmeier, 2015) e discutimos a taxa base nas Limitações (Seção 4.4).
  4. ***Inappropriate performance measures* e *lab-only evaluation*:** evitar depender apenas de acurácia global e expor explicitamente as limitações de ambiente controlado.

## 2. Flood et al. (2024) — *Bad Design Smells in Benchmark NIDS Datasets* (IEEE EuroS&P 2024)
* **DOI verificado:** <https://doi.org/10.1109/EuroSP60621.2024.00042>
* **Contribuição para o nosso estudo:** cataloga vícios estruturais em datasets de IDS (como fluxos duplicados entre treino e teste, mistura temporal de rajadas de ataque e artefatos de captura).
* **Mitigação incorporada:** remoção auditada de duplicatas exatas (`eda_summary.json`), divisão contígua por partição de arquivo (`split_manifest.json`) e registro explícito de ameaças à validade de bancadas controladas na Seção 4.4.

## 3. Lundberg et al. (2020) — *From Local Explanations to Global Understanding with Explainable AI for Trees* (Nature Machine Intelligence)
* **DOI verificado:** <https://doi.org/10.1038/s42256-019-0138-9>
* **Contribuição para o nosso estudo:** introduz o algoritmo **`TreeExplainer`**, que computa valores SHAP exatos em tempo polinomial para modelos de árvore (Random Forest e XGBoost), eliminando a variância e o custo exponencial de aproximações por perturbação e garantindo consistência matemática — algo que a importância por impureza de Gini não satisfaz.
* **Aplicação direta:** base técnica de `Code/04_explain_edge.py` para gerar gráficos *beeswarm*, ranking médio `|SHAP|`, explicações *waterfall* de erros e seleção dos top-*k* atributos para o modelo podado de borda.
