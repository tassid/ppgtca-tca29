# Roadmap de Execução — 5 Horas (10 Ciclos de 30 Minutos)

Cada ciclo executa a entrega de um módulo completo, abre uma branch `ciclo-XX-...`, cria um Pull Request detalhado, realiza o merge na branch `main`, atualiza `PROGRESSO_5H.json` e `README.md`, e entrega um resumo estruturado de progresso.

---

## Ciclo 01 (0h00 – 0h30) — Fundação, Arquitetura e Base do Dashboard
- **Branch:** `ciclo-01-fundacao-arquitetura`
- **Entregas:**
  - `README.md` com visão geral, arquitetura Mermaid e tabela de ciclos.
  - `ROADMAP_5H.md` e `PROGRESSO_5H.json`.
  - `docs/01-arquitetura-e-escopo.md` com fundamentação PPGTCA/TCA29, requisitos e catálogo das 11 referências verificadas.
  - `docs/index.html` (v0.1 — estrutura inicial do dashboard IoT).

## Ciclo 02 (0h30 – 1h00) — Catálogo Técnico Completo de Sensores de Baixo Custo
- **Branch:** `ciclo-02-catalogo-sensores`
- **Entregas:**
  - `docs/02-catalogo-sensores.md` catalogando detalhadamente **10 famílias de sensores** aplicados à avicultura: BME280, DHT22 vs. DHT11, DS18B20, MQ-135, MQ-137, MH-Z19B/SCD40, BH1750 vs. LDR, HX711 + célula de carga, HC-SR04 (silo/ração) e YF-S201 (fluxo de água).
  - Para cada sensor: nome, modelo, princípio físico, interface (I2C/1-Wire/ADC/UART), faixa de medição, precisão, resolução, alimentação, aplicação no aviário, limitações críticas e referências acadêmicas.
  - Atualização do `README.md` e `PROGRESSO_5H.json`.

## Ciclo 03 (1h00 – 1h30) — Circuitos Elétricos Desenhados (SVG) e Pinagem
- **Branch:** `ciclo-03-circuitos-esquemas-svg`
- **Entregas:**
  - `docs/03-circuitos-e-implementacao.md` com guia passo a passo de montagem, tabelas completas de pinagem, condicionamento de sinal (divisor de tensão 5V→3.3V no MQ-135, pull-ups I2C/1-Wire, capacitores de desacoplamento, proteção contra transientes/EMI).
  - **4 esquemas elétricos vetoriais desenhados em SVG** (nítidos e incorporados na documentação e no dashboard):
    1. `circuitos/01-no-sensor-esp32-ambiencia.svg` (ESP32 + BME280 + MQ-135 + BH1750 + divisor resistivo + alimentação)
    2. `circuitos/02-modulo-atuadores-rele-pwm.svg` (ESP32 + optoacopladores/relé 4ch + driver MOSFET PWM ventilação + proteção flyback)
    3. `circuitos/03-no-racao-agua-ultrassom-fluxo.svg` (ESP32 + HC-SR04 + YF-S201 + HX711 célula de carga)
    4. `circuitos/04-topologia-rede-rural-lora-espnow.svg` (múltiplos nós no galpão → ESP-NOW/LoRa → gateway → nuvem/dashboard)

## Ciclo 04 (1h30 – 2h00) — Levantamento de Custos (BOM) e Viabilidade Econômica
- **Branch:** `ciclo-04-custos-bom-viabilidade`
- **Entregas:**
  - `docs/04-custos-bom-viabilidade.md` + `dados/bom_custos.csv` com preços pesquisados no mercado brasileiro em 3 configurações:
    - **Nível 1 (Didático TCA29):** bancada de baixo custo para demonstração e calibração.
    - **Nível 2 (Nó Avícola Piloto):** 1 nó completo com proteção IP65, relé/PWM e Wi-Fi.
    - **Nível 3 (Galpão Comercial 100 m):** 4 nós sensores distribuídos + gateway LoRa/Wi-Fi + nobreak básico.
  - Comparativo de custo com controladores comerciais de aviários, estimativa de retorno financeiro (evitando mortalidade por estresse térmico e melhoria de conversão alimentar) e lista de fornecedores/especificações.

## Ciclo 05 (2h00 – 2h30) — Metodologia de Calibração, Compensação e Validação
- **Branch:** `ciclo-05-calibracao-validacao`
- **Entregas:**
  - `docs/05-metodologia-calibracao-validacao.md` detalhando os procedimentos analíticos: curva de calibração com regressão linear ($y = ax + b$), coeficiente $R^2$, barra de erro (desvio-padrão em triplicata), compensação de temperatura/umidade para o MQ-135, método gravimétrico/referência e protocolo de validação em campo AC vs. ANC.
  - `calibracao/calibracao_sensores.py` — script Python funcional e testado que processa dados de bancada, ajusta curvas de calibração para BME280, MQ-135 (com compensação T/UR) e HC-SR04 (com compensação térmica da velocidade do som, conforme slide 30 de TCA29) e gera gráficos SVG/PNG e relatórios JSON.
  - `calibracao/dados_bancada_exemplo.csv` (explicitamente rotulado como dados sintéticos de exemplo para validação do pipeline) + gráficos gerados em `calibracao/graficos/`.

