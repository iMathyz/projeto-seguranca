# Roteiros Cronometrados das Sprint Reviews (S1 a S8)

> **Regra obrigatória do Roteiro da disciplina (50% da nota):** cada apresentação semanal tem **limite ESTRITO de 5 minutos**.  
> **Meta de ensaio:** **4 min 30 s** (3 min para *o que foi feito/entregue* + 1 min 30 s para *foco da próxima semana* + 30 s de folga).  
> **Dica:** 1 apresentador principal por sprint (em rodízio entre Matheus, Vinicius e Fernando) + 4 a 6 slides limpos.

---

## Sprint 1 — Iniciação e Planejamento (5 min)
* **0:00–0:45** Tema 8 (Botnets IoT / CICIoT2023), justificativa e pergunta de pesquisa.
* **0:45–2:00** Escopo em 3 níveis (Mínima: RF+XGBoost; Intermediária: +SHAP e LOCO; Borda: top-*k* + latência/MB) e equipe (3 integrantes + papéis PO/SM/Dev).
* **2:00–3:15** Demonstração ao vivo do **GitHub** (repositório, árvore de pastas, Board com 4 colunas e ≥ 10 Issues cadastradas).
* **3:15–4:30** **Foco da Sprint 2:** leitura/fichamento dos 5 artigos-base + validação de referências ABNT/SBC.

## Sprint 2 — Revisão Bibliográfica I (5 min)
* **0:00–2:30** Síntese dos **5 artigos-base** (Neto 2023, Al-Shurbaji 2025, Kalakoti/Bahşi/Nõmm 2024, Ullah 2025, Almahaqeri 2026).
* **2:30–3:15** Evidência no GitHub: `docs/fichamentos/`, `docs/referencias.md` (DOIs verificados) e Issues de leitura fechadas.
* **3:15–4:30** **Foco da Sprint 3:** fechar lacuna de pesquisa e versionar Trabalhos Relacionados + Metodologia.

## Sprint 3 — Revisão Bibliográfica II e Metodologia (5 min)
* **0:00–1:30** Quadro comparativo da literatura e **lacuna exata** (integração barreira anti-vazamento + LOCO + TreeExplainer + custo em borda no CICIoT2023).
* **1:30–3:00** Metodologia: pré-processamento, Protocolo A (partição/tempo), Protocolo B (LOCO), modelos, métricas (Macro-F1, PR-AUC, FPR) e SHAP.
* **3:00–3:30** Evidência no GitHub: seções 2 e 3 versionadas em `article/`.
* **3:30–4:30** **Foco da Sprint 4:** setup do ambiente Python em `Code/`, download do CICIoT2023 e diagrama da PoC.

## Sprint 4 — Planejamento da Implementação / Setup (5 min)
* **0:00–1:30** Ambiente configurado (`requirements.txt`, `Code/setup_env.*`, Python/hardware da máquina ou Colab) e download do CICIoT2023.
* **1:30–3:15** Apresentação do **Diagrama de Arquitetura da PoC** (`docs/figura_pipeline.png`) destacando a barreira anti-vazamento.
* **3:15–4:30** **Foco da Sprint 5:** executar `01_prepare_data.py` (limpeza, Parquet, EDA, splits) e entregar 1ª versão funcional da PoC.

## Sprint 5 — Implementação (Parte I) (5 min)
* **0:00–2:00** Demonstração da 1ª parte funcional (`Code/01_prepare_data.py`): volume de partições usadas, `NaN`/`Inf` e duplicatas removidos, distribuição das 8 classes (`results/eda_class_distribution.png`).
* **2:00–3:15** Prova da barreira anti-vazamento (`results/split_manifest.json` sem sobreposição de arquivos entre treino/val/teste) + commits no GitHub.
* **3:15–4:30** **Foco da Sprint 6:** rodar `02_train_models.py` e `03_evaluate.py` (RF, XGBoost e primeiras métricas da Tabela 1).

## Sprint 6 — Implementação (Parte II) (5 min)
* **0:00–2:30** Primeiros resultados reais do **Protocolo A** (Tabela 1: RF vs. XGBoost em binária e 8 classes; matrizes de confusão e curva PR-AUC).
* **2:30–3:15** Comparação preliminar com Almahaqeri *et al.* (2026) + commits/testes e esboço da Seção 4 no GitHub.
* **3:15–4:30** **Foco da Sprint 7:** rodar LOCO (ataques não vistos), SHAP (`TreeExplainer`) e medição de borda (MB/RAM/µs).

## Sprint 7 — Análise e Discussão dos Resultados (5 min)
* **0:00–1:30** **Protocolo B (LOCO – Tabela 2):** quais ataques não vistos sofreram maior queda de Recall (`ΔRecall`) e por quê.
* **1:30–2:45** **Explicabilidade SHAP:** gráficos *beeswarm*, barras e 1 caso *waterfall* (o que o modelo realmente aprendeu).
* **2:45–3:30** **Viabilidade na Borda (Tabela 3):** disco (MB), RAM, latência média/P95 (µs) e efeito da poda top-*k* SHAP + dados em `results/`.
* **3:30–4:30** **Foco da Sprint 8:** integrar o **Artigo Rascunho 1.0** completo e abrir Pull Request para revisão do PO.

## Sprint 8 — Artigo Rascunho 1.0 (5 min)
* **0:00–2:45** Walkthrough de coerência do **Rascunho 1.0** (Introdução → Lacuna → Metodologia → Resultados completos nas Tabelas 1–3 e figuras → Considerações Finais → 25 Referências + declaração SBC de IA).
* **2:45–3:30** Demonstração do **Pull Request `draft/artigo-v1.0`** revisado pelo PO com o checklist do Apêndice B.
* **3:30–4:30** **Foco da Sprint 9:** refinamento das conclusões, trabalhos futuros e revisão de linguagem/formatação.
