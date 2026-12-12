# Roadmap de Execução — 7h30 (15 Ciclos de 30 Minutos: 10 Base + 5 Extras)

Cada ciclo executa a entrega de um módulo completo, abre uma branch `ciclo-XX-...`, cria um Pull Request detalhado, realiza o merge na branch `main`, atualiza `PROGRESSO_5H.json` e `README.md`, e entrega um resumo estruturado de progresso.

---

## Fase 1 — Ciclos 01 a 10 (5 horas iniciais)

### Ciclo 01 (0h00 – 0h30) — Fundação, Arquitetura e Base do Dashboard
- **Branch:** `ciclo-01-fundacao-arquitetura`
- **Entregas:**
  - `README.md` com visão geral, arquitetura Mermaid e tabela de ciclos.
  - `ROADMAP_5H.md` e `PROGRESSO_5H.json`.
  - `docs/01-arquitetura-e-escopo.md` com fundamentação PPGTCA/TCA29, requisitos e catálogo das 11 referências verificadas.
  - `docs/index.html` (v0.1 — estrutura inicial do dashboard IoT).

### Ciclo 02 (0h30 – 1h00) — Catálogo Técnico Completo de Sensores de Baixo Custo
- **Branch:** `ciclo-02-catalogo-sensores`
- **Entregas:**
  - `docs/02-catalogo-sensores.md` catalogando detalhadamente **10 famílias de sensores** aplicados à avicultura: BME280, DHT22 vs. DHT11, DS18B20, MQ-135, MQ-137, MH-Z19B/SCD40, BH1750 vs. LDR, HX711 + célula de carga, HC-SR04 (silo/ração) e YF-S201 (fluxo de água).
  - Para cada sensor: nome, modelo, princípio físico, interface (I2C/1-Wire/ADC/UART), faixa de medição, precisão, resolução, alimentação, aplicação no aviário, limitações críticas e referências acadêmicas.
  - Atualização do `README.md` e `PROGRESSO_5H.json`.

### Ciclo 03 (1h00 – 1h30) — Circuitos Elétricos Desenhados (SVG) e Pinagem
- **Branch:** `ciclo-03-circuitos-esquemas-svg`
- **Entregas:**
  - `docs/03-circuitos-e-implementacao.md` com guia passo a passo de montagem, tabelas completas de pinagem, condicionamento de sinal (divisor de tensão 5V→3.3V no MQ-135, pull-ups I2C/1-Wire, capacitores de desacoplamento, proteção contra transientes/EMI).
  - **4 esquemas elétricos vetoriais desenhados em SVG** (nítidos e incorporados na documentação e no dashboard):
    1. `circuitos/01-no-sensor-esp32-ambiencia.svg`
    2. `circuitos/02-modulo-atuadores-rele-pwm.svg`
    3. `circuitos/03-no-racao-agua-ultrassom-fluxo.svg`
    4. `circuitos/04-topologia-rede-rural-lora-espnow.svg`

### Ciclo 04 (1h30 – 2h00) — Levantamento de Custos (BOM) e Viabilidade Econômica
- **Branch:** `ciclo-04-custos-bom-viabilidade`
- **Entregas:**
  - `docs/04-custos-bom-viabilidade.md` + `dados/bom_custos.csv` com preços pesquisados no mercado brasileiro em 3 configurações (Didático TCA29, Nó Avícola Piloto, Galpão Comercial 100 m), OPEX/TCO, comparativo comercial e análise de retorno.

### Ciclo 05 (2h00 – 2h30) — Metodologia de Calibração, Compensação e Validação
- **Branch:** `ciclo-05-calibracao-validacao`
- **Entregas:**
  - `docs/05-metodologia-calibracao-validacao.md`, `calibracao/calibracao_sensores.py`, `calibracao/dados_bancada_exemplo.csv` (rotulado como sintético), `calibracao/relatorio_calibracao_exemplo.json` e 4 gráficos SVG em `calibracao/graficos/`.

### Ciclo 06 (2h30 – 3h00) — Estudo de Implantação no Oeste do Paraná
- **Branch:** `ciclo-06-regioes-oeste-parana`
- **Entregas:**
  - `docs/06-regioes-oeste-parana.md` com dados reais (IBGE/SEAB-PR/DERAL/ABPA), clima Köppen Cfa, cooperativas (Lar, C.Vale, Copacol, Frimesa, Coopavel, Copagril, BRF), matriz multicritério em 3 ondas e mapa SVG `docs/img/mapa-oeste-parana-avicultura.svg`.

