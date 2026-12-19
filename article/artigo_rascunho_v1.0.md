
# DETECÇÃO EXPLICÁVEL DE BOTNETS IOT COM APRENDIZADO DE MÁQUINA: DESEMPENHO, GENERALIZAÇÃO E VIABILIDADE EM BORDA NO DATASET CICIOT2023

**EXPLAINABLE IOT BOTNET DETECTION WITH MACHINE LEARNING: PERFORMANCE, GENERALIZATION, AND EDGE FEASIBILITY ON THE CICIOT2023 DATASET**

Matheus Windson Libório Araújo[^1]

Vinicius Freire Pereira[^2]

Fernando Vinicius dos Santos Almeida[^3]

**RESUMO**

A expansão de dispositivos de Internet das Coisas com credenciais padrão, firmware desatualizado e serviços expostos impulsionou a formação de botnets capazes de executar ataques distribuídos em larga escala. Embora sistemas de detecção de intrusão baseados em aprendizado de máquina alcancem elevada acurácia em laboratório, sua adoção operacional permanece limitada pela opacidade das predições, pelo risco de vazamento de dados e pela degradação diante de ameaças inéditas. Este artigo avalia o desempenho preditivo, a generalização e a explicabilidade de Random Forest e XGBoost na detecção de botnets IoT sobre 7,31 milhões de fluxos reais do CICIoT2023 (4,53 milhões após deduplicação), sob barreira estrita anti-vazamento. Na detecção binária sobre 667.743 fluxos de teste, Random Forest atingiu 98,77% de acurácia e Macro-F1 de 0,9109, enquanto XGBoost reduziu a taxa de falsos positivos em quatro vezes (1,70% contra 6,80%), ambos com PR-AUC de 0,9999. Na avaliação Leave-One-Category-Out, ataques Mirai não vistos mantiveram 100% de recall, mas Spoofing e Recon sofreram quedas de até 60,51 pontos percentuais no XGBoost. A análise SHAP evidenciou dominância de Number, HTTPS, Tot sum, Max e IAT, viabilizando um XGBoost podado (20 atributos) de apenas 364 KB e 1,795 µs/fluxo para implantação em borda.

**Palavras-chave:** botnets IoT; detecção de intrusão; aprendizado de máquina; CICIoT2023; explicabilidade.

**ABSTRACT**

The proliferation of Internet of Things devices shipped with default credentials, outdated firmware, and exposed services has accelerated the rise of botnets capable of launching large-scale distributed attacks. Although machine learning-based intrusion detection systems achieve high accuracy in controlled benchmarks, operational adoption remains hindered by black-box opacity, data leakage, and degradation against unseen threats. This paper evaluates the predictive performance, generalization, and explainability of Random Forest and XGBoost on 7.31 million real CICIoT2023 flows (4.53 million after deduplication) under a strict anti-leakage barrier. On 667,743 unseen test flows in binary detection, Random Forest reached 98.77% accuracy and 0.9109 Macro-F1, whereas XGBoost cut the false positive rate fourfold (1.70% vs. 6.80%), both attaining 0.9999 PR-AUC. Under Leave-One-Category-Out testing, unseen Mirai floods retained 100% recall, while Spoofing and Recon dropped by up to 60.51 percentage points in XGBoost. SHAP TreeExplainer analysis highlighted Number, HTTPS, Tot sum, Max, and IAT as primary drivers, enabling a 20-feature pruned XGBoost model occupying only 364 KB at 1.795 µs/flow for resource-constrained edge gateways.

**Keywords:** IoT botnets; intrusion detection; machine learning; CICIoT2023; explainable artificial intelligence.

Data de submissão: 18/12/2026. Data de aprovação: __/__/2026.

# **1 INTRODUÇÃO**

A rápida disseminação de dispositivos de Internet das Coisas (IoT) incorporou bilhões de câmeras IP, roteadores residenciais, gravadores digitais de vídeo e sensores industriais à infraestrutura global de redes. Por restrições severas de custo, energia e ciclo de lançamento, grande parte desses equipamentos é comercializada com senhas padrão de fábrica, ausência de mecanismos seguros de atualização de *firmware* e interfaces administrativas expostas. Essa fragilidade sistêmica favorece o sequestro automatizado de dispositivos para a formação de botnets — redes coordenadas de nós infectados controladas remotamente por um atacante. A gravidade desse vetor consolidou-se com a botnet Mirai, que recrutou cerca de 600 mil dispositivos vulneráveis por meio de varredura Telnet e desferiu ataques volumétricos de negação de serviço distribuído (DDoS) em escala de terabits por segundo contra provedores essenciais da Internet (Antonakakis *et al.*, 2017; Kolias *et al.*, 2017). Embora diretrizes recentes do *National Institute of Standards and Technology* (NIST), como o relatório NIST IR 8259r1, ampliem os requisitos de segurança para todo o ciclo de vida dos produtos IoT (Fagan *et al.*, 2026), o parque legado de dispositivos inseguros mantém as botnets como ameaça crítica.

Para conter tais ataques antes que saturem enlaces corporativos ou comprometam serviços essenciais, sistemas de detecção de intrusão (IDS) baseados em aprendizado de máquina têm substituído ou complementado regras estáticas baseadas em assinaturas. Nesse contexto, o conjunto de dados público CICIoT2023 representa um avanço expressivo ao capturar tráfego em uma topologia física composta por 105 dispositivos IoT reais, englobando 33 ataques distribuídos em sete categorias — DDoS, DoS, *Recon*, *Web-based*, *Brute Force*, *Spoofing* e Mirai — além de tráfego benigno (Neto *et al.*, 2023; University of New Brunswick, 2023). Estudos recentes reportam taxas de acerto superiores a 99% nessa base mediante modelos baseados em árvores e redes neurais profundas (Ullah *et al.*, 2025; Almahaqeri *et al.*, 2026).

Contudo, métricas agregadas próximas de 100% em avaliações fechadas raramente refletem a robustez operacional exigida em centros de operação de segurança e em *gateways* de borda. A literatura especializada aponta três desafios persistentes que comprometem a confiabilidade desses detectores. Em primeiro lugar, erros sutis no fluxo experimental — como o vazamento de estatísticas do conjunto de teste para o treino (*data snooping*), correlações espúrias e o desequilíbrio extremo entre classes — inflacionam artificialmente os resultados (Arp *et al.*, 2022; Flood *et al.*, 2024). Em segundo lugar, modelos complexos operam como caixas-pretas, impedindo que analistas compreendam quais atributos de fluxo motivaram um alerta e validem se o classificador aprendeu comportamento malicioso genuíno ou artefatos de coleta (Neupane *et al.*, 2022; Kalakoti; Bahşi; Nõmm, 2024). Em terceiro lugar, ainda é limitada a compreensão sobre o quanto detectores treinados em ataques conhecidos perdem desempenho frente a famílias não vistas e sobre o custo de memória e latência para execução próxima à borda IoT (Sarhan *et al.*, 2023; Al-Shurbaji *et al.*, 2025).

