# Detecção Explicável de Botnets IoT com Aprendizado de Máquina (CICIoT2023)

Projeto de Pesquisa e Desenvolvimento da disciplina **Segurança de Informação** — Bacharelado em Ciência da Computação, **Universidade Federal do Agreste de Pernambuco (UFAPE)**, período **2026.2** (Prof. Sérgio Mendonça).

> **Pergunta de Pesquisa (Tema 8 – Botnets IoT):**  
> *Qual é o desempenho e a explicabilidade de modelos de aprendizado de máquina na detecção de botnets IoT com o CICIoT2023?*

---

## Equipe

| Integrante | E-mail institucional | Vínculo | Papel Scrum |
| :--- | :--- | :--- | :--- |
| **Vinicius Freire Pereira** | `vinicius.freire@ufape.edu.br` | Discente — BCC/UFAPE | **Product Owner (PO)** |
| **Fernando Vinicius dos Santos Almeida** | `fernando.almeida@ufape.edu.br` | Discente — BCC/UFAPE | **Scrum Master (SM)** |
| **Matheus Windson Libório Araújo** | `matheus.windson@ufape.edu.br` | Discente — BCC/UFAPE | **Time de Desenvolvimento (Dev)** |

---

## Repositório e Documentação Principal (Entrega Online)