### Ciclo 07 (3h00 – 3h30) — Firmware ESP32, Controle Automático e Simulação Wokwi
- **Branch:** `ciclo-07-firmware-esp32-controle`
- **Entregas:**
  - `firmware/avisense_oestepr/avisense_oestepr.ino` — firmware C++/Arduino completo, modular e bem comentado para ESP32: leitura BME280 (I2C), MQ-135 (ADC com média móvel e compensação T/UR), BH1750 (I2C), HC-SR04 (com compensação térmica), cálculo de ITU, máquina de estados de controle por semana de vida (1ª a 6ª semana), controle por histerese + PWM e payload JSON via MQTT/ThingSpeak/ESP-NOW.
  - `firmware/avisense_oestepr/config_setpoints.h` — tabela de *set-points* zootécnicos por idade do lote.
  - `firmware/wokwi/diagram.json` e `firmware/wokwi/README.md` — configuração pronta para simulação no Wokwi.

### Ciclo 08 (3h30 – 4h00) — Dashboard IoT Completo (`docs/index.html`)
- **Branch:** `ciclo-08-dashboard-iot-completo`
- **Entregas:**
  - Evolução completa de `docs/index.html` (+ `docs/app.js` e `docs/styles.css`) transformando a página em um **Dashboard IoT Avícola completo e interativo**: telemetria 24h simulada (seletor semana 1–6 e Verão/Inverno Oeste PR), cards KPI de todos os sensores, gráficos interativos nativos (sem depender de CDN instável), painel de controle automático + injeção de perturbações e abas para circuitos SVG, calibração, BOM e mapa do Oeste do Paraná.

### Ciclo 09 (4h00 – 4h30) — Análise Crítica, Limitações, FMEA e Manutenção
- **Branch:** `ciclo-09-analise-critica-fmea`
- **Entregas:**
  - `docs/09-analise-critica-limitacoes.md`: comparativo crítico aprofundado dos 11 trabalhos acadêmicos, matriz FMEA de falhas em campo avícola, cronograma de manutenção preventiva/recalibração e boas práticas de segurança IoT e operação *fail-safe*.

### Ciclo 10 (4h30 – 5h00) — Consolidação Fase 1 e Roteiro da Apresentação TCA29
- **Branch:** `ciclo-10-consolidacao-apresentacao`
- **Entregas:**
  - `docs/apresentacao-tca29.md` — roteiro completo de apresentação (15–20 slides estruturados com falas sugeridas, destaques técnicos de sensores/calibração, roteiro de demonstração ao vivo do dashboard e respostas a perguntas prováveis da banca/professores).
  - Revisão geral da Fase 1 no `README.md` e avanço de `PROGRESSO_5H.json` para o Ciclo 11 (mantendo `concluido: false` para seguir na Fase 2).

---

## Fase 2 — 5 Rodadas Extras (Ciclos 11 a 15 — 5h00 a 7h30)

### Ciclo 11 (5h00 – 5h30) — TinyML Embarcado e Classificação de Conforto Ambiental
- **Branch:** `ciclo-11-tinyml-classificacao-embarcada`
- **Entregas:**
  - `tinyml/treinar_modelo_tinyml.py` — script Python reproduzível (sem dependências pesadas) que gera dataset sintético rotulado (confortável / alerta baixo / alerta crítico com base em $T$, $UR$, $\text{NH}_3$, $\text{CO}_2$ e semana do lote), treina uma rede neural MLP 4–8–3 (inspirada no *Avi-Sense ViewFarm*, USP 2024) com divisão treino/validação 80%/20%, calcula acurácia, precisão/recall/F1 e matriz de confusão, gera `tinyml/metricas_tinyml_exemplo.json`, `tinyml/graficos/matriz-confusao-tinyml.svg` e exporta os pesos/biases prontos para C++ em `firmware/avisense_oestepr/modelo_tinyml.h`.
  - `docs/11-tinyml-classificacao-embarcada.md` — documentação técnica da arquitetura MLP 4–8–3, custo de memória flash/RAM e latência estimada no ESP32, e integração com o controle por histerese/PWM.

