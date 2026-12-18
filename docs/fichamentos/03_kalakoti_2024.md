# Fichamento 03 — Kalakoti, Bahşi e Nõmm (2024)

* **Referência (ABNT):** KALAKOTI, R.; BAHŞI, H.; NÕMM, S. Improving IoT security with explainable AI: quantitative evaluation of explainability for IoT botnet detection. **IEEE Internet of Things Journal**, v. 11, n. 10, p. 18237-18254, 2024.
* **DOI verificado:** <https://doi.org/10.1109/JIOT.2024.3360626>
* **Revisão coletiva:** Matheus Windson Libório Araújo, Vinicius Freire Pereira, Fernando Vinicius dos Santos Almeida
* **Data:** 18/12/2026
* **Issue relacionada:** `#7`
* **Status:** `[x] Concluído e revisado` *(baseado no texto/metadados públicos verificados; recomenda-se consulta ao PDF completo via CAPES/CAFe UFAPE caso deseje detalhar hiperparâmetros adicionais)*

> **Regra ABNT:** exatamente três autores — citar sempre `(Kalakoti; Bahşi; Nõmm, 2024)`, sem *et al.*.

---

## 1. Problema e Objetivo
Embora modelos supervisionados e *ensembles* (como XGBoost) alcancem excelente desempenho na detecção de botnets IoT, sua natureza de caixa-preta dificulta a confiança operacional em Centros de Operação de Segurança (SOCs). O artigo propõe um arcabouço de **avaliação quantitativa de explicabilidade (XAI)** para medir objetivamente a qualidade de métodos *post-hoc* em IDS voltados a botnets IoT.

## 2. Metodologia, Seleção de Atributos e XAI
* **Seleção de atributos:** aplica **Sequential Backward Selection (SBS)** para remover atributos redundantes e reduzir a dimensionalidade de entrada preservando eficácia de detecção.
* **Classificação:** avalia classificadores de alto desempenho (com destaque para **XGBoost**) em cenários de detecção binária e multiclasse de botnets IoT.
* **Métodos XAI comparados:** **SHAP** (*SHapley Additive exPlanations*, fundamentado na teoria dos jogos cooperativos) *versus* **LIME** (*Local Interpretable Model-agnostic Explanations*, baseado em modelos substitutos lineares locais por perturbação).

## 3. Métricas Quantitativas de Explicabilidade e Achados Principais
Em vez de depender apenas de inspeção visual subjetiva, os autores mensuram quatro propriedades formais das explicações:
1. **Fidelidade (*Faithfulness*):** aderência real da explicação ao comportamento interno do classificador;
2. **Monotonicidade (*Monotonicity*):** coerência monotônica entre variações nos atributos e nas atribuições/predições;
3. **Complexidade (*Complexity*):** concisão e legibilidade humana da explicação (quanto menor, melhor);
4. **Sensibilidade (*Sensitivity*):** estabilidade da explicação diante de pequenas perturbações nos dados de entrada.

* **Conclusão central:** mantendo F1-scores acima de 99%, o **SHAP superou consistentemente o LIME** quando combinado ao **XGBoost**, entregando maior fidelidade, maior consistência, menor complexidade e melhor estabilidade.

## 4. Limitações e Conexão com o Nosso Projeto
* Não investiga o benchmark **CICIoT2023** sob protocolo *Leave-One-Category-Out* (LOCO) completo nem mede latência (µs/fluxo) e pegada em MB para *gateways* de borda.
* **Uso no nosso artigo:** fornece a justificativa científica direta (Seções 2.4, 3.3 e 4.3) para adotarmos **SHAP via `TreeExplainer`** sobre Random Forest e XGBoost em detrimento de métodos por perturbação como LIME.
