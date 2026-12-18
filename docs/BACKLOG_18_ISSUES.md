# Product Backlog Inicial — 18 Issues (Sprints 1 a 8)

> Espelho exato do **Apêndice A (Quadro 8)** do Plano de Ação, superando o mínimo de **10 Issues** exigido na Sprint 1.  
> **Dica para Sprint 2:** desdobre a Issue `#5` em **5 sub-issues individuais** (uma por artigo-base) para maximizar a rastreabilidade de fechamento de Issues de leitura no GitHub.

## Rótulos (Labels) sugeridos
`setup`, `gestao`, `docs`, `pesquisa`, `artigo`, `code`, `dados`, `ml`, `xai`, `review`

## Milestones sugeridas
`Sprint 1`, `Sprint 2`, `Sprint 3`, `Sprint 4`, `Sprint 5`, `Sprint 6`, `Sprint 7`, `Sprint 8`

## Quadro Kanban (GitHub Projects)
4 colunas: `Backlog` | `Em Andamento` | `Em Revisão` | `Concluído`

---

## Lista das 18 Issues

| # | Título | Sprint | Papel | Labels | Critério de Aceite |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | `[S1] Criar repositório, .gitignore e árvore de pastas` | Sprint 1 | SM | `setup`, `gestao` | Estrutura publicada no GitHub e CSVs/Parquet ignorados. |
| 2 | `[S1] Configurar GitHub Projects Board e milestones S1–S8` | Sprint 1 | SM | `gestao` | 4 colunas ativas e todos os 3 membros adicionados. |
| 3 | `[S1] Definir papéis Scrum da equipe e atualizar README.md` | Sprint 1 | PO | `docs` | Papéis (PO/SM/Dev), tema, escopo e pergunta de pesquisa publicados. |
| 4 | `[S1] Confirmar datas civis e formato final (SBC vs. ABNT)` | Sprint 1 | PO | `gestao` | Decisão do Prof. Sérgio Mendonça registrada em comentário na Issue. |
| 5 | `[S2] Fichar os 5 artigos-base do Tema 8` | Sprint 2 | Todos | `pesquisa` | 5 arquivos preenchidos em `docs/fichamentos/` (desdobrar em 5 sub-issues). |
| 6 | `[S2] Validar documento de referências ABNT/SBC e DOIs` | Sprint 2 | PO | `pesquisa`, `docs` | `docs/referencias.md` e `.bib` conferidos (100% DOIs válidos). |
| 7 | `[S3] Ler artigos complementares-chave (Arp, Flood, Lundberg)` | Sprint 3 | Dev | `pesquisa` | Notas incorporadas ao desenho metodológico e limitações. |
| 8 | `[S3] Revisar e versionar Trabalhos Relacionados e lacuna` | Sprint 3 | PO/Dev | `artigo` | Seção 2 + quadros comparativos versionados em `article/`. |
| 9 | `[S3] Revisar e versionar Metodologia e protocolos A/B` | Sprint 3 | Dev | `artigo` | Seção 3 com barreira anti-vazamento, LOCO e métricas em `article/`. |
| 10 | `[S4] Validar requirements.txt e Code/setup_env.* em 2 máquinas` | Sprint 4 | Dev | `code`, `setup` | Ambiente reproduzido por ao menos 2 integrantes (local ou Colab). |
| 11 | `[S4] Publicar diagrama de arquitetura da PoC em docs/` | Sprint 4 | Dev | `docs` | `docs/figura_pipeline.png` verificado e coerente com a Metodologia. |
| 12 | `[S4] Baixar CICIoT2023, converter Parquet e rodar EDA` | Sprint 4 | Dev | `dados` | `results/eda_summary.json` e `eda_class_distribution.png` gerados com dados reais. |
| 13 | `[S5] Executar 01_prepare_data.py e auditar splits A/B (seed=42)` | Sprint 5 | Dev | `code`, `dados` | `results/split_manifest.json` salvo e validado sem vazamento de dados. |
| 14 | `[S5] Executar 02_train_models.py e 03_evaluate.py (Protocolo A)` | Sprint 5 | Dev | `code`, `ml` | Tabela 1 (`tabela1_protocolo_a.csv`), JSON e matrizes de confusão salvas. |
| 15 | `[S6] Executar SHAP (TreeExplainer) global e local` | Sprint 6 | Dev | `code`, `xai` | Gráficos *beeswarm*, barras e *waterfall* (FP/FN) salvos em `results/`. |
| 16 | `[S6] Executar generalização LOCO (ataques não vistos)` | Sprint 6 | Dev | `code`, `ml` | Tabela 2 (`tabela2_loco.csv`) com ΔRecall, F1 e PR-AUC por categoria retida. |
| 17 | `[S7] Medir custo de borda (Passo 8) e redigir Resultados e Análise` | Sprint 7 | Dev/PO | `ml`, `artigo` | Tabela 3 (`tabela3_edge.csv`) + Seção 4 reescrita com dados reais. |
| 18 | `[S8] Integrar Artigo Rascunho 1.0 e abrir Pull Request para o PO` | Sprint 8 | Todos | `artigo`, `review` | Branch `draft/artigo-v1.0` revisada pelo PO com checklist do Apêndice B + declaração SBC de IA. |

> **Automação:** caso tenha a GitHub CLI (`gh`) instalada e autenticada (`gh auth login`), execute `.\scripts\bootstrap_github.ps1` (Windows) ou `bash scripts/bootstrap_github.sh` (Linux/macOS) para criar automaticamente todas as labels, milestones e 22 Issues (incluindo as 5 leituras individuais da Sprint 2).
