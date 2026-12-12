# AviSense-OestePR — Sensores de Baixo Custo e IoT para Avicultura (PPGTCA / TCA29)

> **Projeto de Pesquisa Aplicada e Engenharia Instrumental**  
> **Disciplina:** TCA29 – Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental  
> **Programa:** PPGTCA – Programa de Pós-Graduação em Tecnologias Computacionais para o Agronegócio (UTFPR – Câmpus Medianeira)  
> **Aplicação:** Monitoramento IoT, Calibração Instrumental e Controle Automático de Baixo Custo para Aviários no Oeste do Paraná  
> **Marco Atual:** **Ciclo 14/15 concluído (93,3% — Fase 2 em andamento)** • Projeto de Campo (Planta Baixa 100 m × 12 m + Invólucro IP65/ePTFE + DPS + Comissionamento) entregue; próximo e último ciclo: Dashboard IoT v2.0 + Artigo PPGTCA (ABNT) e encerramento

---

## 1. Visão Geral

O **AviSense-OestePR** é um estudo técnico-científico completo e um protótipo de arquitetura aberta para **ambiência avícola de precisão com hardware de baixo custo**. Ele nasce da integração entre a computação aplicada, a instrumentação analítica e a realidade agroindustrial do **Oeste do Paraná** (um dos maiores polos de produção avícola do Brasil), tomando como referência principal a dissertação *Avi-Sense ViewFarm* (USP/FZEA, 2024) e outros 10 trabalhos acadêmicos brasileiros (dissertações, artigos e TCCs da UTFPR, UNESP, USP, UFSC, IFMG, UFMT e SciELO).

O diferencial deste projeto frente a protótipos genéricos é unir, de forma documentada e replicável:
1. **Sensores de baixo custo** devidamente catalogados (princípio físico, faixa, precisão, resolução ADC, custo e limitações);
2. **Circuitos elétricos e planta baixa de campo desenhados em SVG** (esquemas pino a pino, condicionamento de sinal, proteção EMI/surtos/DPS, invólucro IP65 + membrana ePTFE e planta baixa em escala 100 m × 12 m);
3. **Metodologia de calibração e compensação instrumental** (ASTM E104, curvas de regressão linear e multivariada, $R^2$/RMSE, compensação de temperatura/umidade e validação reproduzível em Python);
4. **Controle automático em malha fechada + TinyML + Simulação 42 dias** (ventilação mínima, exaustão gradual PWM 25 kHz, nebulização pulsada, fotoperíodo por semana de vida, *fail-safe* em camadas, classificador neural MLP 4–8–3 em C++ e simulador dinâmico AC vs. ANC sob clima *Köppen Cfa*);
5. **Infraestrutura IoT pronta para implantação + Dashboard Web interativo** ([`iot/`](iot/) com Docker Compose, Eclipse Mosquitto MQTT, fluxo Node-RED, contrato JSON Schema Draft 2020-12 e simulador de 4 nós; além de [`docs/index.html`](docs/index.html) 100% nativo, zero CDN);
6. **Estudo de implantação no Oeste do Paraná, FMEA de campo, engenharia de vazio sanitário e roteiro de apresentação TCA29** (11 municípios prioritários, clima Köppen *Cfa*, cooperativas, análise crítica das 11 obras e checklist de comissionamento em granja).

---

## 2. Arquitetura em 5 Camadas

```mermaid
flowchart LR
    S["1. Sensoriamento (BME280, MQ-135/137, MH-Z19B, BH1750, HX711, HC-SR04/JSN-SR04T, YF-S201)"] --> C["2. Processamento e Controle (ESP32: ADC1/I2C, Filtro, Compensação T/UR, TinyML, Histerese/PWM)"]
    C --> A["3. Atuadores e Fail-Safe (Relés JD-VCC, Vent. Mínima, Exaustores PWM/VFD, Nebulização, Termostato 38 °C)"]
    C --> N["4. Comunicação Rural (ESP-NOW intra-galpão + LoRa 915 MHz AU915 + MQTT/Wi-Fi + MicroSD)"]
    N --> D["5. Borda/Nuvem e Dashboard IoT (Mosquitto + Node-RED Docker / ThingSpeak / Dashboard Zero-CDN + Python)"]
```

---

## 3. Resumo Executivo dos Principais Indicadores Consolidados