Diante dessas lacunas, este trabalho busca responder à seguinte pergunta de pesquisa: **qual é o desempenho e a explicabilidade de modelos de aprendizado de máquina na detecção de botnets IoT com o CICIoT2023?** O objetivo geral consiste em avaliar comparativamente classificadores baseados em comitês de árvores — Random Forest e XGBoost — quanto à eficácia em ataques conhecidos e inéditos, à interpretabilidade de suas decisões e à viabilidade computacional em cenários de borda. Como objetivos específicos, estabelecem-se: (i) estruturar um pipeline de pré-processamento e divisão livre de vazamento de dados sobre o CICIoT2023; (ii) mensurar o desempenho em classificação binária e multiclasse com métricas sensíveis ao desbalanceamento, incluindo área sob a curva *Precision-Recall* (PR-AUC); (iii) quantificar a queda de generalização em categorias de ataque retidas do treinamento via protocolo *Leave-One-Category-Out* (LOCO); e (iv) aplicar valores SHAP (*SHapley Additive exPlanations*) para auditar os atributos mais influentes e analisar o impacto de sua seleção no tamanho e na latência dos modelos.

O restante deste artigo organiza-se da seguinte maneira. A Seção 2 apresenta a fundamentação teórica sobre botnets IoT, conjuntos de dados, aprendizado de máquina explicável e trabalhos relacionados. A Seção 3 detalha a metodologia experimental, a barreira anti-vazamento e os critérios de avaliação. A Seção 4 estrutura a apresentação e a discussão dos resultados experimentais e das limitações observadas. Por fim, a Seção 5 sintetiza as considerações finais e aponta direções para pesquisas futuras.

## **2 FUNDAMENTAÇÃO TEÓRICA E TRABALHOS RELACIONADOS**

### 2.1 AMEAÇAS DE BOTNETS EM REDES IOT

Uma botnet IoT constitui uma rede sobreposta de dispositivos embarcados comprometidos — denominados *bots* — que executam comandos enviados por uma infraestrutura de comando e controle (C2). Diferentemente de botnets tradicionais baseadas em computadores pessoais, dispositivos IoT operam continuamente, possuem limitada capacidade de monitoramento local e raramente recebem intervenção administrativa após a instalação. A análise retrospectiva conduzida por Antonakakis *et al.* (2017) demonstrou que a botnet Mirai atingiu escala massiva sem depender de vulnerabilidades *zero-day* sofisticadas, explorando principalmente portas Telnet (TCP 23 e 2323) com um dicionário enxuto de cerca de 60 pares de usuário e senha padrão. Após o vazamento público de seu código-fonte, surgiram dezenas de variantes capazes de explorar falhas adicionais em roteadores e câmeras IP e de competir entre si pela exclusividade dos dispositivos infectados (Kolias *et al.*, 2017).

Sob o ponto de vista defensivo, a evolução regulatória e técnica evidencia que a proteção não pode depender apenas do fabricante. Embora a revisão recente das diretrizes do NIST (NIST IR 8259r1) amplie o escopo da segurança pré e pós-mercado de dispositivos isolados para produtos IoT completos — abrangendo aplicativos móveis e serviços em nuvem associados (Fagan *et al.*, 2026) —, a presença prolongada de equipamentos legados torna indispensável a inspeção contínua de tráfego na rede por meio de IDS adaptativos.

### 2.2 CONJUNTOS DE DADOS E O BENCHMARK CICIOT2023

A validação empírica de IDS para IoT depende criticamente da representatividade dos dados de tráfego. Na literatura, conjuntos precursores como o N-BaIoT (Meidan *et al.*, 2018) concentraram-se na detecção das famílias Mirai e BASHLITE em nove dispositivos reais por meio de *autoencoders* profundos, enquanto o Bot-IoT (Koroniotis *et al.*, 2019) estruturou cenários forenses com fluxos simulados. Posteriormente, o Edge-IIoTset (Ferrag *et al.*, 2022) introduziu protocolos voltados tanto a arquiteturas centralizadas quanto ao aprendizado federado em ambientes IoT e IoT Industrial (IIoT). Contudo, a diversidade limitada de dispositivos físicos ou o predomínio de nós simulados restringem a generalidade de parte desses repositórios.

O conjunto CICIoT2023, proposto por Neto *et al.* (2023) e mantido pelo *Canadian Institute for Cybersecurity* (University of New Brunswick, 2023), supera parte dessas restrições ao empregar uma bancada experimental com 105 dispositivos IoT físicos, na qual nós IoT maliciosos desferem ataques contra outros equipamentos IoT da mesma topologia. Os dados pré-processados compreendem 169 arquivos CSV que totalizam 46.686.579 registros de fluxo, descritos por 46 atributos estatísticos e comportamentais de rede (como duração, contagem e taxas de pacotes, flags TCP e estatísticas de tamanho) e uma coluna de rótulo, cobrindo 33 ataques em sete categorias e tráfego benigno. O Quadro 1 contrasta as características centrais dessas bases.

Quadro 1 – Comparação entre conjuntos de dados de referência para detecção de botnets IoT.


| **Dataset (Referência)** | **Ano** | **Dispositivos / Ambiente** | **Escopo de Ataques** | **Diferencial / Uso em IDS** |
| :---: | :---: | :---: | :---: | :---: |
| N-BaIoT (Meidan et al., 2018) | 2018 | 9 dispositivos IoT reais | 2 botnets (Mirai e BASHLITE; 10 vetores) | Pioneiro em detecção baseada em autoencoders profundos sobre dispositivos reais. |
| Bot-IoT (Koroniotis et al., 2019) | 2019 | Topologia simulada (testbed virtual) | DDoS, DoS, OS/Service Scan, Keylogging, Exfiltração | Forte foco em análise forense de rede e geração estatística de fluxos. |
| Edge-IIoTset (Ferrag et al., 2022) | 2022 | Camadas IoT e IIoT em testbed misto | 14 ataques em 5 categorias (DoS, MITM, Injeção etc.) | Projetado explicitamente para avaliar aprendizado centralizado e federado. |
| CICIoT2023 (Neto et al., 2023) | 2023 | 105 dispositivos IoT físicos | 33 ataques em 7 categorias (\~46,69M fluxos) | Maior diversidade física IoT-para-IoT; benchmark atual adotado neste estudo. |

Fonte: Elaborado pelos autores com base em Meidan et al. (2018), Koroniotis et al. (2019), Ferrag et al. (2022) e Neto et al. (2023).

### 2.3 APRENDIZADO DE MÁQUINA, DESBALANCEAMENTO E EXPLICABILIDADE

