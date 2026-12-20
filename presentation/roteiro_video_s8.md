# Roteiro de Gravação do Vídeo — Apresentação do Projeto (Sprints 1 a 8)

* **Slides (PDF 16:9 em tela cheia):** `presentation/apresentacao_rascunho_s8.pdf`
* **Artigo Rascunho 1.0 (Formato SBC):** `article/artigo_rascunho_v1.0.pdf`
* **Duração alvo:** **~5 minutos** (ritmo natural, ~25 s por slide; se o professor liberou mais tempo, basta detalhar os números dos Slides 6–10 para fechar em ~7 minutos).

---

## Dicas rápidas antes de apertar "Gravar"
1. **Abra o PDF em tela cheia:** abra `apresentacao_rascunho_s8.pdf` no **Edge/Chrome** (`F11` + modo apresentação) ou **Adobe Reader (`Ctrl + L`)** — use as setas `→` / `←` para trocar de slide sem aparecer barra de tarefas.
2. **Gravador gratuito no Windows:** **OBS Studio** (melhor qualidade, permite webcam no cantinho), **Clipchamp** (já vem no Windows 11) ou **Loom** (gera link direto).
3. **Aba extra opcional (Slide 11):** deixe o repositório `https://github.com/iMathyz/projeto-seguranca` aberto numa segunda aba caso queira dar um *Alt+Tab* rápido de 5 segundos mostrando a PR `#23`, as 22 Issues fechadas e o PDF na `main`.

---

## Fala Sugerida — Slide por Slide

### Slide 1 — Capa *(0:00 – 0:20)*
> "Olá, professor Sérgio e colegas. Eu sou **Matheus Windson**, do Bacharelado em Ciência da Computação da UFAPE, e vou apresentar o progresso consolidado do nosso projeto de Segurança de Informação até a **Sprint 8**, desenvolvido junto com **Vinicius Freire** (nosso Product Owner) e **Fernando Almeida** (Scrum Master). O título do trabalho é **'Detecção Explicável de Botnets IoT com Aprendizado de Máquina: Desempenho, Generalização e Viabilidade em Borda no Dataset CICIoT2023'**."

### Slide 2 — Contexto, Lacunas e Pergunta de Pesquisa *(0:20 – 0:50)*
> "A motivação do tema vem do parque crescente de câmeras IP, roteadores e sensores comercializados com senhas padrão e firmware sem manutenção — cenário que permitiu à botnet **Mirai** sequestrar cerca de 600 mil dispositivos. Para detectar esses ataques, muitos trabalhos usam o dataset **CICIoT2023**, coletado em 105 dispositivos IoT físicos.
> Porém, a literatura aponta **três lacunas graves**: vazamento de dados e milhões de fluxos duplicados que inflacionam acurácias próximas de 100%; modelos caixa-preta difíceis de auditar num SOC; e pouca avaliação sobre ataques inéditos e custo real em borda.
> Assim, nossa pergunta de pesquisa é: **qual é o desempenho e a explicabilidade de modelos de aprendizado de máquina na detecção de botnets IoT com o CICIoT2023?**"

### Slide 3 — Organização Ágil e Status (Sprints 1 a 8) *(0:50 – 1:15)*
> "Seguindo o roteiro Scrum da disciplina, todas as **8 Sprints previstas até aqui foram concluídas**, com **22 de 22 Issues fechadas** no repositório público do GitHub.
> Na S2 fechamos os 5 fichamentos dos artigos-base e 24 referências verificadas com DOI; na S4 estruturamos o código e validamos a reprodutibilidade em **duas máquinas** — local no WSL2 e em nuvem no Google Colab; das Sprints 5 a 7 executamos todo o pipeline real sobre o CICIoT2023; e na S8 consolidamos o **Artigo Rascunho 1.0 completo em formato oficial SBC**, com 15 páginas, revisado e mergeado via **Pull Request #23**."