| Dimensão Técnica | Resultado Consolidado (Ciclos 01–14) | Referência no Repositório |
| :--- | :--- | :--- |
| **Base Científica** | **11 obras brasileiras verificadas** (USP, UNESP, 3× UTFPR, UFSC, IFMG, UFMT, SciELO) e **10 famílias de sensores** catalogadas | [`docs/01`](docs/01-arquitetura-e-escopo.md) • [`docs/02`](docs/02-catalogo-sensores.md) |
| **Engenharia Elétrica & Planta Baixa** | **5 diagramas vetoriais SVG** (4 circuitos pino a pino + planta baixa `100 m × 12 m`, corte vertical e invólucro IP65/ePTFE) | [`docs/03`](docs/03-circuitos-e-implementacao.md) • [`docs/14`](docs/14-instalacao-campo-enclosure-posicionamento.md) • [`circuitos/`](circuitos/) |
| **Custos (BOM 51 Itens)** | **R$ 271** (Nível 1 Didático) • **R$ 575** (Nível 2 Piloto IP65) • **R$ 3.198** (Nível 3 Galpão 100 m — **63% em confiabilidade rural**) | [`docs/04`](docs/04-custos-bom-viabilidade.md) • [`dados/bom_custos.csv`](dados/bom_custos.csv) |
| **Viabilidade (Embrapa CIAS PR)** | OPEX **R$ 439,15/ano** • TCO **1,23 centavo/ave** (3 anos) • Economia **−51% a −87%** vs. comerciais • *Payback* simulado: **14,3 meses** (C1 produtor) a **2,0 meses / 1,1 lote** (C3 cooperativa) | [`docs/04`](docs/04-custos-bom-viabilidade.md) |
| **Calibração Python *(bancada sintética)*** | Redução de RMSE: `BME280` **−78,0%** ($T$) / **−89,7%** ($UR$), `MQ-135` **−80,5%** (comp. $T$/$UR$, $R^2 = 0{,}9859$), `HC-SR04` **−88,9%** ($v_{\text{som}}(T)$), `YF-S201` **−83,7%** | [`docs/05`](docs/05-metodologia-calibracao-validacao.md) • [`calibracao/`](calibracao/) |
| **Oeste do Paraná (Köppen *Cfa*)** | **11 municípios** (desnível `258–781 m`), ecossistema cooperativo (Lar, C.Vale, Copacol, Frimesa, Coopavel, Copagril, BRF), **mapa SVG georreferenciado** e plano em **3 ondas** a partir da UTFPR Medianeira | [`docs/06`](docs/06-regioes-oeste-parana.md) • [`mapa SVG`](docs/img/mapa-oeste-parana-avicultura.svg) |
| **Firmware ESP32 & Wokwi** | Controle completo em malha fechada (semanas 1–6), PWM 25 kHz, nebulização pulsada, Watchdog 15 s, `ESTADO_FAIL_SAFE` e **6 ensaios interativos Wokwi** | [`firmware/avisense_oestepr/`](firmware/avisense_oestepr/) • [`firmware/wokwi/`](firmware/wokwi/) |
| **Dashboard IoT v1.0** | Interface web **zero-CDN** em 6 abas, 9 KPIs, gráficos SVG 24h, injetor de 5 cenários/falhas, 2 calculadoras metrológicas e simulador de *payback* | [`docs/index.html`](docs/index.html) |
| **FMEA, Manutenção & Defesa** | **16 modos de falha**: RPN médio reduzido de **`227,1` → `32,2` (−85,8%)** (0 críticos residuais); manutenção no vazio sanitário; **18 slides + demo + 12 Q&As** para TCA29 | [`docs/09`](docs/09-analise-critica-limitacoes.md) • [`docs/apresentacao-tca29.md`](docs/apresentacao-tca29.md) |
| **TinyML MLP 4–8–3 *(dataset sintético)*** | **94,86%** acurácia de validação (`Macro-F1 = 0,9487`, **0 erros graves** `0↔2`, `94,17%–95,83%` nas 6 semanas), **67 parâmetros (268 B Flash)**, **56 MACs (< 25 µs)** e paridade Python $\leftrightarrow$ C++ de $5{,}0\times 10^{-7}$ | [`docs/11`](docs/11-tinyml-classificacao-embarcada.md) • [`tinyml/`](tinyml/) • [`modelo_tinyml.h`](firmware/avisense_oestepr/modelo_tinyml.h) |
| **Simulação 42d AC vs. ANC *(simulado)*** | Conforto térmico **+24,4 p.p.** (Verão) / **+29,4 p.p.** (Inverno, **97,9%**), **−100%** horas críticas de $\text{NH}_3$/$\text{CO}_2$, **−27,3% a −60,0%** energia de ventilação PWM/VFD vs. ON/OFF mesma vazão e **−65% a −80%** água de nebulização | [`docs/12`](docs/12-simulacao-lote-42-dias.md) • [`simulacao/`](simulacao/) • [`gráfico SVG`](simulacao/graficos/comparativo-ac-vs-anc-42d.svg) |
| **Infraestrutura Edge IoT *(validação sintética)*** | Stack Docker `Mosquitto 2.0 + Node-RED 4.0` (< 260 MB RAM), contrato **JSON Schema Draft 2020-12**, fluxo com **30 nós nativos** (CSV/JSONL/SQLite, anti-spam, LWT/watchdog 60 s, API HTTP) e simulador 4 nós com **40/40 pacotes válidos** nos 5 cenários | [`docs/13`](docs/13-infraestrutura-iot-mqtt-nodered.md) • [`iot/`](iot/) |
| **Engenharia de Campo & RF *(cálculos de projeto)*** | Planta baixa `100 m × 12 m` em escala (4 nós + silo/água/quadro/Gateway LoRa), IP65 vs. IP69K (IEC 60529), **membrana ePTFE** + barreira térmica $\ge 5\text{ cm}$, **proibição de siloxanos**, 3 estágios **DPS Classe II / NBR 5410** e **checklist de 20 itens** de comissionamento | [`docs/14`](docs/14-instalacao-campo-enclosure-posicionamento.md) • [`planta SVG`](circuitos/05-planta-baixa-posicionamento-galpao.svg) |