Modelos baseados em comitês de árvores destacam-se em dados tabulares de fluxo de rede pela capacidade de capturar interações não lineares, baixa sensibilidade à escala absoluta dos atributos e rapidez de inferência em comparação a arquiteturas profundas densas. O **Random Forest** (Breiman, 2001) combina múltiplas árvores de decisão independentes treinadas sobre amostras *bootstrap* com seleção aleatória de subconjuntos de atributos em cada divisão de nó, reduzindo a variância sem elevar o viés. Já o **XGBoost** (Chen; Guestrin, 2016) implementa *gradient boosting* regularizado de árvores aditivas, otimizando uma função objetivo penalizada com suporte a esparsidade e paralelismo, o que favorece alta precisão discriminativa em grandes volumes de tráfego.

Em conjuntos realistas de intrusão, todavia, ocorre forte assimetria entre classes majoritárias (como ataques volumétricos DDoS) e classes minoritárias (como força bruta ou ataques *web*). Técnicas como pesos inversos de classe, subamostragem estratificada ou sobreamostragem sintética como o SMOTE (Chawla *et al.*, 2002) mitigam o viés em direção à classe dominante, desde que aplicadas estritamente no conjunto de treino. Ademais, Saito e Rehmsmeier (2015) demonstram que curvas ROC podem mascarar elevadas taxas de falsos positivos quando há forte desbalanceamento, tornando indispensável a adoção conjunta de curvas *Precision-Recall* (PR-AUC) e Macro-F1.

Para superar a opacidade típica de modelos de comitê, o arcabouço SHAP (*SHapley Additive exPlanations*), formulado por Lundberg e Lee (2017) com base na teoria dos jogos cooperativos, atribui a cada atributo uma contribuição aditiva que satisfaz propriedades de acurácia local, ausência e consistência. Enquanto estimadores agnósticos demandam alto custo computacional, o algoritmo *TreeExplainer* (Lundberg *et al.*, 2020) calcula valores SHAP exatos em tempo polinomial para árvores de decisão, permitindo tanto a inspeção global dos atributos determinantes quanto a auditoria local de classificações individuais e interações entre variáveis.

### 2.4 TRABALHOS RELACIONADOS E LACUNA DE PESQUISA

Diversos estudos recentes investigaram a detecção de botnets IoT por aprendizado de máquina e profundo. No benchmark original do CICIoT2023, Neto *et al.* (2023) reportaram 99,68% de acurácia binária (F1 de 0,9653) com Random Forest, porém queda do F1 para 0,7193 na classificação em oito categorias apesar de 99,44% de acurácia global, ilustrando o peso do desbalanceamento. Al-Shurbaji *et al.* (2025) revisaram sistematicamente sistemas baseados em *deep learning*, ressaltando que o custo computacional, a evolução polimórfica das ameaças e a carência de interpretabilidade ainda dificultam a implantação em dispositivos restritos. Ullah *et al.* (2025) propuseram um arcabouço multimodelo integrando Random Forest, regressão logística, CNN e BiLSTM sobre Bot-IoT, IoT-23 e CICIoT2023, alcançando 99,20% de acurácia e 99,10% de F1 no CICIoT2023 e demonstrando competitividade dos métodos baseados em árvores frente a redes profundas. Em foco específico no CICIoT2023, Almahaqeri *et al.* (2026) combinaram subamostragem estratificada e seleção de atributos por ganho de informação (reduzindo de 46 para 23 variáveis) com XGBoost, alcançando 99,61% de acurácia binária, Macro-F1 de 0,995 e latência de inferência de 0,355 µs por amostra — com redução de 30% a 51% na latência e variação de acurácia dentro de ±0,014 p.p.

Na vertente de explicabilidade aplicada à segurança, Neupane *et al.* (2022) formalizaram requisitos arquiteturais para sistemas X-IDS centrados no analista humano. Kalakoti, Bahşi e Nõmm (2024) avaliaram quantitativamente métodos *post-hoc* (LIME e SHAP) na detecção de botnets IoT por meio de métricas de fidelidade, monotonicidade, complexidade e sensibilidade — evidenciando a superioridade do SHAP sobre o LIME quando acoplado ao XGBoost —, enquanto Ebrahimi *et al.* (2025) integraram explicabilidade a redes neurais convolucionais. Paralelamente, trabalhos críticos de metodologia em segurança (Arp *et al.*, 2022; Flood *et al.*, 2024) alertaram que muitos resultados otimistas da literatura decorrem de vazamento de dados, atalhos espúrios de identificadores de fluxo ou ausência de testes fora da distribuição conhecida. O Quadro 2 sintetiza os principais trabalhos correlatos e evidencia a lacuna endereçada por esta pesquisa.

Quadro 2 – Síntese comparativa de trabalhos relacionados sobre detecção de botnets IoT.


| **Estudo** | **Dataset(s)** | **Modelos** | **XAI** | **Não Vistos** | **Custo Borda** | **Foco / Lacuna Observada** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Neto et al. (2023) | CICIoT2023 | LR, RF, MLP, AdaBoost, DNN | Não | Não | Não | Propõe o dataset e baselines iniciais; não investiga XAI nem retenção de categorias. |
| Kalakoti; Bahşi; Nõmm (2024) | Bases IoT de botnets | ML + Seleção de Atributos | Sim (SHAP/LIME) | Parcial | Não | Foca métricas quantitativas de explicabilidade; não avalia latência em borda no CICIoT2023. |
| Al-Shurbaji et al. (2025) | Revisão (múltiplos) | Deep Learning (CNN, LSTM etc.) | Discutida | Discutida | Discutido | Survey abrangente; identifica lacuna de modelos leves, explicáveis e generalizáveis. |
| Ullah et al. (2025) | Bot-IoT, IoT-23, CICIoT2023 | Ensemble RF, LR, CNN, BiLSTM | Não | Não | Não | Alta acurácia via votação ponderada, sem auditoria SHAP nem teste zero-day por categoria. |
| Ebrahimi et al. (2025) | IoT IDS | CNN explicável | Sim | Não | Não | Combina CNN e XAI, porém sem comparação com árvores enxutas em fluxo tabular. |
| Almahaqeri et al. (2026) | CICIoT2023 | XGBoost / GB (23 atributos) | Parcial (ganho) | Não | Sim (0,355 µs) | Excelente referência de latência e acurácia; não usa SHAP local/global nem protocolo LOCO. |
| Este trabalho | CICIoT2023 | RF, XGBoost (+ MLP opc.) | Sim (TreeSHAP) | Sim (LOCO) | Sim (MB/RAM/µs) | Integra barreira anti-vazamento, LOCO, TreeExplainer e perfil computacional de borda. |

Fonte: Elaborado pelos autores (2026).

## **3 METODOLOGIA**

### 3.1 CARACTERIZAÇÃO E PRÉ-PROCESSAMENTO DO CICIOT2023