### Slide 4 — Dataset CICIoT2023 e Barreira Anti-Vazamento *(1:15 – 1:45)*
> "Passando para os dados reais: utilizamos um bloco contíguo de **10 partições oficiais `MERGED_CSV`** (`Merged01` a `Merged10`), totalizando **7,31 milhões de fluxos brutos**, com 39 atributos de rede e **todas as 34 classes originais preservadas**.
> Um achado importante da limpeza foi a presença de **2,77 milhões de linhas duplicadas exatas — cerca de 38% do volume bruto**. Removemos essas duplicatas e os 156 registros com `NaN`/infinito, restando **4,53 milhões de fluxos únicos**.
> Seguindo Arp et al. e Flood et al., impusemos uma **barreira estrita anti-vazamento**: a divisão por partição contígua (7 arquivos para treino, 2 para validação e `Merged10` inteiro para teste, com **667.743 fluxos inéditos**) ocorre **antes** de ajustar o `RobustScaler` e os pesos de classe, evitando *data snooping*."

### Slide 5 — Desenho Experimental *(1:45 – 2:10)*
> "Avaliamos dois classificadores de comitê de árvores — **Random Forest** e **XGBoost** — em quatro frentes integradas:
> 1. **Protocolo A**, em ataques conhecidos, tanto na tarefa binária quanto em 8 categorias, olhando Macro-F1, PR-AUC e Taxa de Falsos Positivos;
> 2. **Protocolo B (LOCO — Leave-One-Category-Out)**, onde removemos uma categoria inteira do treino — Mirai, Recon, Spoofing ou Web-based — para medir a queda real de detecção frente a ataques *zero-day*;
> 3. **Explicabilidade com SHAP (`TreeExplainer`)**, global e local; e
> 4. **Poda guiada por SHAP** para os 20 atributos mais importantes, medindo disco, pico de RAM e latência para gateways de borda."

### Slide 6 — Resultados do Protocolo A (Binária) *(2:10 – 2:40)*
> "Na classificação binária sobre os 667.743 fluxos de teste, ambos os modelos atingiram altíssimo poder discriminativo, com **PR-AUC de 0,9999** e ROC-AUC acima de 0,997.
> O destaque operacional está no compromisso entre os dois modelos: enquanto o Random Forest alcança acurácia e Macro-F1 ligeiramente maiores (98,77% e 0,9109), o **XGBoost reduz a Taxa de Falsos Positivos em quatro vezes** — caindo de **6,80%** (1.441 falsos alarmes) para apenas **1,70%** (361 falsos alarmes). Em operação de SOC, cortar 75% dos falsos positivos é decisivo.
> Também vale notar que nossos números são ligeiramente mais rigorosos que a literatura (acima de 99,6%) justamente porque removemos os 38% de duplicatas e separamos por partição contígua."

### Slide 7 — Resultados do Protocolo A (8 Classes) *(2:40 – 3:05)*
> "Na classificação em 8 categorias, a matriz de confusão traz três conclusões claras:
> Primeiro, a botnet **Mirai** foi detectada de forma quase perfeita, com **F1 de 0,9976** nos dois modelos, além de ótimos índices em Spoofing e tráfego Benigno.
> Segundo, a maior perda de acurácia global (76,1% no RF e 75,3% no XGBoost) concentra-se na confusão entre **DDoS e DoS**, que compartilham assinaturas volumétricas — o ataque continua sendo detectado, mas com troca de família.
> Terceiro, classes ultraminoritárias como **Web-based** (0,08% do teste) e **Brute Force** (0,04%) derrubam o Macro-F1, comprovando que acurácia isolada mascara o desbalanceamento."

