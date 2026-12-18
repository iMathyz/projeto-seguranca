# Cria automaticamente Labels, 8 Milestones (Sprint 1..8) e 22 Issues no GitHub via GitHub CLI (gh).
# Pré-requisitos:
#   1. Instalar GitHub CLI: winget install --id GitHub.cli
#   2. Autenticar:          gh auth login
#   3. Ter feito push deste repositório para o GitHub (remote 'origin' configurado).

$ErrorActionPreference = "Stop"

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Error "GitHub CLI (gh) não encontrada. Instale com: winget install --id GitHub.cli"
}

Write-Host "=== Verificando autenticação e repositório remoto ==="
gh auth status
$repo = (gh repo view --json nameWithOwner -q .nameWithOwner)
Write-Host "Repositório alvo: $repo"

Write-Host "`n=== [1/3] Criando Labels ==="
$labels = @(
    @{ name = "setup";    color = "0E8A16"; desc = "Configuração de repositório e ambiente" },
    @{ name = "gestao";   color = "5319E7"; desc = "Gestão Scrum, Board e alinhamento" },
    @{ name = "docs";     color = "0075CA"; desc = "Documentação, README e diagramas" },
    @{ name = "pesquisa"; color = "1D76DB"; desc = "Revisão bibliográfica e fichamentos" },
    @{ name = "artigo";   color = "D93F0B"; desc = "Escrita e formatação do artigo científico" },
    @{ name = "code";     color = "FBCA04"; desc = "Scripts Python em Code/" },
    @{ name = "dados";    color = "006B75"; desc = "Dataset CICIoT2023, limpeza e splits" },
    @{ name = "ml";       color = "B60205"; desc = "Treinamento e avaliação de modelos" },
    @{ name = "xai";      color = "C5DEF5"; desc = "Explicabilidade SHAP (TreeExplainer)" },
    @{ name = "review";   color = "E99695"; desc = "Revisão por pares e Pull Requests" }
)
foreach ($l in $labels) {
    gh label create $l.name --color $l.color --description $l.desc --force | Out-Null
}
Write-Host "Labels criadas/atualizadas."

Write-Host "`n=== [2/3] Criando Milestones (Sprint 1 a Sprint 8) ==="
$milestones = @(
    "Sprint 1", "Sprint 2", "Sprint 3", "Sprint 4",
    "Sprint 5", "Sprint 6", "Sprint 7", "Sprint 8"
)
foreach ($m in $milestones) {
    try {
        gh api "repos/$repo/milestones" -f title="$m" -f state="open" | Out-Null
    } catch {
        # Já existe
    }
}
Write-Host "Milestones criadas."

