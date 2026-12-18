# Fichamento 02 — Al-Shurbaji et al. (2025)

* **Referência (ABNT):** AL-SHURBAJI, T. *et al.* Deep learning-based intrusion detection system for detecting IoT botnet attacks: a review. **IEEE Access**, v. 13, p. 11792-11822, 2025.
* **DOI verificado (Open Access):** <https://doi.org/10.1109/ACCESS.2025.3526711>
* **Revisão coletiva:** Matheus Windson Libório Araújo, Vinicius Freire Pereira, Fernando Vinicius dos Santos Almeida
* **Data:** 18/12/2026
* **Issue relacionada:** `#6`
* **Status:** `[x] Concluído e revisado`

---

## 1. Problema e Objetivo
Revisão sistemática abrangente do estado da arte sobre Sistemas de Detecção de Intrusão (IDS) baseados em *Deep Learning* (DL) aplicados à detecção de ataques de botnets em ambientes IoT. O estudo classifica datasets, arquiteturas neurais, pré-processamento e os principais gargalos que impedem a implantação operacional desses detectores em dispositivos reais.

## 2. Datasets e Arquiteturas Analisados
* **Datasets recorrentes na literatura:** `BoT-IoT` (ambiente de *cyber range* simulado com DDoS/DoS/varredura/exfiltração), `N-BaIoT` (dispositivos comerciais infectados por Mirai e BASHLITE), além de bases de intrusão de rede gerais como `CICIDS` e `UNSW-NB15`.
* **Famílias de arquiteturas DL revisadas:**
  * **CNNs:** extração espacial de correlações entre atributos de pacotes/fluxos;
  * **RNNs e LSTMs:** modelagem temporal/sequencial para detectar sinais persistentes de Comando e Controle (C2) e ataques lentos;
  * **Autoencoders (AE):** detecção não supervisionada de anomalias baseada em erro de reconstrução sobre tráfego normal;
  * **Arquiteturas híbridas (CNN-LSTM, Transformers):** combinação de extração espacial e dependências temporais visando máxima acurácia multiclasse.

## 3. Desafios Abertos Apontados pelos Autores
1. **Restrições severas de hardware na borda IoT:** roteadores, sensores e *gateways* possuem CPU, memória RAM e energia limitados, inviabilizando redes profundas densas com alta latência local.
2. **Desbalanceamento severo de classes:** forte assimetria entre tráfego normal/volumétrico e vetores raros de botnet gera elevadas taxas de falsos negativos nas categorias minoritárias.
3. **Evolução e polimorfismo das botnets:** encriptação, novas variantes e táticas de evasão degradam modelos estáticos treinados apenas em ataques conhecidos.
4. **Privacidade e gargalo centralizado:** treinamento centralizado exige concentração de telemetria bruta, motivando pesquisas futuras em aprendizado federado (*Federated Learning*) e inferência leve na borda.
5. **Carência de transparência (XAI):** modelos profundos atuam como caixas-pretas, dificultando auditoria por analistas de segurança.

## 4. Conexão com o Nosso Projeto
* Fundamenta diretamente a **Introdução** e o **Quadro 2** (*Trabalhos Relacionados*), justificando por que nosso projeto prioriza **comitês de árvores leves (Random Forest e XGBoost)** combinados com **SHAP**, **teste LOCO** e **medição de custo computacional em borda** em vez de arquiteturas profundas pesadas e opacas.
