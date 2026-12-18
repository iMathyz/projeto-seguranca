
# DETECÇÃO EXPLICÁVEL DE BOTNETS IOT COM APRENDIZADO DE MÁQUINA: DESEMPENHO, GENERALIZAÇÃO E VIABILIDADE EM BORDA NO DATASET CICIOT2023

**EXPLAINABLE IOT BOTNET DETECTION WITH MACHINE LEARNING: PERFORMANCE, GENERALIZATION, AND EDGE FEASIBILITY ON THE CICIOT2023 DATASET**

Matheus Windson Libório Araújo[^1]

Vinicius Freire Pereira[^2]

Fernando Vinicius dos Santos Almeida[^3]

**RESUMO**

A expansão de dispositivos de Internet das Coisas com credenciais padrão, firmware desatualizado e serviços expostos impulsionou a formação de botnets capazes de executar ataques distribuídos em larga escala. Embora sistemas de detecção de intrusão baseados em aprendizado de máquina alcancem elevada acurácia em laboratório, sua adoção operacional permanece limitada pela opacidade das predições, pelo risco de vazamento de dados na avaliação e pela degradação diante de ameaças inéditas. Este artigo investiga o desempenho preditivo, a capacidade de generalização e a explicabilidade de modelos baseados em árvores de decisão — Random Forest e XGBoost — na detecção de botnets IoT utilizando o conjunto de dados público CICIoT2023. Adota-se um protocolo experimental com barreira anti-vazamento que separa as partições antes do escalonamento e do tratamento de desbalanceamento, combinando divisão temporal por partição para ataques conhecidos e avaliação Leave-One-Category-Out para ataques não vistos. A transparência decisória é analisada por meio de valores SHAP via TreeExplainer, acompanhada da mensuração de tamanho serializado, uso de memória e latência de inferência para aferir a viabilidade de implantação em dispositivos de borda com recursos restritos.

**Palavras-chave:** botnets IoT; detecção de intrusão; aprendizado de máquina; CICIoT2023; explicabilidade.

**ABSTRACT**

The proliferation of Internet of Things devices shipped with default credentials, outdated firmware, and exposed network services has accelerated the rise of botnets capable of launching large-scale distributed attacks. Although machine learning-based intrusion detection systems frequently achieve high accuracy in controlled benchmarks, their operational deployment remains hindered by black-box opacity, experimental data leakage risks, and performance degradation when facing previously unseen threats. This paper investigates the predictive performance, generalization capability, and explainability of tree-based models—Random Forest and XGBoost—for IoT botnet detection on the public CICIoT2023 dataset. An experimental pipeline enforcing a strict anti-leakage barrier is designed so that feature scaling and class-imbalance handling are fitted exclusively on training data, combining partition-based splits for known attacks with a Leave-One-Category-Out protocol for unseen attack categories. Decision transparency is examined through SHAP values via TreeExplainer, alongside measurements of serialized model footprint, memory usage, and inference latency to assess deployment feasibility on resource-constrained edge gateways.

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

Na etapa de limpeza estrutural, os arquivos CSV são convertidos para o formato colunar Parquet com precisão numérica `float32` visando eficiência de memória e reprodutibilidade. Registros contendo valores ausentes (`NaN`) ou infinitos (`±Inf`) são descartados, e realiza-se a auditoria de linhas duplicadas exatas para evitar viés de repetição entre partições. Conforme o princípio de isolamento contra vazamento de dados, nenhuma transformação estatística — como cálculo de mediana, desvio-padrão ou reamostragem — é executada antes da separação dos conjuntos de treino e teste.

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

Esta seção organiza a apresentação e a interpretação crítica dos resultados produzidos pelo pipeline experimental descrito na Seção 3. Os campos numéricos demarcados entre colchetes nas Tabelas 1 a 3 correspondem às métricas empíricas a serem consolidadas ao término da execução computacional sobre o conjunto CICIoT2023, garantindo transparência metodológica sem extrapolação prévia de valores.

### 4.1 DESEMPENHO EM ATAQUES CONHECIDOS (PROTOCOLO A)

