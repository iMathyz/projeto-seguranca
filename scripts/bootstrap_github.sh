#!/usr/bin/env bash
# Cria automaticamente Labels, 8 Milestones (Sprint 1..8) e 22 Issues no GitHub via GitHub CLI (gh).
set -euo pipefail

command -v gh >/dev/null 2>&1 || { echo "Instale a GitHub CLI (gh) primeiro."; exit 1; }
gh auth status
REPO=$(gh repo view --json nameWithOwner -q .nameWithOwner)
echo "Repositório alvo: $REPO"

declare -A LABELS=(
  [setup]="0E8A16:Configuração de repositório e ambiente"
  [gestao]="5319E7:Gestão Scrum, Board e alinhamento"
  [docs]="0075CA:Documentação, README e diagramas"
  [pesquisa]="1D76DB:Revisão bibliográfica e fichamentos"
  [artigo]="D93F0B:Escrita e formatação do artigo científico"
  [code]="FBCA04:Scripts Python em Code/"
  [dados]="006B75:Dataset CICIoT2023, limpeza e splits"
  [ml]="B60205:Treinamento e avaliação de modelos"
  [xai]="C5DEF5:Explicabilidade SHAP (TreeExplainer)"
  [review]="E99695:Revisão por pares e Pull Requests"
)
for k in "${!LABELS[@]}"; do
  color="${LABELS[$k]%%:*}"
  desc="${LABELS[$k]#*:}"
  gh label create "$k" --color "$color" --description "$desc" --force >/dev/null
done

for i in {1..8}; do
  gh api "repos/$REPO/milestones" -f title="Sprint $i" -f state="open" >/dev/null 2>&1 || true
done

create_issue() {
  gh issue create --title "$1" --milestone "$2" --label "$3" --body "$4" >/dev/null
  echo "  [+] $1"
}

create_issue "[S1] Criar repositório, .gitignore e árvore de pastas" "Sprint 1" "setup,gestao" "Estrutura publicada e dados pesados no .gitignore."
create_issue "[S1] Configurar GitHub Projects Board e milestones S1–S8" "Sprint 1" "gestao" "4 colunas ativas e todos os 3 integrantes adicionados."
create_issue "[S1] Definir papéis Scrum da equipe e atualizar README.md" "Sprint 1" "docs" "Definir PO, SM e Dev entre Matheus, Vinicius e Fernando."
create_issue "[S1] Confirmar datas civis e formato final (SBC vs. ABNT UFAPE)" "Sprint 1" "gestao" "Confirmar com o Prof. Sérgio Mendonça e registrar na Issue."
create_issue "[S2] Leitura e fichamento: Neto et al. (2023) — CICIoT2023" "Sprint 2" "pesquisa" "Preencher docs/fichamentos/01_neto_2023_ciciot2023.md."
create_issue "[S2] Leitura e fichamento: Al-Shurbaji et al. (2025)" "Sprint 2" "pesquisa" "Preencher docs/fichamentos/02_al_shurbaji_2025.md."
create_issue "[S2] Leitura e fichamento: Kalakoti, Bahşi e Nõmm (2024)" "Sprint 2" "pesquisa" "Preencher docs/fichamentos/03_kalakoti_2024.md."
create_issue "[S2] Leitura e fichamento: Ullah et al. (2025)" "Sprint 2" "pesquisa" "Preencher docs/fichamentos/04_ullah_2025.md."
create_issue "[S2] Leitura e fichamento: Almahaqeri et al. (2026)" "Sprint 2" "pesquisa" "Preencher docs/fichamentos/05_almahaqeri_2026.md."
create_issue "[S2] Validar documento de referências ABNT/SBC e DOIs" "Sprint 2" "pesquisa,docs" "Revisar docs/referencias.md e docs/referencias.bib."
create_issue "[S3] Ler artigos complementares-chave (Arp, Flood, Lundberg)" "Sprint 3" "pesquisa" "Incorporar notas metodológicas sobre data snooping e TreeExplainer."
create_issue "[S3] Revisar e versionar Trabalhos Relacionados e lacuna" "Sprint 3" "artigo" "Seção 2 versionada em article/."
create_issue "[S3] Revisar e versionar Metodologia e protocolos A/B" "Sprint 3" "artigo" "Seção 3 versionada em article/."
create_issue "[S4] Validar requirements.txt e Code/setup_env.* em 2 máquinas" "Sprint 4" "code,setup" "Ambiente reproduzido por ao menos 2 integrantes."
create_issue "[S4] Publicar diagrama de arquitetura da PoC em docs/" "Sprint 4" "docs" "docs/figura_pipeline.png validado."
create_issue "[S4] Baixar CICIoT2023, converter Parquet e rodar EDA" "Sprint 4" "dados" "Gerar results/eda_summary.json e eda_class_distribution.png."
create_issue "[S5] Executar 01_prepare_data.py e auditar splits A/B (seed=42)" "Sprint 5" "code,dados" "Validar results/split_manifest.json sem vazamento."
create_issue "[S5] Executar 02_train_models.py e 03_evaluate.py (Protocolo A)" "Sprint 5" "code,ml" "Gerar Tabela 1, JSON e matrizes de confusão."
create_issue "[S6] Executar SHAP (TreeExplainer) global e local" "Sprint 6" "code,xai" "Gerar gráficos beeswarm, barras e waterfall (FP/FN)."
create_issue "[S6] Executar generalização LOCO (ataques não vistos)" "Sprint 6" "code,ml" "Gerar Tabela 2 e gráfico loco_degradation.png."
create_issue "[S7] Medir custo de borda (Passo 8) e redigir Resultados e Análise" "Sprint 7" "ml,artigo" "Gerar Tabela 3 e preencher Seção 4 com números reais."
create_issue "[S8] Integrar Artigo Rascunho 1.0 e abrir Pull Request para o PO" "Sprint 8" "artigo,review" "Abrir PR draft/artigo-v1.0 com checklist do Apêndice B e declaração SBC de IA."

echo "Concluído!"
