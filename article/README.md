# Artigo Científico (`article/`)

Esta pasta mantém o histórico versionado em Git do artigo científico no **formato oficial da Sociedade Brasileira de Computação (SBC)** (LaTeX + PDF), cumprindo integralmente os requisitos das Sprints 3, 6, 7 e 8 do Roteiro da disciplina.

## Entregável Principal — Formato SBC (Sprint 8 / PR #23)

* **PDF Compilado (Rascunho 1.0 — 15 páginas, padrão SBC):**  
  `article/artigo_rascunho_v1.0.pdf` ([Visualizar na branch `draft/artigo-v1.0`](https://github.com/iMathyz/projeto-seguranca/blob/draft/artigo-v1.0/article/artigo_rascunho_v1.0.pdf))
* **Código-Fonte LaTeX SBC (`article/sbc/`):**  
  [`artigo_sbc.tex`](https://github.com/iMathyz/projeto-seguranca/blob/draft/artigo-v1.0/article/sbc/artigo_sbc.tex), `sbc-template.sty`, `sbc.bst`, `caption2.sty`, `referencias.bib` (24 referências verificadas com DOIs) e `figuras/` (6 figuras reais em 300 DPI).
* **Pull Request para Revisão do Product Owner (Vinicius Freire):**  
  <https://github.com/iMathyz/projeto-seguranca/pull/23>

## Como Compilar o Artigo SBC

### Opção 1 — Overleaf (online, sem instalação local)
1. Envie o conteúdo da pasta `article/sbc/` (ou o pacote ZIP `artigo_sbc_overleaf.zip`) para um novo projeto no [Overleaf](https://www.overleaf.com/).
2. Defina `artigo_sbc.tex` como documento principal (*Main document*) e compilador `pdfLaTeX` (ou `XeLaTeX`).
3. Clique em **Recompile** — o template usa `\usepackage[T1]{fontenc}` + `sbc-template.sty` (`times`) e compila sem dependências externas.

### Opção 2 — Localmente com Tectonic ou TeX Live
```bash
cd article/sbc
# Com Tectonic:
tectonic -X compile artigo_sbc.tex

# Ou com TeX Live (pdflatex + bibtex):
pdflatex artigo_sbc.tex && bibtex artigo_sbc && pdflatex artigo_sbc.tex && pdflatex artigo_sbc.tex
```

## Arquivos nesta Pasta
* `sbc/` — Pacote LaTeX oficial SBC completo (`artigo_sbc.tex`, estilos SBC, `referencias.bib`, `figuras/*.png` e `artigo_sbc.pdf`).
* `artigo_rascunho_v1.0.pdf` — PDF final compilado do Rascunho 1.0 em formato SBC (na branch `draft/artigo-v1.0` / PR `#23`).
* `artigo_rascunho_v1.0.md` — Versão consolidada em Markdown do Rascunho 1.0 com todos os resultados reais (na branch `draft/artigo-v1.0` / PR `#23`).
* `rascunho_artigo_v0.md` — Espelho versionado em Markdown atualizado ao longo das Sprints 3–7.

## Histórico de Rascunho Colaborativo (Google Docs)
* **Aba 1 – Rascunho Inicial (ABNT UFAPE):** <https://docs.google.com/document/d/1FvUXQD5ppaKmGk2WPMKUO-sy2PNscPQWDhY7tE8fk68/edit?tab=t.0>
* **Aba 2 – Plano de Ação (Sprints 1–8):** <https://docs.google.com/document/d/1FvUXQD5ppaKmGk2WPMKUO-sy2PNscPQWDhY7tE8fk68/edit?tab=t.vlrdorxqhaw4>