### Ciclo 12 (5h30 – 6h00) — Simulação Dinâmica de Lote Completo (42 Dias): AC vs. ANC
- **Branch:** `ciclo-12-simulacao-lote-42-dias`
- **Entregas:**
  - `simulacao/simular_lote_42dias.py` — simulador físico-zootécnico em Python (executado e validado localmente) simulando um ciclo completo de 42 dias de frangos de corte sob perfil climático *Köppen Cfa* do Oeste do Paraná (cenário verão e inverno), comparando **Ambiente Controlado (AC)** com PWM/ventilação mínima versus **Ambiente Não Controlado / Manual (ANC)** — seguindo o desenho experimental de Girardi (2018) e *Avi-Sense ViewFarm* (2024).
  - `simulacao/resultados_lote_42d_exemplo.csv` e `simulacao/resumo_simulacao_exemplo.json` (explicitamente rotulados como dados simulados) + `simulacao/graficos/comparativo-ac-vs-anc-42d.svg` (horas fora da termoneutralidade, picos de $\text{NH}_3$/$\text{CO}_2$, consumo elétrico estimado PWM vs. liga-desliga e consumo de água de nebulização).
  - `docs/12-simulacao-lote-42-dias.md` — análise completa dos resultados simulados e limitações do modelo.

### Ciclo 13 (6h00 – 6h30) — Infraestrutura IoT Pronta para Implantação (MQTT + Node-RED)
- **Branch:** `ciclo-13-infraestrutura-iot-mqtt-nodered`
- **Entregas:**
  - `iot/docker-compose.yml` — stack leve e replicável (Eclipse Mosquitto MQTT + Node-RED + volume de persistência) para rodar em Raspberry Pi 4 ou PC local da granja/laboratório UTFPR.
  - `iot/nodered-flow-avisense.json` — fluxo Node-RED JSON válido e importável com subscrição MQTT, validação de limites críticos, registro em CSV/SQLite e alertas.
  - `iot/schema-telemetria.json` — contrato JSON Schema validado para os pacotes de telemetria dos nós ESP32.
  - `iot/simulador_nos_mqtt.py` — script Python testado localmente em modo `--dry-run` (e pronto para publicar em broker MQTT real) simulando 4 nós distribuídos no galpão.
  - `docs/13-infraestrutura-iot-mqtt-nodered.md` — guia passo a passo de deploy local, segurança MQTT (TLS/autenticação) e integração ThingSpeak/Node-RED.

### Ciclo 14 (6h30 – 7h00) — Projeto Mecânico de Campo, Enclosure IP65 e Planta Baixa de Galpão
- **Branch:** `ciclo-14-instalacao-campo-enclosure-planta`
- **Entregas:**
  - `circuitos/05-planta-baixa-posicionamento-galpao.svg` — planta baixa vetorial nítida de um galpão avícola de 100 m × 12 m (padrão Oeste PR) mostrando posicionamento dos 4 nós sensores (entrada/placas evaporativas, zona 1, zona 2, exaustão), altura de instalação ao nível das aves vs. teto, silo de ração (HC-SR04), linha de água (YF-S201), quadro de atuadores, gateway LoRa e áreas de atenuação RF (referência Nunes et al., SciELO 2011).
  - `docs/14-instalacao-campo-enclosure-posicionamento.md` — especificações de caixa hermética IP65, membrana hidrofóbica PTFE para proteger BME280 contra poeira de cama e lavagem no vazio sanitário, câmara respirável do MQ-135, prensa-cabos, aterramento/proteção contra surtos rurais (DPS) e checklist de comissionamento em granja.

### Ciclo 15 (7h00 – 7h30) — Dashboard IoT v2.0, Artigo Técnico-Científico PPGTCA e Encerramento
- **Branch:** `ciclo-15-dashboard-v2-artigo-final`
- **Entregas:**
  - Evolução do Dashboard IoT (`docs/index.html`, `docs/app.js`, `docs/styles.css`) para a **v2.0**, integrando visualização dos resultados de **TinyML (classificador 4–8–3 em tempo real no dashboard)**, **Comparativo AC vs. ANC (42 dias)** e a **Planta Baixa Interativa do Galpão 100 m × 12 m** (`circuitos/05-planta-baixa-posicionamento-galpao.svg`).
  - `docs/15-artigo-tecnico-ppgtca.md` — manuscrito técnico-científico consolidado em estrutura acadêmica PPGTCA (Título, Resumo/Abstract, Introdução, Referencial das 11 obras, Materiais e Métodos, Resultados de Calibração/TinyML/Simulação 42d, Análise Regional Oeste PR, Discussão Crítica/FMEA, Conclusão e Referências em formato ABNT).
  - Atualização final de `docs/apresentacao-tca29.md`, `README.md` e `PROGRESSO_5H.json` (`concluido: true`) com encerramento automático da rotina de 30 minutos e balanço completo das 15 rodadas (7h30).