A base experimental adotada é o CICIoT2023 (Neto *et al.*, 2023), composto por 169 arquivos CSV contendo 46.686.579 instâncias de fluxo e 46 atributos numéricos extraídos de capturas de pacotes, além do rótulo de classe. As amostras abrangem o tráfego benigno e 33 ataques reais agrupados em sete macrocategorias: DDoS (12 variantes), DoS (4 variantes), *Recon* (5 variantes de reconhecimento), *Web-based* (6 variantes), *Brute Force* (ataque de dicionário), *Spoofing* (2 variantes) e Mirai (3 variantes específicas de botnet). A fim de avaliar a sensibilidade dos classificadores a diferentes granularidades de decisão, o pipeline prevê a modelagem nas tarefas **binária** (Benigno *vs.* Ataque) e **multiclasse** em 8 categorias (Benigno + 7 famílias), admitindo extensão para as 34 classes individuais quando computacionalmente viável.

Na etapa de limpeza estrutural, utiliza-se um bloco contíguo de dez partições oficiais da distribuição consolidada MERGED_CSV do CICIoT2023 (Merged01.csv a Merged10.csv, contendo 39 atributos numéricos de fluxo mais o rótulo Label, totalizando 7.307.342 registros brutos), convertidas para o formato colunar Parquet em float32. As partições são separadas antes de qualquer estatística em sete arquivos para treino (5.000.050 linhas brutas), dois para validação (1.391.102) e um para teste (Merged10.csv, 916.190). O descarte de 156 registros com NaN/±Inf e a remoção auditada de 2.773.822 linhas duplicadas exatas (~38,0% do volume bruto) resultam em 4.533.364 fluxos únicos (2.909.167 no treino, 956.454 na validação e 667.743 no teste), mitigando o viés de repetição apontado por Flood *et al.* (2024). Para eficiência computacional preservando integralmente as categorias raras (Web-based e Brute Force), o treinamento supervisionado utiliza subamostragem estratificada de 442.412 fluxos do conjunto de treino, mantendo intactos os 667.743 fluxos reais do conjunto de teste. Conforme o princípio de isolamento contra vazamento de dados, nenhuma transformação estatística — como cálculo de mediana, desvio-padrão ou reamostragem — é executada antes da separação dos conjuntos de treino e teste.

### 3.2 PROTOCOLO DE DIVISÃO E BARREIRA ANTI-VAZAMENTO

Em conformidade com as recomendações metodológicas de Arp *et al.* (2022) e Flood *et al.* (2024), o desenho experimental impõe uma barreira estrita contra *data snooping*, ilustrada na Figura 1. Toda operação dependente da distribuição dos dados — especificamente o ajuste (`fit`) do escalonador robusto (`RobustScaler`, resistente a *outliers* de tráfego volumétrico) e o tratamento de desbalanceamento por subamostragem estratificada, ponderação de classes (`class_weight` e `scale_pos_weight`) ou SMOTE restrito — ocorre exclusivamente sobre o subconjunto de treino, aplicando-se apenas a transformação parametrizada (`transform`) ao conjunto de teste, o qual preserva a proporção realista de ocorrência das classes.

Figura 1 – Arquitetura do pipeline experimental anti-vazamento para detecção de botnets IoT.


Fonte: Elaborado pelos autores (2026).

Para avaliar separadamente a eficácia em ameaças conhecidas e a capacidade de generalização para ataques inéditos (Sarhan *et al.*, 2023), definem-se dois protocolos de divisão com semente pseudoaleatória fixa (`seed = 42`):

- **Protocolo A (Ataques Conhecidos – Divisão por Partição/Tempo):** separa os arquivos particionados do CICIoT2023 de forma estratificada por bloco de captura entre treino, validação e teste, evitando que fluxos temporalmente contíguos de um mesmo surto de ataque vazem entre os conjuntos de treinamento e avaliação.
- **Protocolo B (Ataques Não Vistos – Leave-One-Category-Out, LOCO):** na tarefa binária (Benigno *vs.* Ataque), uma categoria inteira de ataque (por exemplo, Mirai, *Recon*, *Spoofing* ou *Web-based*) é integralmente removida do conjunto de treinamento e mantida apenas no conjunto de teste junto a instâncias benignas inéditas, permitindo quantificar a degradação de cobertura (*recall*) frente a vetores *zero-day*.

### 3.3 MODELOS, EXPLICABILIDADE E MÉTRICAS DE AVALIAÇÃO

Selecionam-se dois classificadores principais de comitê de árvores como linha de base e comparação central: **Random Forest** (Breiman, 2001), configurado com profundidade e número de estimadores balanceados para controle de memória, e **XGBoost** (Chen; Guestrin, 2016), treinado com *histogram tree method* (`hist`) e regularização L1/L2 para escalabilidade sobre o CICIoT2023. Como extensão comparativa opcional entre famílias algorítmicas, prevê-se uma rede neural *Multilayer Perceptron* (MLP) compacta implementada em PyTorch, bem como uma variante podada de árvore utilizando apenas o subconjunto dos *k* atributos mais relevantes ranqueados pelo método explicativo.

A explicabilidade é conduzida por meio da biblioteca `shap` utilizando `TreeExplainer` (Lundberg *et al.*, 2020) sobre amostras estratificadas do conjunto de teste para ambos os modelos de árvore. Extraem-se gráficos globais (*beeswarm* e barras de importância média absoluta `|SHAP|`) para identificar quais características de fluxo — como taxas de pacotes, comprimento médio de quadro ou sinalizadores TCP — governam a distinção entre tráfego benigno e botnet, bem como explicações locais (*waterfall*) em acertos, falsos positivos e falsos negativos, permitindo auditar eventuais correlações espúrias.

O desempenho preditivo é avaliado mediante Acurácia, Precisão, *Recall* (Sensibilidade), F1-Score por classe, Macro-F1, Taxa de Falsos Positivos (FPR), matriz de confusão normalizada, ROC-AUC e área sob a curva *Precision-Recall* (PR-AUC), esta última essencial em classes minoritárias (Saito; Rehmsmeier, 2015). No Protocolo B (LOCO), registra-se a variação absoluta e percentual de desempenho (`ΔRecall`, `ΔF1` e `ΔPR-AUC`) em relação ao cenário conhecido. Por fim, a viabilidade em dispositivos de borda IoT é mensurada pelo tamanho serializado do modelo em disco (MB), consumo aproximado de memória RAM em inferência e latência média e no percentil 95 (µs por fluxo).

### 3.4 CONSIDERAÇÕES ÉTICAS E REPRODUTIBILIDADE

