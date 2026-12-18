# Artigo Científico (`article/`)

Esta pasta mantém o histórico versionado em Git do artigo científico, cumprindo os requisitos de versionamento das Sprints 3, 6, 7 e 8 do Roteiro da disciplina.

## Fonte Principal Formatada (Google Docs)
* **Aba 1 – Artigo Científico (ABNT NBR 6022 – Template UFAPE):**  
  <https://docs.google.com/document/d/1FvUXQD5ppaKmGk2WPMKUO-sy2PNscPQWDhY7tE8fk68/edit?tab=t.0>
* **Aba 2 – Plano de Ação (Sprints 1–8):**  
  <https://docs.google.com/document/d/1FvUXQD5ppaKmGk2WPMKUO-sy2PNscPQWDhY7tE8fk68/edit?tab=t.vlrdorxqhaw4>

## Arquivos nesta Pasta
* `rascunho_artigo_v0.md` — Espelho em Markdown do texto atual da Aba 1 (com autores reais, fundamentação, metodologia, estrutura da Seção 4 e 25 referências).
* *(Sprint 8)* Exportar o PDF consolidado (em **Formato SBC** ou **ABNT UFAPE**, conforme confirmação do Prof. Sérgio Mendonça) como `article/artigo_rascunho_v1.0.pdf` na branch `draft/artigo-v1.0` e abrir **Pull Request para revisão do PO**.

## Fluxo Obrigatório da Sprint 8
```bash
git checkout -b draft/artigo-v1.0
# 1. Atualizar Tabelas 1, 2 e 3 + gráficos reais + Resumo/Abstract/Conclusões + declaração SBC de IA
# 2. Exportar o PDF atualizado para article/artigo_rascunho_v1.0.pdf
git add article/ results/
git commit -m "docs(artigo): consolida Rascunho 1.0 com resultados reais (Closes #22)"
git push -u origin draft/artigo-v1.0
# 3. Abrir Pull Request no GitHub para revisão do Product Owner usando o checklist do Apêndice B
```