> **Transparência científica:** os ensaios numéricos de calibração (Ciclo 05), os cenários de sensibilidade financeira (Ciclo 04), a telemetria do dashboard (Ciclo 08), os RPNs da FMEA de projeto (Ciclo 09), o dataset TinyML (Ciclo 11), a simulação dinâmica de 42 dias (Ciclo 12), o simulador MQTT de 4 nós (Ciclo 13) e os orçamentos analíticos de enlace RF/queda de tensão (Ciclo 14) estão explicitamente rotulados como **dados sintéticos/simulados ou estimativas analíticas de engenharia**, aguardando a validação física em laboratório e em aviários reais na **Onda 1 (Medianeira/Matelândia)**.

---

## 4. Estrutura do Repositório

| Diretório / Arquivo | Descrição |
| :--- | :--- |
| [`docs/01-arquitetura-e-escopo.md`](docs/01-arquitetura-e-escopo.md) | Escopo completo, alinhamento com o PPGTCA/TCA29, arquitetura em 5 camadas e 11 referências catalogadas |
| [`docs/02-catalogo-sensores.md`](docs/02-catalogo-sensores.md) | Catálogo técnico detalhado de 10 famílias de sensores de baixo custo, princípios físicos, limites, posicionamento no galpão e matriz comparativa |
| [`docs/03-circuitos-e-implementacao.md`](docs/03-circuitos-e-implementacao.md) | Guia de engenharia elétrica pino a pino, condicionamento $5\text{ V}\to 3{,}3\text{ V}$, proteção EMI/Snubber/Flyback, isolamento `JD-VCC` e roteiro de montagem |
| [`circuitos/`](circuitos/) | **5 diagramas vetoriais em SVG:** nó de ambiência, módulo de atuadores (relés + MOSFET PWM/VFD), nó silo/água/balança, topologia rural `ESP-NOW`/`LoRa 915 MHz` e [`05-planta-baixa-posicionamento-galpao.svg`](circuitos/05-planta-baixa-posicionamento-galpao.svg) (galpão 100 m × 12 m + corte vertical + detalhe IP65/ePTFE) |
| [`docs/04-custos-bom-viabilidade.md`](docs/04-custos-bom-viabilidade.md) | Levantamento de custos (BOM em 3 níveis), OPEX/TCO por ave, comparativo com controladores comerciais e análise VPL/TIR/*payback* (base Embrapa CIAS PR) |
| [`dados/bom_custos.csv`](dados/bom_custos.csv) | Planilha estruturada com 51 itens cotados no mercado brasileiro (mínimo, médio e máximo) nos 3 níveis de implantação |
| [`docs/05-metodologia-calibracao-validacao.md`](docs/05-metodologia-calibracao-validacao.md) | Metodologia completa de calibração (ASTM E104, MQO linear/multivariado, compensação $T$/$UR$ no `MQ-135`, $v_{\text{som}}(T)$ no `HC-SR04`, gravimetria e protocolo AC vs. ANC) |
| [`calibracao/`](calibracao/) | Pipeline Python sem dependências externas ([`calibracao_sensores.py`](calibracao/calibracao_sensores.py)), CSV de bancada sintético rotulado, relatório JSON e **4 gráficos SVG** em `calibracao/graficos/` |
| [`docs/06-regioes-oeste-parana.md`](docs/06-regioes-oeste-parana.md) | Estudo territorial, climático (Köppen *Cfa*) e cooperativo (Lar, C.Vale, Copacol, Frimesa, Coopavel, Copagril, BRF) dos 11 municípios prioritários do Oeste do PR + matriz multicritério em 3 ondas |
| [`docs/img/mapa-oeste-parana-avicultura.svg`](docs/img/mapa-oeste-parana-avicultura.svg) | Mapa esquemático vetorial georreferenciado da Mesorregião Oeste Paranaense (50 municípios, 3 microrregiões, BR-277/BR-163 e ondas piloto a partir da UTFPR Medianeira) |
| [`firmware/avisense_oestepr/`](firmware/avisense_oestepr/) | Firmware ESP32 completo ([`avisense_oestepr.ino`](firmware/avisense_oestepr/avisense_oestepr.ino), [`config_setpoints.h`](firmware/avisense_oestepr/config_setpoints.h) e [`modelo_tinyml.h`](firmware/avisense_oestepr/modelo_tinyml.h)): calibração/compensação $T$/$UR$, ITU, máquina de estados (semanas 1–6), PWM 25 kHz, *fail-safe*, JSON/MQTT/ESP-NOW e inferência TinyML MLP 4–8–3 |
| [`firmware/wokwi/`](firmware/wokwi/) | Projeto pronto para simulação online no Wokwi ([`diagram.json`](firmware/wokwi/diagram.json) e [`README.md`](firmware/wokwi/README.md)) com roteiro de 6 ensaios interativos |
| [`docs/index.html`](docs/index.html) (+ [`styles.css`](docs/styles.css), [`app.js`](docs/app.js)) | **Dashboard IoT Avícola Interativo (v1.0 — zero CDN):** telemetria 24h simulada (semanas 1–6 e clima *Cfa* Oeste PR), 9 KPIs, gráficos SVG nativos, injetor de falhas/onda de calor, controle de atuadores, calculadoras de calibração/payback e galerias SVG (evoluído para v2.0 no Ciclo 15) |
| [`docs/09-analise-critica-limitacoes.md`](docs/09-analise-critica-limitacoes.md) | Análise crítica comparativa das 11 obras, limitações analíticas/eletrônicas, **Matriz FMEA** de 16 modos de falha (RPN antes/depois), plano de manutenção no vazio sanitário e segurança cibernética IoT/*fail-safe* |
| [`docs/apresentacao-tca29.md`](docs/apresentacao-tca29.md) | **Roteiro completo de apresentação TCA29 (18 slides estruturados):** falas sugeridas, demonstração passo a passo do Dashboard IoT/Wokwi, 12 respostas a perguntas prováveis da banca e adaptação 15 min / 22 min *(atualizado no Ciclo 15 com resultados da Fase 2)* |
| [`tinyml/`](tinyml/) • [`docs/11-tinyml-classificacao-embarcada.md`](docs/11-tinyml-classificacao-embarcada.md) | Pipeline TinyML MLP 4–8–3 em Python padrão ([`treinar_modelo_tinyml.py`](tinyml/treinar_modelo_tinyml.py)), métricas sintéticas ([`metricas_tinyml_exemplo.json`](tinyml/metricas_tinyml_exemplo.json)), matriz de confusão + convergência SVG ([`matriz-confusao-tinyml.svg`](tinyml/graficos/matriz-confusao-tinyml.svg)) e header C++ validado para ESP32 |
| [`simulacao/`](simulacao/) • [`docs/12-simulacao-lote-42-dias.md`](docs/12-simulacao-lote-42-dias.md) | Simulador físico-zootécnico de 42 dias em Python padrão ([`simular_lote_42dias.py`](simulacao/simular_lote_42dias.py)), série diária simulada ([`resultados_lote_42d_exemplo.csv`](simulacao/resultados_lote_42d_exemplo.csv)), resumo + testes $t$ pareados ([`resumo_simulacao_exemplo.json`](simulacao/resumo_simulacao_exemplo.json)) e painel comparativo SVG ([`comparativo-ac-vs-anc-42d.svg`](simulacao/graficos/comparativo-ac-vs-anc-42d.svg)) |
| [`iot/`](iot/) • [`docs/13-infraestrutura-iot-mqtt-nodered.md`](docs/13-infraestrutura-iot-mqtt-nodered.md) | Stack Edge Docker ([`docker-compose.yml`](iot/docker-compose.yml) + [`mosquitto.conf`](iot/mosquitto/config/mosquitto.conf)), fluxo Node-RED nativo ([`nodered-flow-avisense.json`](iot/nodered-flow-avisense.json)), contrato JSON Schema Draft 2020-12 ([`schema-telemetria.json`](iot/schema-telemetria.json)) e simulador de 4 nós ([`simulador_nos_mqtt.py`](iot/simulador_nos_mqtt.py)) |
| [`docs/14-instalacao-campo-enclosure-posicionamento.md`](docs/14-instalacao-campo-enclosure-posicionamento.md) • [`05-planta-baixa SVG`](circuitos/05-planta-baixa-posicionamento-galpao.svg) | Engenharia mecânica/elétrica/RF de campo: planta baixa `100 m × 12 m`, corte vertical, invólucro IP65 (IEC 60529), membrana hidrofóbica ePTFE, segregação térmica/siloxanos, protocolo de vazio sanitário, DPS Classe II (NBR 5410) e checklist de 20 itens de comissionamento |
| `docs/15-artigo-tecnico-ppgtca.md` | *(Ciclo 15)* Artigo técnico-científico consolidado em formato acadêmico PPGTCA/ABNT |
| [`ROADMAP_5H.md`](ROADMAP_5H.md) / [`PROGRESSO_5H.json`](PROGRESSO_5H.json) | Controle dos 15 ciclos de execução (7h30 totais, 30 min por ciclo) |

---

## 5. Acompanhamento da Execução Contínua (7h30 — 15 Ciclos de 30 min)

### Fase 1 — Núcleo Técnico (Ciclos 01 a 10) — **10/10 Concluídos (100%)**

| Ciclo | Módulo / Entregável | Status | Pull Request |
| :---: | :--- | :---: | :---: |
| **01** | Fundação, Arquitetura 5 Camadas, 11 Referências e Base do Dashboard IoT | Concluído | [#1](https://github.com/tassid/ppgtca-tca29/pull/1) |
| **02** | Catálogo Técnico Completo de Sensores de Baixo Custo na Avicultura | Concluído | [#2](https://github.com/tassid/ppgtca-tca29/pull/2) |
| **03** | Esquemas Elétricos e Circuitos Desenhados em SVG (Pino a Pino + EMI) | Concluído | [#3](https://github.com/tassid/ppgtca-tca29/pull/3) |
| **04** | Levantamento de Custos (BOM em 3 Tiers) e Análise de Viabilidade/Payback | Concluído | [#4](https://github.com/tassid/ppgtca-tca29/pull/4) |
| **05** | Metodologia de Calibração, Compensação T/UR, Scripts Python e Validação | Concluído | [#5](https://github.com/tassid/ppgtca-tca29/pull/5) |
| **06** | Estudo de Implantação no Oeste do Paraná (Municípios, Clima e Cooperativas) | Concluído | [#6](https://github.com/tassid/ppgtca-tca29/pull/6) |
| **07** | Firmware ESP32 Completo + Controle Malha Fechada + Simulação Wokwi | Concluído | [#8](https://github.com/tassid/ppgtca-tca29/pull/8) |
| **08** | Dashboard IoT Interativo Completo (Séries 24h, ITU, Atuadores, Alertas e Calibração) | Concluído | [#9](https://github.com/tassid/ppgtca-tca29/pull/9) |
| **09** | Análise Crítica, Limitações, FMEA de Campo e Plano de Manutenção | Concluído | [#10](https://github.com/tassid/ppgtca-tca29/pull/10) |
| **10** | Consolidação Fase 1 e Roteiro da Apresentação TCA29 | Concluído | [#11](https://github.com/tassid/ppgtca-tca29/pull/11) |

### Fase 2 — 5 Rodadas Extras de Aprofundamento (Ciclos 11 a 15) — **4/5 Concluídos**

| Ciclo | Módulo / Entregável | Status | Pull Request |
| :---: | :--- | :---: | :---: |
| **11** | TinyML Embarcado e Classificação de Conforto Ambiental (MLP 4–8–3 Python + C++) | Concluído | [#12](https://github.com/tassid/ppgtca-tca29/pull/12) |
| **12** | Simulação Dinâmica de Lote Completo (42 Dias) — AC vs. ANC e Energia/Água | Concluído | [#13](https://github.com/tassid/ppgtca-tca29/pull/13) |
| **13** | Infraestrutura IoT Pronta para Implantação (MQTT, Node-RED, Schema e Simulador) | Concluído | [#14](https://github.com/tassid/ppgtca-tca29/pull/14) |
| **14** | Projeto de Campo: Enclosure IP65, Proteção de Sensores e Planta Baixa 100 m × 12 m | Concluído | [#15](https://github.com/tassid/ppgtca-tca29/pull/15) |
| **15** | Dashboard IoT v2.0, Artigo Técnico-Científico PPGTCA (ABNT) e Encerramento Final | Pendente | — |

---

## 6. Guia Rápido de Uso e Reprodução (Quickstart)

1. **Visualizar o Dashboard IoT (`docs/index.html`):**
   - **Localmente (offline):** clone o repositório e abra `docs/index.html` diretamente em qualquer navegador moderno (não requer servidor, Node.js ou conexão à internet).
   - **Via GitHub Pages:** em `Settings → Pages`, selecione a branch `main` e a pasta `/docs` para publicar em `https://tassid.github.io/ppgtca-tca29/`.
2. **Reexecutar o Pipeline de Calibração (Python 3 padrão, sem pacotes externos):**
   ```bash
   python calibracao/calibracao_sensores.py
   ```
   Gera `calibracao/relatorio_calibracao_exemplo.json` e os 4 gráficos vetoriais em `calibracao/graficos/`.
3. **Treinar e Exportar o Classificador TinyML MLP 4–8–3 (Python 3 padrão):**
   ```bash
   python tinyml/treinar_modelo_tinyml.py
   ```
   Treina o classificador no dataset sintético de exemplo, gera `tinyml/metricas_tinyml_exemplo.json`, `tinyml/graficos/matriz-confusao-tinyml.svg` e exporta `firmware/avisense_oestepr/modelo_tinyml.h`.
4. **Executar a Simulação Dinâmica de Lote Completo (42 Dias — AC vs. ANC):**
   ```bash
   python simulacao/simular_lote_42dias.py
   ```
   Simula os ciclos completos de Verão e Inverno sob clima *Köppen Cfa* do Oeste PR (`dt = 5 min`), gerando `simulacao/resultados_lote_42d_exemplo.csv`, `simulacao/resumo_simulacao_exemplo.json` e `simulacao/graficos/comparativo-ac-vs-anc-42d.svg`.
5. **Testar a Infraestrutura IoT (MQTT + Node-RED) e o Simulador de 4 Nós:**
   ```bash
   # Teste offline em modo dry-run com validação JSON Schema (zero dependências obrigatórias)
   python iot/simulador_nos_mqtt.py --dry-run --ciclos 2 --cenario onda_calor --validate-schema

   # Ou subir o stack local (Eclipse Mosquitto + Node-RED em http://localhost:1880)
   cd iot && docker compose up -d
   ```
6. **Simular o Firmware ESP32 no Wokwi (sem placa física):**
   - Siga o guia em [`firmware/wokwi/README.md`](firmware/wokwi/README.md) ativando `#define AVISENSE_WOKWI_MODE 1` em `config_setpoints.h` e testando os 6 ensaios interativos via Serial Monitor (`115200 bps`).
7. **Consultar Engenharia de Campo e Checklist de Comissionamento em Granja:**
   - Utilize [`docs/14-instalacao-campo-enclosure-posicionamento.md`](docs/14-instalacao-campo-enclosure-posicionamento.md) e a planta baixa em escala [`circuitos/05-planta-baixa-posicionamento-galpao.svg`](circuitos/05-planta-baixa-posicionamento-galpao.svg) para montagem IP65/ePTFE, proteção no vazio sanitário e verificação dos 20 itens de campo.
8. **Preparar a Apresentação para a Disciplina TCA29:**
   - Utilize [`docs/apresentacao-tca29.md`](docs/apresentacao-tca29.md) (18 slides com falas, roteiro cronometrado de demo ao vivo e 12 respostas técnicas para arguição).