### Slide 8 — Generalização para Ataques Não Vistos (Protocolo B – LOCO) *(3:05 – 3:35)*
> "O Protocolo B — LOCO — trouxe o resultado mais revelador sobre generalização *zero-day*.
> Quando removemos completamente **Mirai** do treino, ambos os modelos mantiveram **100% de Recall**, porque o padrão de rajada volumétrica transfere bem a partir de DDoS e DoS.
> Em contrapartida, nas ameaças não volumétricas houve degradação severa — chegando a uma queda de **60,51 pontos percentuais no XGBoost para Spoofing** (de 81,96% para 21,45%). Em todas as três categorias não volumétricas (Recon, Spoofing e Web-based), o **Random Forest generalizou melhor**, expondo o trade-off clássico entre baixo falso positivo em ataques conhecidos e cobertura fora da distribuição."

### Slide 9 — Explicabilidade com SHAP (Global e Local) *(3:35 – 4:05)*
> "Com o SHAP `TreeExplainer`, abrimos a caixa-preta do XGBoost em nível global e local.
> No gráfico *beeswarm* à esquerda, o principal sinal físico genuíno de botnet é **`Number`** (contagem de pacotes na janela), junto com `Tot sum`, `Max`, `IAT` e `Rate`.
> Já a auditoria local *waterfall* à direita, feita sobre um falso positivo real, expôs um achado crítico de segurança: a flag **`HTTPS`** apareceu como o **segundo atributo mais influente**, atuando como um atalho estatístico que empurra decisões para Benigno. Isso explica por que tráfego legítimo intenso fora de HTTPS gera falsos positivos e alerta para um vetor potencial de evasão."

### Slide 10 — Viabilidade em Borda IoT *(4:05 – 4:30)*
> "Aproveitando o ranking SHAP, podámos quase metade das variáveis — de 39 para os **top-20 atributos** — e retreinamos um **XGBoost Podado**.
> O ganho para borda IoT foi expressivo: o modelo caiu para apenas **364 KB em disco** (**54 vezes menor** que o Random Forest de 19,7 MB), manteve **0,130 MB de pico de RAM** (**23 vezes menor** que o RF) e reduziu a latência média em **67,5%**, atingindo **1,795 microssegundos por fluxo** em micro-lotes — mais de 550 mil fluxos por segundo — perdendo apenas **0,0082 de Macro-F1**.
> Também documentamos de forma honesta que chamadas unitárias em Python (`batch = 1`) sofrem overhead de interpretador (2,38 ms), indicando uso de micro-lotes ou exportação C/ONNX em gateways ARM."

### Slide 11 — Artigo Rascunho 1.0 (SBC) e Reprodutibilidade *(4:30 – 4:50)*
> "Todo esse trabalho já está consolidado no nosso **Artigo Rascunho 1.0 em formato oficial SBC** (LaTeX e PDF compilado de 15 páginas), contendo todas as 5 seções escritas, 5 tabelas, 6 figuras em 300 DPI, 24 referências verificadas com DOIs e a declaração explícita de uso auxiliar de IA generativa conforme o Código de Conduta da SBC.
> Além da máquina local em WSL2, validamos a reprodutibilidade na **nuvem via Google Colab** (`Issue #14`), onde inclusive detectamos e corrigimos um bug real de compatibilidade do `setup_env.sh` com Python 3.13 sem `ensurepip`, concluindo o *smoke test* ponta a ponta em 50 segundos."

### Slide 12 — Limitações, Próximos Passos e Encerramento *(4:50 – 5:10)*
> "Por fim, registramos com transparência quatro limitações — como os 38% de duplicatas inerentes à coleta do CICIoT2023, a falácia da taxa base em redes reais e a robustez adversarial — que orientam nossos próximos passos das **Semanas 9 a 12**: refinar as Conclusões para o Artigo 1.1, rodar a verificação oficial de plágio/similaridade na S10, ensaiar a defesa final na S11 e fechar a entrega pública com a tag **`v1.0-final`** na S12.
> Todo o código, o artigo SBC e o notebook Colab estão abertos no repositório do GitHub. Muito obrigado!"