Todos os experimentos são executados exclusivamente em ambiente computacional isolado sobre dados públicos anonimizados do CICIoT2023, respeitando integralmente os termos de atribuição da *University of New Brunswick* (2023). Nenhuma varredura ativa ou execução de *malware* real é realizada em redes externas. Visando auditabilidade e reprodutibilidade científica, todos os scripts de preparação, treinamento, avaliação e explicabilidade, os fichamentos bibliográficos, as versões de bibliotecas e os manifestos de partição são mantidos em repositório aberto sob semente fixa, disponível em <https://github.com/iMathyz/projeto-seguranca>. Em conformidade com o Código de Conduta para Autores em Publicações da Sociedade Brasileira de Computação (SBC), declara-se explicitamente o emprego de ferramentas de inteligência artificial generativa (Google Antigravity) como apoio à organização do plano de trabalho, revisão linguística, formatação ABNT e estruturação auxiliar de scripts; a curadoria bibliográfica, a condução dos experimentos empíricos e a responsabilidade científica integral pelo conteúdo recaem exclusivamente sobre os autores.

## **4 RESULTADOS E DISCUSSÃO**

Esta seção apresenta e discute os resultados empíricos produzidos pelo pipeline experimental da Seção 3 sobre as dez partições contíguas do CICIoT2023 (`Merged01.csv` a `Merged10.csv`), executados em ambiente isolado Linux/WSL2 (CPU x86_64 de 16 núcleos lógicos, 15,48 GB de RAM, Python 3.12.3, `seed = 42`). Todos os arquivos de métricas (`.json`, `.csv`) e gráficos em 300 DPI estão versionados na pasta `results/` do repositório público.

### 4.1 DESEMPENHO EM ATAQUES CONHECIDOS (PROTOCOLO A)

A Tabela 1 consolida o desempenho de **Random Forest** e **XGBoost** sobre os **667.743 fluxos únicos do conjunto de teste** (`Merged10.csv`) nas tarefas binária e multiclasse (8 categorias), acompanhados dos valores de referência da literatura (Neto *et al.*, 2023; Almahaqeri *et al.*, 2026).

Tabela 1 – Desempenho comparativo dos modelos em ataques conhecidos no CICIoT2023 (Protocolo A, n = 667.743 fluxos no teste).

| Tarefa / Modelo | Acurácia (%) | Precisão (%) | Recall (%) | Macro-F1 | ROC-AUC | PR-AUC | FPR (%) |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Binária – Random Forest | 98,77 | 99,78 | 98,96 | 0,9109 | 0,9970 | 0,9999 | 6,80 |
| Binária – XGBoost | 98,50 | 99,94 | 98,51 | 0,8992 | 0,9974 | 0,9999 | 1,70 |
| 8 Classes – Random Forest | 76,12 | 67,39 | 71,05 | 0,6789 | 0,9755 | 0,7347 | 18,92 |
| 8 Classes – XGBoost | 75,32 | 64,52 | 74,67 | 0,6498 | 0,9766 | 0,7473 | 19,47 |
| Referência – RF (Neto *et al.*, 2023)* | 99,68 (bin.) / 99,44 (8 cl.) | — | — | 0,9653 (bin.) / 0,7193 (8 cl.) | — | — | — |
| Referência – XGBoost (Almahaqeri *et al.*, 2026)* | 99,61 (bin.) | — | — | 0,995 (bin.) | — | — | — |

Fonte: Elaborado pelos autores com base nos experimentos executados em `results/tabela1_protocolo_a.csv` (2026). *Nota: valores da literatura obtidos sem remoção de ~38% de linhas duplicadas exatas nem separação estrita por bloco contíguo de partição.

Na **classificação binária**, ambos os classificadores atingiram elevada capacidade discriminativa (`ROC-AUC ≥ 0,9970` e `PR-AUC = 0,9999`, conforme `results/curves_binary.png`). Contudo, emerge um compromisso operacional decisivo: embora o Random Forest obtenha acurácia global (+0,27 p.p.) e Macro-F1 (`0,9109` vs. `0,8992`) ligeiramente superiores, o **XGBoost reduz a Taxa de Falsos Positivos (FPR) em quatro vezes** (`1,70%` — 361 falsos positivos em 21.180 fluxos benignos — contra `6,80%` ou 1.441 falsos positivos no Random Forest). Em redes reais sob forte predominância de tráfego legítimo, essa redução de 75% nos falsos alarmes é determinante para evitar fadiga de alertas no SOC (Arp *et al.*, 2022).

Na **classificação em 8 classes**, a remoção rigorosa de 2,77 milhões de duplicatas volumétricas aliada à ponderação balanceada de classes expôs de forma transparente a dificuldade real da tarefa (acurácia de `76,12%` no RF e `75,32%` no XGBoost; Macro-F1 de `0,6789` e `0,6498`). O diagnóstico por classe nas matrizes de confusão (`results/cm_multiclass_rf.png` e `results/cm_multiclass_xgb.png`) revela três padrões claros: (i) detecção quase perfeita da botnet **Mirai** (`F1 = 0,9976` em ambos os modelos), além de alto desempenho em **Spoofing** (`0,8825` RF; `0,8859` XGB), **Benign** (`0,8284` RF; `0,8325` XGB) e **Recon** (`0,7497` RF; `0,7349` XGB); (ii) concentração da queda de acurácia na sobreposição entre **DDoS** e **DoS** (ambos ataques de inundação volumétrica TCP/UDP/SYN, nos quais fluxos DDoS são classificados como DoS — mantendo o alerta malicioso ativo, mas trocando a família); e (iii) baixa precisão nas categorias ultraminoritárias **Web-based** (531 fluxos; `0,08%` do teste; `F1 = 0,2554` RF / `0,1846` XGB) e **Brute Force** (256 fluxos; `0,04%` do teste; `F1 = 0,3126` RF / `0,1683` XGB), confirmando que o Macro-F1 e o PR-AUC são indispensáveis frente à acurácia global (Saito; Rehmsmeier, 2015).

### 4.2 GENERALIZAÇÃO PARA ATAQUES NÃO VISTOS (PROTOCOLO B – LOCO)

A Tabela 2 apresenta os resultados do protocolo *Leave-One-Category-Out* (LOCO), no qual cada categoria listada foi integralmente removida do treinamento binário e avaliada apenas no conjunto de teste contra fluxos benignos inéditos (ilustrado em `results/loco_degradation.png`).

Tabela 2 – Avaliação de generalização para categorias de ataque não vistas no treinamento (Protocolo B – LOCO).

| Categoria Retida no Treino | Modelo | Recall Conhecido (%) | Recall Não Visto (%) | ΔRecall (p.p.) | F1 Não Visto | PR-AUC Não Visto |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| Mirai | Random Forest | 100,00 | 100,00 | 0,00 | 0,9833 | 1,0000 |
| Mirai | XGBoost | 100,00 | 100,00 | 0,00 | 0,9957 | 1,0000 |
| Recon (Reconhecimento) | Random Forest | 61,36 | 35,50 | −25,86 | 0,5069 | 0,7760 |
| Recon (Reconhecimento) | XGBoost | 44,84 | 19,55 | −25,28 | 0,3241 | 0,7901 |
| Spoofing | Random Forest | 87,22 | 52,24 | −34,98 | 0,6102 | 0,7060 |
| Spoofing | XGBoost | 81,96 | 21,45 | −60,51 | 0,3406 | 0,7186 |
| Web-based | Random Forest | 60,83 | 60,83 | 0,00 | 0,2636 | 0,2061 |
| Web-based | XGBoost | 34,27 | 25,42 | −8,85 | 0,2586 | 0,2004 |