## Ciclo 06 (2h30 – 3h00) — Estudo de Implantação no Oeste do Paraná
- **Branch:** `ciclo-06-regioes-oeste-parana`
- **Entregas:**
  - `docs/06-regioes-oeste-parana.md` com dados reais (IBGE / SEAB-PR / DERAL / ABPA) sobre a avicultura no Oeste do Paraná.
  - Análise detalhada dos **municípios e microrregiões prioritárias** (Medianeira, Cascavel, Toledo, Palotina, Marechal Cândido Rondon, Assis Chateaubriand, Matelândia, São Miguel do Iguaçu, Santa Helena, Céu Azul e Nova Aurora).
  - Caracterização climática (Köppen Cfa — verões quentes e úmidos exigindo resfriamento evaporativo/nebulização e invernos frios exigindo ventilação mínima contra acúmulo de $\text{NH}_3$/$\text{CO}_2$).
  - Mapeamento do ecossistema cooperativo (Lar, C.Vale, Copacol, Frimesa), perfil dos galpões (convencional, túnel e Dark House) e matriz de priorização de implantação piloto.
  - Mapa esquemático vetorial SVG (`docs/img/mapa-oeste-parana-avicultura.svg`) das zonas prioritárias.

## Ciclo 07 (3h00 – 3h30) — Firmware ESP32, Controle Automático e Simulação Wokwi
- **Branch:** `ciclo-07-firmware-esp32-controle`
- **Entregas:**
  - `firmware/avisense_oestepr/avisense_oestepr.ino` — firmware C++/Arduino completo, modular e bem comentado para ESP32: leitura BME280 (I2C), MQ-135 (ADC com média móvel e compensação T/UR), BH1750 (I2C), HC-SR04 (com compensação térmica), cálculo de ITU, máquina de estados de controle por semana de vida (1ª a 6ª semana), controle por histerese + PWM e payload JSON via MQTT/ThingSpeak/ESP-NOW.
  - `firmware/avisense_oestepr/config_setpoints.h` — tabela de *set-points* zootécnicos por idade do lote.
  - `firmware/wokwi/diagram.json` e `firmware/wokwi/README.md` — configuração pronta para simulação no Wokwi.

## Ciclo 08 (3h30 – 4h00) — Dashboard IoT Completo (`docs/index.html`)
- **Branch:** `ciclo-08-dashboard-iot-completo`
- **Entregas:**
  - Evolução completa de `docs/index.html` (+ `docs/app.js` e `docs/styles.css`) transformando a página em um **Dashboard IoT Avícola completo e interativo**:
    - Telemetria em tempo real (simulação física realista de 24h + seletor de semana do lote 1–6 e estação Verão/Inverno Oeste PR);
    - Cards KPI de todos os sensores (Temperatura, UR, ITU, $\text{NH}_3$, $\text{CO}_2$, Luminosidade, Nível de Silo, Fluxo de Água);
    - Gráficos interativos de séries temporais (SVG/Canvas nativo sem depender de CDN instável);
    - Painel de controle automático (status em tempo real de Ventilação Mínima, Exaustores PWM %, Nebulização, Iluminação e Aquecimento + injeção manual de falhas/ondas de calor para demonstração em aula);
    - Abas integradas para visualizar os **Circuitos SVG**, **Curvas de Calibração**, **Tabela BOM de Custos** e **Mapa do Oeste do Paraná**.

## Ciclo 09 (4h00 – 4h30) — Análise Crítica, Limitações, FMEA e Manutenção
- **Branch:** `ciclo-09-analise-critica-fmea`
- **Entregas:**
  - `docs/09-analise-critica-limitacoes.md`:
    - Comparativo crítico aprofundado entre os 11 trabalhos acadêmicos catalogados e o **AviSense-OestePR**;
    - Matriz **FMEA** (Modos de Falha e Efeitos) para ambiente avícola real (amônia/envenenamento químico do MQ-135, poeira de cama de frango obstruindo filtros do BME280, oxidação de relés, atenuação de RF em telhados metálicos, quedas de energia rural, deriva sem recalibração);
    - Cronograma de manutenção preventiva e calibração em granja;
    - Boas práticas de segurança IoT e resiliência offline (fail-safe).

## Ciclo 10 (4h30 – 5h00) — Consolidação Final, Roteiro da Apresentação TCA29 e Encerramento
- **Branch:** `ciclo-10-consolidacao-apresentacao`
- **Entregas:**
  - `docs/apresentacao-tca29.md` — roteiro completo de apresentação (15–20 slides estruturados com falas sugeridas, destaques técnicos de sensores/calibração, demonstração ao vivo do dashboard e respostas a perguntas prováveis da banca/professores).
  - Revisão final do `README.md`, verificação de todos os links internos, SVGs, CSVs e Dashboard IoT.
  - Atualização final de `PROGRESSO_5H.json` (`concluido: true`) e encerramento automático da rotina de 30 minutos com relatório consolidado das 5 horas.