A Tabela 1 consolida os indicadores de eficácia obtidos pelos modelos Random Forest, XGBoost (e, quando avaliada, MLP compacta) sob o Protocolo A nas tarefas binária e multiclasse (8 categorias). Além da acurácia global — frequentemente dominada por fluxos volumétricos DDoS —, a análise prioriza o Macro-F1 e o PR-AUC para evidenciar a capacidade real de detecção das categorias minoritárias, como ataques *Web-based* e *Brute Force*, confrontando as taxas de falsos positivos com os patamares reportados por Ullah *et al.* (2025) e Almahaqeri *et al.* (2026). As matrizes de confusão complementam o diagnóstico ao revelar quais pares de famílias (por exemplo, variantes de DoS *vs.* DDoS ou Mirai) concentram maior confusão entre classes.

Tabela 1 – Desempenho comparativo dos modelos em ataques conhecidos no CICIoT2023 (Protocolo A).


| **Tarefa / Modelo** | **Acurácia (%)** | **Precisão (%)** | **Recall (%)** | **Macro-F1** | **PR-AUC** | **FPR (%)** |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| Binária – Random Forest | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| Binária – XGBoost | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| Binária – MLP (opcional) | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| 8 Classes – Random Forest | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| 8 Classes – XGBoost | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| Referência – XGBoost (Almahaqeri et al., 2026) | 99,61 (bin.) | — | — | 0,995 (bin.) | — | — |

Fonte: Elaborado pelos autores (2026). \*Nota: valor de referência da literatura obtido com subamostragem estratificada e 23 atributos.

### 4.2 GENERALIZAÇÃO PARA ATAQUES NÃO VISTOS (PROTOCOLO B – LOCO)

A capacidade de detectar famílias ausentes durante o treinamento constitui um teste rigoroso de generalização além da validação padrão (Sarhan *et al.*, 2023). A Tabela 2 sumariza os resultados do Protocolo B (*Leave-One-Category-Out*) na tarefa binária, mensurando o *Recall*, o F1-Score e a queda relativa (`ΔRecall`) quando categorias estruturalmente distintas — como Mirai (botnet específica), *Recon* (varredura), *Spoofing* e *Web-based* — são mantidas exclusivamente no conjunto de teste. Espera-se observar menor degradação em ataques de padrão volumétrico similar aos presentes no treino e maior perda de cobertura em vetores de assinatura comportamental distinta, reforçando os limites práticos da detecção puramente supervisionada.

Tabela 2 – Avaliação de generalização para categorias de ataque não vistas no treinamento (Protocolo B – LOCO).


| **Categoria Retida no Treino** | **Modelo** | **Recall Conhecido (%)** | **Recall Não Visto (%)** | **ΔRecall (p.p.)** | **F1 Não Visto** | **PR-AUC Não Visto** |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| Mirai | RF / XGBoost | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| Recon (Reconhecimento) | RF / XGBoost | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| Spoofing | RF / XGBoost | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| Web-based | RF / XGBoost | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |

Fonte: Elaborado pelos autores (2026). p.p.: pontos percentuais de queda em relação ao cenário conhecido.

### 4.3 EXPLICABILIDADE COM SHAP E AUDITORIA DE ATRIBUTOS

A aplicação do `TreeExplainer` (Lundberg *et al.*, 2020) permite ir além das pontuações de importância por impureza de Gini, garantindo atribuição consistente para cada decisão do Random Forest e do XGBoost. A análise dos gráficos globais (*beeswarm* e ranqueamento médio `|SHAP|`) possibilita verificar se os modelos fundamentam suas predições em atributos de tráfego semanticamente coerentes com ataques de botnet — tais como taxa de pacotes por segundo, intervalos entre chegadas (*IAT*), proporções de flags TCP (`SYN`, `ACK`, `RST`) e estatísticas de comprimento de pacote — ou se dependem de artefatos estatísticos específicos de coleta, conforme alertado por Arp *et al.* (2022) e Kalakoti, Bahşi e Nõmm (2024).

Adicionalmente, a inspeção de explicações locais (*waterfall*) em instâncias mal classificadas — em especial falsos negativos em categorias minoritárias e falsos positivos em tráfego benigno intenso — esclarece as fronteiras de decisão onde fluxos legítimos de dispositivos IoT imitam rajadas de ataque. Esse diagnóstico orienta diretamente a seleção dos *k* atributos mais informativos para redução de dimensionalidade na etapa seguinte.

### 4.4 VIABILIDADE EM DISPOSITIVOS DE BORDA E LIMITAÇÕES