* **Repositório Oficial (GitHub):** <https://github.com/iMathyz/projeto-seguranca>
* **Artigo Científico — Rascunho 1.0 (Formato SBC, PDF compilado — 15 págs.):** [Visualizar `article/artigo_rascunho_v1.0.pdf`](article/artigo_rascunho_v1.0.pdf)
* **Código-Fonte LaTeX SBC (pronto para Overleaf):** [`article/sbc/`](article/sbc/)
* **Pull Request da Sprint 8 (Revisão do PO):** [PR #23 (`draft/artigo-v1.0` → `main`)](https://github.com/iMathyz/projeto-seguranca/pull/23)
* **Apresentação para Vídeo — S1 a S8 (12 slides 16:9 em PDF):** [Visualizar `presentation/apresentacao_rascunho_s8.pdf`](presentation/apresentacao_rascunho_s8.pdf) · [Roteiro de Narração (~5 min)](presentation/roteiro_video_s8.md)
* **Issues e Milestones (S1–S8):** <https://github.com/iMathyz/projeto-seguranca/issues>
* **Plano de Ação – Sprints 1 a 8 (Google Docs):** [Abrir Aba 2](https://docs.google.com/document/d/1FvUXQD5ppaKmGk2WPMKUO-sy2PNscPQWDhY7tE8fk68/edit?tab=t.vlrdorxqhaw4) · [Rascunho histórico ABNT (Aba 1)](https://docs.google.com/document/d/1FvUXQD5ppaKmGk2WPMKUO-sy2PNscPQWDhY7tE8fk68/edit?tab=t.0)

---

## Escopo do Projeto (Tema 8)

* **Versão Mínima (S5):** pré-processamento sem vazamento de dados no CICIoT2023 + treinamento e avaliação de **Random Forest** e **XGBoost** (Acurácia, Precisão, Recall, Macro-F1, ROC-AUC, PR-AUC, FPR e matrizes de confusão).
* **Versão Intermediária (S6–S7):** explicabilidade global e local com **SHAP (`TreeExplainer`)** + teste de generalização para ataques não vistos (**Protocolo B – Leave-One-Category-Out, LOCO**).
* **Extensão para Borda (S7):** poda de atributos via top-*k* SHAP + medição de tamanho serializado (MB), pico de RAM (MB) e latência média e P95 (µs/fluxo); opcionalmente comparação com **MLP compacta (PyTorch)**.

![Arquitetura do Pipeline Experimental](docs/figura_pipeline.png)

---

## Estrutura do Repositório

```text
projeto-seguranca/
├── README.md                          # Visão geral, equipe, reprodução e cronograma
├── .gitignore                         # Ignora datasets brutos/Parquet, modelos binários e venv
├── requirements.txt                   # Dependências Python fixadas
├── Code/                              # Pipeline reproduzível (Passos 1–8 do Tema 8)
│   ├── setup_env.sh                   # Setup do ambiente (Linux / macOS / Colab)
│   ├── setup_env.ps1                  # Setup do ambiente (Windows PowerShell)
│   ├── utils.py                       # Mapeamento 33 ataques -> 7 categorias + utilitários
│   ├── 01_prepare_data.py             # Passos 1–3: limpeza, Parquet, EDA e split anti-vazamento
│   ├── 02_train_models.py             # Passo 4: escalonamento no treino, RF, XGBoost (+ MLP opc.)
│   ├── 03_evaluate.py                 # Passos 5 e 7: métricas (Tabela 1), curvas e LOCO (Tabela 2)
│   ├── 04_explain_edge.py             # Passos 6 e 8: SHAP TreeExplainer e custo de borda (Tabela 3)
│   └── run_all.py                     # Execução sequencial do pipeline completo
├── notebooks/                         # Exploração interativa (EDA / Colab)
├── docs/
│   ├── figura_pipeline.png            # Diagrama da arquitetura anti-vazamento (S4)
│   ├── figura_cronograma.png          # Roadmap Sprints 1–8
│   ├── referencias.md                 # 25 referências verificadas em ABNT NBR 6023:2018 (S2)
│   ├── referencias.bib                # Base BibTeX para eventual exportação em formato SBC
│   ├── BACKLOG_18_ISSUES.md           # Backlog completo (18 Issues) para cadastro no GitHub
│   ├── fichamentos/                   # Fichamentos dos 5 artigos-base do Tema 8 (S2)
│   └── sprint_reviews/                # Roteiros cronometrados (≤ 5 min) para S1–S8
├── results/                           # Métricas (JSON/CSV) e figuras reais (PNG 300 DPI)
├── presentation/                      # Slides 16:9 (Beamer PDF/LaTeX) e roteiro do vídeo (S8)
├── article/                           # Artigo oficial em Formato SBC (LaTeX + PDF) e Markdown (S3–S8)
│   ├── sbc/                           # Fonte LaTeX SBC (artigo_sbc.tex, estilos, .bib, figuras 300 DPI)
│   ├── artigo_rascunho_v1.0.pdf       # PDF compilado do Rascunho 1.0 (em PR #23 / draft/artigo-v1.0)
│   └── rascunho_artigo_v0.md          # Espelho Markdown atualizado ao longo das Sprints 3–7
├── scripts/                           # Automação de criação de labels, milestones e Issues via gh CLI
└── .github/                           # Templates de Issue e Pull Request (Checklist Apêndice B)
```

---

## Cronograma até a Sprint 8 (Aulas: Quintas e Sextas • Entrega S8: 18/12/2026)

> Calendário semanal ajustado às aulas de **quinta e sexta-feira** (Sprints de 7 dias), com entrega consolidada até a Etapa 8 em **sexta-feira, 18/12/2026** (*entrega online*).

| Sprint | Aulas (Qui / Sex) | Foco | Entregável no GitHub |
| :---: | :---: | :--- | :--- |
| **S1** | 29/10 e 30/10/2026 | Iniciação e Planejamento | Repositório criado, `README.md`, `.gitignore`, Board (4 colunas) e **≥ 10 Issues** (22 cadastradas). |
| **S2** | 05/11 e 06/11/2026 | Revisão Bibliográfica I | 5 fichamentos em `docs/fichamentos/`, Issues de leitura fechadas, `docs/referencias.md`. |
| **S3** | 12/11 e 13/11/2026 | Revisão II e Metodologia | Seções "Trabalhos Relacionados" e "Metodologia" versionadas em `article/`. |
| **S4** | 19/11 e 20/11/2026* | Setup da Implementação | `requirements.txt`, `Code/setup_env.*`, `docs/figura_pipeline.png` e download do CICIoT2023. |
| **S5** | 26/11 e 27/11/2026 | Implementação (Parte I) | 1ª versão funcional da PoC (`01_prepare_data.py` executado + EDA em `results/`). |
| **S6** | 03/12 e 04/12/2026 | Implementação (Parte II) | Treino e métricas iniciais (`02_train_models.py`, `03_evaluate.py` + esboço de Resultados). |
| **S7** | 10/12 e 11/12/2026 | Análise e Discussão | LOCO, SHAP, análise de borda (`04_explain_edge.py`), dados/gráficos em `results/` + Seção 4 completa. |
| **S8** | 17/12 e **18/12/2026** | Artigo Rascunho 1.0 | Artigo completo em **Formato SBC (LaTeX + PDF)** + **Pull Request `#23`** (`draft/artigo-v1.0`) para o PO. |

*\*Nota: 20/11/2026 é feriado nacional (Dia da Consciência Negra); entrega da S4 antecipada para Qui 19/11 ou submetida online.*

---

## Como Reproduzir o Experimento

### 1. Configurar o ambiente isolado
**Windows (PowerShell):**
```powershell
.\Code\setup_env.ps1
.\.venv\Scripts\Activate.ps1
```
**Linux / macOS:**
```bash
bash Code/setup_env.sh
source .venv/bin/activate
```

### 2. Baixar o dataset público CICIoT2023
1. Acesse o portal oficial do Canadian Institute for Cybersecurity (UNB):  
   <https://www.unb.ca/cic/datasets/iotdataset-2023.html>
2. Coloque os arquivos `.csv` baixados em `data/raw/` (esta pasta está no `.gitignore` e **nunca** deve ser enviada ao GitHub).
3. O experimento oficial reportado no artigo utilizou o bloco contíguo de **10 partições oficiais `MERGED_CSV`** (`Merged01.csv`–`Merged10.csv`, 7.307.342 fluxos brutos / 4.533.364 fluxos únicos após deduplicação, 39 atributos + `Label`, todas as 34 classes preservadas), passando `--max-files 10` (7 treino, 2 validação, 1 teste).

### 3. Executar o pipeline (Passos 1 a 8 do Tema 8)
```bash
# Passo 1–3: Limpeza, conversão Parquet float32, EDA e split por partição sem vazamento
python Code/01_prepare_data.py --raw-dir data/raw --out-dir data/processed --results-dir results --max-files 25

# Passo 4: Escalonamento (fit apenas no treino) + treino RF e XGBoost (adicione --train-mlp para MLP PyTorch)
python Code/02_train_models.py --data-dir data/processed --models-dir models --results-dir results

# Passo 5 e 7: Protocolo A (Tabela 1 + matrizes + curvas) e Protocolo B / LOCO (Tabela 2)
python Code/03_evaluate.py --data-dir data/processed --models-dir models --results-dir results

# Passo 6 e 8: SHAP TreeExplainer (figuras) + XGBoost podado top-k e custo de borda (Tabela 3)
python Code/04_explain_edge.py --data-dir data/processed --models-dir models --results-dir results --top-k 20
```
Ou execute tudo em sequência:
```bash
python Code/run_all.py --raw-dir data/raw --max-files 25 --top-k 20
```

> **Teste rápido sem baixar o dataset (validação de ambiente):**  
> `python Code/run_all.py --demo-synthetic --out-root tmp_smoke_test`  
> *(Use apenas para testar se o código roda no seu computador; **nunca** reporte números sintéticos no artigo!)*

---

## Fluxo Scrum e Convenções Git

* **Board (GitHub Projects):** `Backlog` → `Em Andamento` → `Em Revisão` → `Concluído`.
* **Branches:** `docs/<assunto>`, `feat/<assunto>`, `exp/<assunto>`, `draft/artigo-v1.0`.
* **Commits semânticos vinculados a Issues:** `feat: implementa split LOCO sem vazamento (Closes #16)`.
* **Sprint Review (entrega online):** máximo estrito de **5 minutos** (meta de ensaio: 4 min 30 s, com compartilhamento de tela do GitHub/gráficos ou vídeo curto).

---

## Ética, Segurança e Uso de IA Generativa

* Todos os experimentos utilizam exclusivamente dados públicos do CICIoT2023 (UNB) em ambiente computacional isolado — sem execução de *malware* real nem varredura de redes externas.
* Todas as referências e DOIs em `docs/referencias.md` foram verificados individualmente.
* Em conformidade com o **Código de Conduta para Autores em Publicações da SBC**, eventual apoio de ferramentas de inteligência artificial generativa (na organização do plano, revisão textual ou suporte a código auxiliar) deve ser declarado explicitamente no artigo, recaindo integralmente sobre os autores a execução empírica, validação e responsabilidade científica dos resultados.
