# Fichamento 05 — Almahaqeri et al. (2026)

* **Referência (ABNT):** ALMAHAQERI, S. A. *et al.* An optimized gradient boosting framework for IoT intrusion detection: a comprehensive evaluation on the CICIoT2023 dataset. **Scientific Reports**, v. 16, 16909, 2026.
* **DOI verificado (Open Access):** <https://doi.org/10.1038/s41598-026-47399-5>
* **Revisão coletiva:** Matheus Windson Libório Araújo, Vinicius Freire Pereira, Fernando Vinicius dos Santos Almeida
* **Data:** 18/12/2026
* **Issue relacionada:** `#9`
* **Status:** `[x] Concluído e revisado`

---

## 1. Problema e Objetivo
Desenvolver um arcabouço otimizado baseado em *gradient boosting* para detecção de intrusão em IoT focado no **CICIoT2023**, buscando equilibrar altíssima acurácia preditiva com leveza computacional adequada a *gateways* de borda. Constitui o **principal estudo de referência (baseline)** para as Tabelas 1 e 3 do nosso artigo.

## 2. Pré-processamento, Seleção de Atributos e Modelos
* **Desbalanceamento:** emprega **subamostragem estratificada (*stratified undersampling*)** para conter o desequilíbrio extremo do CICIoT2023 sem descartar representatividade das classes.
* **Redução de dimensionalidade:** utiliza seleção de atributos baseada em **ganho de informação (*gain-based feature selection*)**, reduzindo o espaço original de **46 atributos para 23 atributos** (redução de 50%).
* **Estudo de ablação da poda (46 → 23 atributos):**
  * Redução de **30% a 51%** na latência de inferência;
  * Redução de **33% a 40%** no tempo de treinamento;
  * Variação de acurácia limitada a **±0,014 pontos percentuais**.

## 3. Resultados de Referência no CICIoT2023
Os autores avaliam as três granularidades do CICIoT2023 (binária, 8 famílias e 34 classes individuais):
* **Classificação Binária (XGBoost, 23 atributos):** acurácia de **99,61%**, **Macro-F1 de 0,995** e latência média de inferência de **0,355 µs/amostra**;
* **Classificação em 8 Classes (XGBoost):** elevada acurácia global (~99,59%) com Macro-F1 na faixa de ~0,89, evidenciando ganho expressivo sobre o baseline original de Neto *et al.* (2023);
* **Classificação em 34 Classes:** mantém forte capacidade discriminativa mesmo sob o subconjunto reduzido de 23 variáveis.

## 4. Limitações e Lacuna para o Nosso Projeto
* Embora use importância global por ganho para seleção de atributos, **não aplica SHAP local (*waterfall*) nem *beeswarm*** para auditar erros específicos (falsos positivos e falsos negativos) ou detectar correlações espúrias;
* **Não executa protocolo Leave-One-Category-Out (LOCO)** para quantificar a degradação diante de categorias de ataque completamente ausentes do treinamento;
* **Uso no nosso artigo:** benchmark numérico direto nas **Tabelas 1 e 3** e discussão da Seção 4.4 sobre o compromisso entre número de atributos, latência em borda e transparência decisória.