A implantação de detectores de botnets próximos à origem do tráfego — em roteadores domésticos ou *gateways* IoT de classe Raspberry Pi — impõe restrições rígidas de armazenamento, memória RAM e tempo de resposta por fluxo. A Tabela 3 compara os modelos completos e versões podadas via seleção SHAP (top-*k* atributos) quanto ao tamanho serializado em disco, pico de RAM e latência de inferência por fluxo, tomando como referência de literatura os 0,355 µs por amostra e 23 atributos alcançados por Almahaqeri *et al.* (2026). Enquanto florestas aleatórias profundas tendem a gerar arquivos extensos em memória devido à replicação de muitas árvores não podadas, o XGBoost tende a oferecer menor pegada de armazenamento e inferência previsível.

Tabela 3 – Custo computacional e viabilidade dos modelos para implantação em dispositivos de borda.


| **Modelo / Configuração** | **Nº Atributos** | **Tamanho Disco (MB)** | **RAM Pico (MB)** | **Latência Média (µs/fluxo)** | **Latência P95 (µs/fluxo)** | **Macro-F1** |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| Random Forest (46 atributos) | 46 | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| XGBoost (46 atributos) | 46 | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| XGBoost Podado (Top-k SHAP) | \[k\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| MLP Compacta (opcional) | 46 | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] | \[A preencher\] |
| Almahaqeri et al. (2026) | 23 | — | — | 0,355 | — | 0,995 (bin.) |

Fonte: Elaborado pelos autores (2026). \*Nota: valor de latência reportado por Almahaqeri et al. (2026) no CICIoT2023.

Por fim, cabe explicitar quatro limitações metodológicas relevantes à interpretação dos achados: (i) embora o CICIoT2023 utilize 105 dispositivos físicos, trata-se de ambiente controlado de laboratório, sujeito a viés de topologia e *design smells* de geração de tráfego (Flood *et al.*, 2024); (ii) em redes operacionais reais, onde o tráfego benigno predomina amplamente sobre ataques, a falácia da taxa base implica que mesmo baixas taxas de falsos positivos podem gerar elevado volume de alertas (Arp *et al.*, 2022); (iii) a avaliação centralizada pressupõe visibilidade integral dos fluxos, o que pode demandar arquiteturas federadas em cenários sensíveis à privacidade (Mothukuri *et al.*, 2022); e (iv) detectores supervisionados sem treinamento adversarial permanecem potencialmente vulneráveis a ataques de evasão que perturbam características de fluxo dentro de limites válidos de protocolo (Espindola *et al.*, 2026).

## **5 CONSIDERAÇÕES FINAIS**

Este trabalho apresentou a formulação científica, o referencial comparativo e a metodologia experimental de um estudo sobre detecção explicável de botnets IoT utilizando o conjunto de dados CICIoT2023. Ao integrar comitês de árvores amplamente empregados na literatura (Random Forest e XGBoost) a um pipeline rigoroso com barreira anti-vazamento, protocolo de retenção de categorias não vistas (LOCO), interpretação local e global por valores SHAP e perfilamento de latência e memória, o estudo estrutura uma resposta abrangente à pergunta sobre desempenho, transparência e aplicabilidade em borda.

A articulação entre métricas sensíveis ao desbalanceamento (Macro-F1 e PR-AUC) e explicações via `TreeExplainer` permite superar avaliações baseadas exclusivamente em acurácia global, oferecendo aos operadores de segurança rastreabilidade sobre os atributos de rede que sustentam cada alerta e viabilizando a poda controlada de variáveis para *gateways* restritos. A consolidação definitiva dos resultados empíricos nas Tabelas 1 a 3 e a inspeção detalhada das matrizes de confusão e gráficos SHAP validarão quantitativamente os compromissos entre precisão preditiva, generalização *zero-day* e eficiência computacional.

Como trabalhos futuros, destacam-se três frentes naturais de continuidade: (i) estender a avaliação para cenários de aprendizado federado entre múltiplos *gateways* IoT heterogêneos, preservando a privacidade dos fluxos locais na linha de Mothukuri *et al.* (2022) e sobre o conjunto Edge-IIoTset (Ferrag *et al.*, 2022); (ii) investigar a robustez dos modelos de árvore e das explicações SHAP frente a ataques adversariais no espaço de fluxo de rede (Espindola *et al.*, 2026); e (iii) realizar testes em tempo real em *hardware* embarcado dedicado (como plataformas ARM de baixo consumo) com captura direta de pacotes.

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