Write-Host "`n=== [3/3] Criando Issues do Backlog (Sprints 1 a 8) ==="
$issues = @(
    @{ t="[S1] Criar repositório, .gitignore e árvore de pastas"; m="Sprint 1"; l="setup,gestao"; b="Papel: SM`nCritério de Aceite: Repositório publicado, .gitignore ignorando CSVs/Parquet/modelos e pastas Code/, docs/, results/, article/ ativas." },
    @{ t="[S1] Configurar GitHub Projects Board e milestones S1–S8"; m="Sprint 1"; l="gestao"; b="Papel: SM`nCritério de Aceite: Board com 4 colunas (Backlog, Em Andamento, Em Revisão, Concluído) e os 3 integrantes adicionados." },
    @{ t="[S1] Definir papéis Scrum da equipe e atualizar README.md"; m="Sprint 1"; l="docs"; b="Papel: PO`nCritério de Aceite: Definir quem é PO, SM e Dev entre Matheus, Vinicius e Fernando no README.md e no Google Docs." },
    @{ t="[S1] Confirmar datas civis e formato final (SBC vs. ABNT UFAPE)"; m="Sprint 1"; l="gestao"; b="Papel: PO`nCritério de Aceite: Confirmar com o Prof. Sérgio Mendonça e registrar decisão em comentário nesta Issue." },
    @{ t="[S2] Leitura e fichamento: Neto et al. (2023) — CICIoT2023"; m="Sprint 2"; l="pesquisa"; b="DOI: https://doi.org/10.3390/s23135941`nCritério de Aceite: Preencher docs/fichamentos/01_neto_2023_ciciot2023.md e fechar esta Issue." },
    @{ t="[S2] Leitura e fichamento: Al-Shurbaji et al. (2025)"; m="Sprint 2"; l="pesquisa"; b="DOI: https://doi.org/10.1109/ACCESS.2025.3526711`nCritério de Aceite: Preencher docs/fichamentos/02_al_shurbaji_2025.md e fechar esta Issue." },
    @{ t="[S2] Leitura e fichamento: Kalakoti, Bahşi e Nõmm (2024)"; m="Sprint 2"; l="pesquisa"; b="DOI: https://doi.org/10.1109/JIOT.2024.3360626`nCritério de Aceite: Preencher docs/fichamentos/03_kalakoti_2024.md e fechar esta Issue." },
    @{ t="[S2] Leitura e fichamento: Ullah et al. (2025)"; m="Sprint 2"; l="pesquisa"; b="DOI: https://doi.org/10.1038/s41598-025-16553-w`nCritério de Aceite: Preencher docs/fichamentos/04_ullah_2025.md e fechar esta Issue." },
    @{ t="[S2] Leitura e fichamento: Almahaqeri et al. (2026)"; m="Sprint 2"; l="pesquisa"; b="DOI: https://doi.org/10.1038/s41598-026-47399-5`nCritério de Aceite: Preencher docs/fichamentos/05_almahaqeri_2026.md e fechar esta Issue." },
    @{ t="[S2] Validar documento de referências ABNT/SBC e DOIs"; m="Sprint 2"; l="pesquisa,docs"; b="Papel: PO`nCritério de Aceite: Revisar docs/referencias.md e docs/referencias.bib (100% dos DOIs verificados)." },
    @{ t="[S3] Ler artigos complementares-chave (Arp, Flood, Lundberg)"; m="Sprint 3"; l="pesquisa"; b="Papel: Dev`nCritério de Aceite: Conferir notas metodológicas contra data snooping, design smells e TreeExplainer." },
    @{ t="[S3] Revisar e versionar Trabalhos Relacionados e lacuna"; m="Sprint 3"; l="artigo"; b="Papel: PO/Dev`nCritério de Aceite: Seção 2 e quadros comparativos revisados e sincronizados em article/." },
    @{ t="[S3] Revisar e versionar Metodologia e protocolos A/B"; m="Sprint 3"; l="artigo"; b="Papel: Dev`nCritério de Aceite: Seção 3 (barreira anti-vazamento, LOCO, SHAP, métricas) revisada em article/." },
    @{ t="[S4] Validar requirements.txt e Code/setup_env.* em 2 máquinas"; m="Sprint 4"; l="code,setup"; b="Papel: Dev`nCritério de Aceite: Ambiente Python reproduzido por pelo menos 2 integrantes." },
    @{ t="[S4] Publicar diagrama de arquitetura da PoC em docs/"; m="Sprint 4"; l="docs"; b="Papel: Dev`nCritério de Aceite: docs/figura_pipeline.png validado e apresentado na Sprint Review 4." },
    @{ t="[S4] Baixar CICIoT2023, converter Parquet e rodar EDA"; m="Sprint 4"; l="dados"; b="Papel: Dev`nCritério de Aceite: Baixar CSVs do CICIoT2023 em data/raw/ e gerar results/eda_summary.json e eda_class_distribution.png." },
    @{ t="[S5] Executar 01_prepare_data.py e auditar splits A/B (seed=42)"; m="Sprint 5"; l="code,dados"; b="Papel: Dev`nCritério de Aceite: results/split_manifest.json commitado e validado sem sobreposição de arquivos entre treino/val/teste." },
    @{ t="[S5] Executar 02_train_models.py e 03_evaluate.py (Protocolo A)"; m="Sprint 5"; l="code,ml"; b="Papel: Dev`nCritério de Aceite: Tabela 1 (tabela1_protocolo_a.csv), metrics_protocolo_a.json, matrizes de confusão e curvas ROC/PR commitadas." },
    @{ t="[S6] Executar SHAP (TreeExplainer) global e local"; m="Sprint 6"; l="code,xai"; b="Papel: Dev`nCritério de Aceite: Gráficos beeswarm, barras e waterfall (FP/FN) + shap_feature_ranking.csv commitados em results/." },
    @{ t="[S6] Executar generalização LOCO (ataques não vistos)"; m="Sprint 6"; l="code,ml"; b="Papel: Dev`nCritério de Aceite: Tabela 2 (tabela2_loco.csv), metrics_loco.json e loco_degradation.png commitados em results/." },
    @{ t="[S7] Medir custo de borda (Passo 8) e redigir Resultados e Análise"; m="Sprint 7"; l="ml,artigo"; b="Papel: Dev/PO`nCritério de Aceite: Tabela 3 (tabela3_edge.csv) + Seção 4 completa com números reais e discussão crítica." },
    @{ t="[S8] Integrar Artigo Rascunho 1.0 e abrir Pull Request para o PO"; m="Sprint 8"; l="artigo,review"; b="Papel: Todos`nCritério de Aceite: Branch draft/artigo-v1.0 com artigo completo (Resumos/Conclusão atualizados + declaração SBC de IA) e PR revisado pelo PO." }
)

foreach ($it in $issues) {
    gh issue create --title $it.t --body $it.b --label $it.l --milestone $it.m | Out-Null
    Write-Host "  [+] $($it.t)"
}
Write-Host "`nConcluído! Todas as 22 Issues, 8 Milestones e 10 Labels foram criadas em $repo."