Fonte: Elaborado pelos autores com base nos experimentos executados em `results/tabela2_loco.csv` (2026). p.p.: pontos percentuais de variação em relação ao cenário conhecido.

Os achados do Protocolo B confirmam de maneira contundente os limites da detecção puramente supervisionada diante de ameaças *zero-day* (Sarhan *et al.*, 2023):

* **Transferência em ataques volumétricos (Mirai):** ambos os modelos mantiveram **100,00% de Recall** (`ΔRecall = 0,00 p.p.`) e `PR-AUC = 1,0000` mesmo sem ver um único fluxo Mirai no treinamento, pois as variantes Mirai do CICIoT2023 compartilham padrão de rajada volumétrica semelhante ao de DDoS e DoS presentes no treino.
* **Degradação severa em vetores não volumétricos (Recon, Spoofing e Web-based):** ao reter categorias de assinatura comportamental distinta, a cobertura caiu drasticamente — destacando-se quedas de **−25,86 p.p.** (RF) e **−25,28 p.p.** (XGB) em *Recon*, e de **−34,98 p.p.** (RF) e **−60,51 p.p.** (XGB) em *Spoofing*. Em *Web-based*, o `PR-AUC` permaneceu próximo de `0,20` em ambos os modelos.
* **Compromisso entre especialização e generalização:** enquanto o XGBoost minimizou falsos positivos em ataques conhecidos (`FPR = 1,70%`), sua otimização aditiva especializada resultou em fronteiras de decisão mais rígidas e maior perda fora da distribuição do que o Random Forest em todas as três categorias não volumétricas (*Recon*: `35,50%` vs. `19,55%`; *Spoofing*: `52,24%` vs. `21,45%`; *Web-based*: `60,83%` vs. `25,42%`).

### 4.3 EXPLICABILIDADE COM SHAP E AUDITORIA DE ATRIBUTOS

A aplicação do `TreeExplainer` (Lundberg *et al.*, 2020) sobre amostra estratificada de 2.000 fluxos do conjunto de teste (XGBoost exato, `results/shap_beeswarm_xgb.png` e `results/shap_bar_xgb.png`; e Random Forest aproximado em 500 fluxos, `results/shap_bar_rf.png`) revelou a hierarquia real de atributos que governam as predições. Os dez atributos de maior impacto médio absoluto `|SHAP|` no XGBoost foram: **`Number`** (`5,457`), **`HTTPS`** (`0,782`), **`Tot sum`** (`0,450`), **`Max`** (`0,440`), **`IAT`** (`0,435`), **`AVG`** (`0,335`), **`Rate`** (`0,322`), **`Std`** (`0,277`), **`Header_Length`** (`0,245`) e **`ack_flag_number`** (`0,217`), seguidos por `syn_flag_number`, `Min`, `Time_To_Live`, `syn_count`, `psh_flag_number`, `DNS`, `HTTP`, `rst_flag_number`, `fin_flag_number` e `UDP` (ranking completo em `results/shap_feature_ranking.csv`).

Sob a ótica de auditoria de segurança recomendada por Arp *et al.* (2022) e Kalakoti, Bahşi e Nõmm (2024), a explicabilidade expõe dois fenômenos essenciais:

1. **Coerência física com comportamento de botnets:** variáveis como `Number` (contagem agregada de pacotes na janela), `IAT` (intervalo entre chegadas), `Rate` (taxa de pacotes), estatísticas de tamanho (`Tot sum`, `Max`, `AVG`, `Std`) e sinalizadores TCP (`ack_flag_number`, `syn_flag_number`, `rst_flag_number`) refletem diretamente rajadas automatizadas de inundação e varredura.
2. **Risco de atalho estatístico via protocolo (`HTTPS`):** o segundo maior peso global pertence ao indicador `HTTPS`, usado pelo classificador como forte sinal de tráfego benigno criptografado frente a inundações volumétricas em texto plano. As explicações locais (*waterfall*) de falsos positivos (`results/shap_waterfall_fp.png`) e falsos negativos (`results/shap_waterfall_fn.png`) confirmam que fluxos legítimos de alta cadência sem assinatura típica de HTTPS tendem a gerar falsos alarmes, ao passo que ataques de aplicação (*Web-based*) e *Spoofing* que imitam taxas moderadas escapam da detecção.

### 4.4 VIABILIDADE EM DISPOSITIVOS DE BORDA E LIMITAÇÕES

Com base no ranking SHAP, selecionaram-se os **20 atributos mais influentes** (`k = 20`, redução de 48,7% sobre os 39 atributos originais) para treinar uma versão podada do XGBoost (`150` árvores, profundidade máxima `6`). A Tabela 3 compara o perfil computacional e a eficácia dos modelos em inferência por micro-lotes (`batch_size = 1.024` sobre o teste real, comparável ao protocolo de vazão em *gateways* da literatura).

Tabela 3 – Custo computacional e viabilidade dos modelos para implantação em dispositivos de borda (CPU x86_64, micro-lotes de 1.024 fluxos).

| Modelo / Configuração | Nº Atributos | Tamanho Disco (MB) | RAM Pico (MB) | Latência Média (µs/fluxo) | Latência P95 (µs/fluxo) | Macro-F1 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| Random Forest (39 atributos) | 39 | 19,673 | 3,047 | 93,521 | 95,761 | 0,9109 |
| XGBoost (39 atributos) | 39 | 0,936 | 0,130 | 5,528 | 15,539 | 0,8992 |
| XGBoost Podado (Top-20 SHAP) | 20 | 0,364 | 0,130 | 1,795 | 4,539 | 0,8910 |
| Referência – Almahaqeri *et al.* (2026)* | 23 | — | — | 0,355 | — | 0,995 (bin.) |

Fonte: Elaborado pelos autores com base em `results/tabela3_edge.csv` e `results/metrics_edge.json` (2026). *Nota: valor de referência de Almahaqeri *et al.* (2026) medido em hardware/pipeline distinto.

Os números evidenciam uma vantagem expressiva do *gradient boosting* para cenários de borda IoT:

* **Comparação RF vs. XGBoost completo:** o XGBoost ocupa **21 vezes menos espaço em disco** (`0,936 MB` contra `19,673 MB`), consome **23 vezes menos pico de RAM** (`0,130 MB` contra `3,047 MB`) e é **17 vezes mais rápido** (`5,528 µs/fluxo` contra `93,521 µs/fluxo`).
* **Impacto da poda guiada por SHAP (39 → 20 atributos):** o **XGBoost Podado** reduz o arquivo serializado para apenas **364 KB** (`0,364 MB`, **54× menor** que o RF e **61% menor** que o XGBoost completo) e derruba a latência média em **67,5%** (de `5,528` para **`1,795 µs/fluxo`**, equivalente a mais de 550 mil fluxos/segundo em CPU convencional, com P95 de `4,539 µs`), sofrendo perda marginal de apenas **`0,0082`** no Macro-F1 (`0,8992` → `0,8910`). Ressalta-se que, em chamadas unitárias em Python puro (`batch = 1`), o *overhead* de interface eleva o tempo para `~2,38 ms/fluxo` no XGBoost podado (`65,71 ms` no RF), reforçando a necessidade de inferência em micro-lotes ou compilação nativa (C/ONNX) em roteadores embarcados.

Por fim, explicitam-se quatro limitações metodológicas relevantes à interpretação dos achados: (i) embora o CICIoT2023 utilize 105 dispositivos físicos, trata-se de ambiente controlado de laboratório — e o próprio volume de 38% de linhas duplicadas exatas confirma a presença de *design smells* de coleta (Flood *et al.*, 2024); (ii) o recorte experimental empregou 10 das 63 partições da distribuição `MERGED_CSV` (`7,31` milhões de fluxos brutos) devido a restrições de tempo/memória, embora preservando todas as 34 classes e 8 categorias; (iii) em redes operacionais onde o tráfego benigno supera 99%, mesmo a FPR de `1,70%` do XGBoost exigirá calibração de limiar ou correlação temporal para mitigar a falácia da taxa base (Arp *et al.*, 2022); e (iv) modelos baseados em árvores sem treinamento adversarial permanecem suscetíveis a ataques de evasão sobre atributos de topo como `Number`, `IAT` e `HTTPS` (Espindola *et al.*, 2026).

## **5 CONSIDERAÇÕES FINAIS**

Este trabalho avaliou experimentalmente o desempenho preditivo, a capacidade de generalização, a explicabilidade e a viabilidade em borda de modelos baseados em árvores de decisão (Random Forest e XGBoost) na detecção de botnets IoT utilizando 7,31 milhões de fluxos reais do conjunto público CICIoT2023 sob barreira estrita anti-vazamento.

Respondendo diretamente à pergunta de pesquisa, os resultados demonstram que: (i) em ataques conhecidos na tarefa binária, ambos os modelos atingem excelente poder discriminativo (`PR-AUC = 0,9999`), destacando-se o **XGBoost pela redução de 4× na taxa de falsos positivos** (`1,70%` contra `6,80%` do Random Forest), enquanto na tarefa multiclasse (8 categorias) o desbalanceamento extremo e a sobreposição DDoS/DoS reduzem o Macro-F1 para `0,6789` (RF) e `0,6498` (XGB), mantendo porém `F1 = 0,9976` na detecção da botnet Mirai; (ii) diante de ameaças não vistas no protocolo LOCO, ataques volumétricos como Mirai mantêm `100%` de cobertura, mas categorias não volumétricas (*Recon*, *Spoofing* e *Web-based*) sofrem quedas de até `60,51 p.p.` no XGBoost, revelando melhor generalização fora da distribuição pelo Random Forest; (iii) a explicabilidade via SHAP (`TreeExplainer`) conferiu transparência operacional ao revelar a dominância de `Number`, `HTTPS`, `Tot sum`, `Max` e `IAT`, permitindo auditar tanto sinais físicos de ataque quanto potenciais atalhos de protocolo; e (iv) a poda guiada por SHAP para 20 atributos produziu um detector XGBoost de **364 KB**, **0,130 MB** de RAM de pico e **1,795 µs/fluxo** com perda inferior a `0,01` no Macro-F1, confirmando sua viabilidade prática para *gateways* IoT de borda.

Como trabalhos futuros, destacam-se três frentes de continuidade: (i) estender o protocolo para **aprendizado federado** entre múltiplos *gateways* IoT heterogêneos, preservando a privacidade dos fluxos locais (Mothukuri *et al.*, 2022; Ferrag *et al.*, 2022); (ii) combinar detectores supervisionados com métodos não supervisionados de detecção de anomalias para elevar a cobertura em ataques não volumétricos não vistos (*Recon*, *Spoofing* e *Web-based*); e (iii) avaliar a robustez dos modelos e das explicações SHAP sob ataques adversariais no espaço de atributos de rede (Espindola *et al.*, 2026) bem como em *hardware* embarcado ARM real (como Raspberry Pi) via exportação em C/ONNX.

## **REFERÊNCIAS**

ALMAHAQERI, S. A. *et al.* An optimized gradient boosting framework for IoT intrusion detection: a comprehensive evaluation on the CICIoT2023 dataset. **Scientific Reports**, v. 16, 16909, 2026. DOI: [https://doi.org/10.1038/s41598-026-47399-5](https://doi.org/10.1038/s41598-026-47399-5).

AL-SHURBAJI, T. *et al.* Deep learning-based intrusion detection system for detecting IoT botnet attacks: a review. **IEEE Access**, v. 13, p. 11792-11822, 2025. DOI: [https://doi.org/10.1109/ACCESS.2025.3526711](https://doi.org/10.1109/ACCESS.2025.3526711).

ANTONAKAKIS, M. *et al.* Understanding the Mirai botnet. *In*: USENIX SECURITY SYMPOSIUM, 26., 2017, Vancouver. **Proceedings \[...\]**. Berkeley: USENIX Association, 2017. p. 1093-1110. Disponível em: [https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/antonakakis](https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/antonakakis). Acesso em: 17 dez. 2026.

ARP, D. *et al.* Dos and don'ts of machine learning in computer security. *In*: USENIX SECURITY SYMPOSIUM, 31., 2022, Boston. **Proceedings \[...\]**. Berkeley: USENIX Association, 2022. p. 3971-3988. Disponível em: [https://www.usenix.org/conference/usenixsecurity22/presentation/arp](https://www.usenix.org/conference/usenixsecurity22/presentation/arp). Acesso em: 17 dez. 2026.

BREIMAN, L. Random forests. **Machine Learning**, v. 45, n. 1, p. 5-32, 2001. DOI: [https://doi.org/10.1023/A:1010933404324](https://doi.org/10.1023/A:1010933404324).

CHAWLA, N. V. *et al.* SMOTE: synthetic minority over-sampling technique. **Journal of Artificial Intelligence Research**, v. 16, p. 321-357, 2002. DOI: [https://doi.org/10.1613/jair.953](https://doi.org/10.1613/jair.953).

CHEN, T.; GUESTRIN, C. XGBoost: a scalable tree boosting system. *In*: ACM SIGKDD INTERNATIONAL CONFERENCE ON KNOWLEDGE DISCOVERY AND DATA MINING, 22., 2016, San Francisco. **Proceedings \[...\]**. New York: ACM, 2016. p. 785-794. DOI: [https://doi.org/10.1145/2939672.2939785](https://doi.org/10.1145/2939672.2939785).

EBRAHIMI, F. *et al.* Intrusion detection in the internet of things using convolutional neural networks: an explainable AI approach. **Cybersecurity**, v. 8, 66, 2025. DOI: [https://doi.org/10.1186/s42400-025-00369-2](https://doi.org/10.1186/s42400-025-00369-2).

ESPINDOLA, A. da S. *et al.* Understanding the adversary: a survey of adversarial machine learning in network intrusion detection. **Computer Science Review**, v. 62, 100995, 2026. DOI: [https://doi.org/10.1016/j.cosrev.2026.100995](https://doi.org/10.1016/j.cosrev.2026.100995).

FAGAN, M. *et al.* **Foundational cybersecurity activities for IoT product manufacturers**: NIST IR 8259r1. Gaithersburg: National Institute of Standards and Technology, 2026. DOI: [https://doi.org/10.6028/NIST.IR.8259r1](https://doi.org/10.6028/NIST.IR.8259r1).

FERRAG, M. A. *et al.* Edge-IIoTset: a new comprehensive realistic cyber security dataset of IoT and IIoT applications for centralized and federated learning. **IEEE Access**, v. 10, p. 40281-40306, 2022. DOI: [https://doi.org/10.1109/ACCESS.2022.3165809](https://doi.org/10.1109/ACCESS.2022.3165809).

FLOOD, R. *et al.* Bad design smells in benchmark NIDS datasets. *In*: IEEE EUROPEAN SYMPOSIUM ON SECURITY AND PRIVACY (EuroS&P), 9., 2024, Vienna. **Proceedings \[...\]**. Piscataway: IEEE, 2024. p. 658-675. DOI: [https://doi.org/10.1109/EuroSP60621.2024.00042](https://doi.org/10.1109/EuroSP60621.2024.00042).

KALAKOTI, R.; BAHŞI, H.; NÕMM, S. Improving IoT security with explainable AI: quantitative evaluation of explainability for IoT botnet detection. **IEEE Internet of Things Journal**, v. 11, n. 10, p. 18237-18254, 2024. DOI: [https://doi.org/10.1109/JIOT.2024.3360626](https://doi.org/10.1109/JIOT.2024.3360626).

KOLIAS, C. *et al.* DDoS in the IoT: Mirai and other botnets. **Computer**, v. 50, n. 7, p. 80-84, 2017. DOI: [https://doi.org/10.1109/MC.2017.201](https://doi.org/10.1109/MC.2017.201).

KORONIOTIS, N. *et al.* Towards the development of realistic botnet dataset in the Internet of Things for network forensic analytics: Bot-IoT dataset. **Future Generation Computer Systems**, v. 100, p. 779-796, 2019. DOI: [https://doi.org/10.1016/j.future.2019.05.041](https://doi.org/10.1016/j.future.2019.05.041).

LUNDBERG, S. M.; LEE, S.-I. A unified approach to interpreting model predictions. *In*: ADVANCES IN NEURAL INFORMATION PROCESSING SYSTEMS, 30., 2017, Long Beach. **Proceedings \[...\]**. Red Hook: Curran Associates, 2017. p. 4765-4774.

LUNDBERG, S. M. *et al.* From local explanations to global understanding with explainable AI for trees. **Nature Machine Intelligence**, v. 2, p. 56-67, 2020. DOI: [https://doi.org/10.1038/s42256-019-0138-9](https://doi.org/10.1038/s42256-019-0138-9).

MEIDAN, Y. *et al.* N-BaIoT—network-based detection of IoT botnet attacks using deep autoencoders. **IEEE Pervasive Computing**, v. 17, n. 3, p. 12-22, 2018. DOI: [https://doi.org/10.1109/MPRV.2018.03367731](https://doi.org/10.1109/MPRV.2018.03367731).

MOTHUKURI, V. *et al.* Federated-learning-based anomaly detection for IoT security attacks. **IEEE Internet of Things Journal**, v. 9, n. 4, p. 2545-2554, 2022. DOI: [https://doi.org/10.1109/JIOT.2021.3077803](https://doi.org/10.1109/JIOT.2021.3077803).

NETO, E. C. P. *et al.* CICIoT2023: a real-time dataset and benchmark for large-scale attacks in IoT environment. **Sensors**, v. 23, n. 13, 5941, 2023. DOI: [https://doi.org/10.3390/s23135941](https://doi.org/10.3390/s23135941).

NEUPANE, S. *et al.* Explainable intrusion detection systems (X-IDS): a survey of current methods, challenges, and opportunities. **IEEE Access**, v. 10, p. 112392-112415, 2022. DOI: [https://doi.org/10.1109/ACCESS.2022.3216617](https://doi.org/10.1109/ACCESS.2022.3216617).

SAITO, T.; REHMSMEIER, M. The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. **PLOS ONE**, v. 10, n. 3, e0118432, 2015. DOI: [https://doi.org/10.1371/journal.pone.0118432](https://doi.org/10.1371/journal.pone.0118432).

SARHAN, M. *et al.* From zero-shot machine learning to zero-day attack detection. **International Journal of Information Security**, v. 22, p. 947-959, 2023. DOI: [https://doi.org/10.1007/s10207-023-00676-0](https://doi.org/10.1007/s10207-023-00676-0).

ULLAH, S. *et al.* Comparative analysis of deep learning and traditional methods for IoT botnet detection using a multi-model framework across diverse datasets. **Scientific Reports**, v. 15, 31072, 2025. DOI: [https://doi.org/10.1038/s41598-025-16553-w](https://doi.org/10.1038/s41598-025-16553-w).

UNIVERSITY OF NEW BRUNSWICK. Canadian Institute for Cybersecurity. **CIC IoT Dataset 2023 (CICIoT2023)**. Fredericton: UNB, 2023. Disponível em: [https://www.unb.ca/cic/datasets/iotdataset-2023.html](https://www.unb.ca/cic/datasets/iotdataset-2023.html). Acesso em: 17 dez. 2026.


[^1]: Discente do curso de Bacharelado em Ciência da Computação na Universidade Federal do Agreste de Pernambuco (UFAPE), Garanhuns, PE, Brasil. E-mail: matheus.windson@ufape.edu.br.
[^2]: Discente do curso de Bacharelado em Ciência da Computação na Universidade Federal do Agreste de Pernambuco (UFAPE), Garanhuns, PE, Brasil. E-mail: vinicius.freire@ufape.edu.br.
[^3]: Discente do curso de Bacharelado em Ciência da Computação na Universidade Federal do Agreste de Pernambuco (UFAPE), Garanhuns, PE, Brasil. E-mail: fernando.almeida@ufape.edu.br.
