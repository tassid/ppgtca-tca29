# AviSense-OestePR — Sensores de Baixo Custo e IoT para Avicultura (PPGTCA / TCA29)

> **Projeto de Pesquisa Aplicada e Engenharia Instrumental**  
> **Disciplina:** TCA29 – Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental  
> **Programa:** PPGTCA – Programa de Pós-Graduação em Tecnologias Computacionais para o Agronegócio (UTFPR – Câmpus Medianeira)  
> **Aplicação:** Monitoramento IoT, Calibração Instrumental e Controle Automático de Baixo Custo para Aviários no Oeste do Paraná

---

## 1. Visão Geral

O **AviSense-OestePR** é um estudo técnico-científico completo e um protótipo de arquitetura aberta para **ambiência avícola de precisão com hardware de baixo custo**. Ele nasce da integração entre a computação aplicada, a instrumentação analítica e a realidade agroindustrial do **Oeste do Paraná** (um dos maiores polos de produção avícola do Brasil), tomando como referência principal a dissertação *Avi-Sense ViewFarm* (USP/FZEA, 2024) e outros 10 trabalhos acadêmicos brasileiros (dissertações, artigos e TCCs da UTFPR, UNESP, USP, UFSC, IFMG, UFMT e SciELO).

O diferencial deste projeto frente a protótipos genéricos é unir, de forma documentada e replicável:
1. **Sensores de baixo custo** devidamente catalogados (princípio físico, faixa, precisão, resolução ADC, custo e limitações);
2. **Circuitos elétricos desenhados** (diagramas vetoriais SVG pino a pino, condicionamento de sinal, proteção e acionamento de atuadores);
3. **Metodologia de calibração e compensação instrumental** (curvas de calibração, regressão linear, $R^2$, compensação de temperatura/umidade e validação em campo);
4. **Controle automático em malha fechada + TinyML** (ventilação mínima, exaustão gradual PWM, nebulização, fotoperíodo por semana de vida e classificador neural 4–8–3 embarcado);
5. **Monitoramento IoT, infraestrutura MQTT/Node-RED e Dashboard Web interativo** (`docs/index.html`) com telemetria em tempo real, cálculo do ITU, simulação de 42 dias e alertas;
6. **Estudo de implantação no Oeste do Paraná e engenharia de campo** (municípios prioritários, clima Cfa, cooperativas, planta baixa de galpão 100 m × 12 m, enclosure IP65 e viabilidade financeira).

---

## 2. Arquitetura em 5 Camadas

```mermaid
flowchart LR
    S["1. Sensoriamento (BME280, MQ-135/137, MH-Z19B, BH1750, HX711, HC-SR04, YF-S201)"] --> C["2. Processamento e Controle (ESP32: ADC/I2C, Filtro, Compensação T/UR, TinyML, Histerese/PWM)"]
    C --> A["3. Atuadores de Galpão (Relés, Ventilação Mínima, Exaustores PWM, Nebulização, Luz)"]
    C --> N["4. Comunicação Rural (ESP-NOW / Wi-Fi / LoRa / MQTT)"]
    N --> D["5. Nuvem, Análise e Dashboard IoT (ThingSpeak / Node-RED / Dashboard Web + Calibração Python)"]
```

---

## 3. Estrutura do Repositório

| Diretório / Arquivo | Descrição |
| :--- | :--- |
| [`docs/01-arquitetura-e-escopo.md`](docs/01-arquitetura-e-escopo.md) | Escopo completo, alinhamento com o PPGTCA/TCA29, arquitetura em 5 camadas e 11 referências catalogadas |
| [`docs/02-catalogo-sensores.md`](docs/02-catalogo-sensores.md) | Catálogo técnico detalhado de 10 famílias de sensores de baixo custo, princípios físicos, limites, posicionamento no galpão e matriz comparativa |
| [`docs/03-circuitos-e-implementacao.md`](docs/03-circuitos-e-implementacao.md) | Guia de engenharia elétrica pino a pino, condicionamento $5\text{ V}\to 3{,}3\text{ V}$, proteção EMI/Snubber/Flyback, isolamento `JD-VCC` e roteiro de montagem |
| [`circuitos/`](circuitos/) | Esquemas elétricos vetoriais em SVG: nó de ambiência, módulo de atuadores (relés + MOSFET PWM/VFD), nó silo/água/balança, topologia rural `ESP-NOW`/`LoRa 915 MHz` e *(Ciclo 14)* planta baixa do galpão 100 m × 12 m |
| [`docs/04-custos-bom-viabilidade.md`](docs/04-custos-bom-viabilidade.md) | Levantamento de custos (BOM em 3 níveis), OPEX/TCO por ave, comparativo com controladores comerciais e análise VPL/TIR/*payback* (base Embrapa CIAS PR) |
| [`dados/bom_custos.csv`](dados/bom_custos.csv) | Planilha estruturada com 51 itens cotados no mercado brasileiro (mínimo, médio e máximo) nos 3 níveis de implantação |
| [`docs/05-metodologia-calibracao-validacao.md`](docs/05-metodologia-calibracao-validacao.md) | Metodologia completa de calibração (ASTM E104, MQO linear/multivariado, compensação $T$/$UR$ no `MQ-135`, $v_{\text{som}}(T)$ no `HC-SR04`, gravimetria e protocolo AC vs. ANC) |
| [`calibracao/`](calibracao/) | Pipeline Python sem dependências externas ([`calibracao_sensores.py`](calibracao/calibracao_sensores.py)), CSV de bancada sintético rotulado, relatório JSON e **4 gráficos SVG** em `calibracao/graficos/` |
| [`docs/06-regioes-oeste-parana.md`](docs/06-regioes-oeste-parana.md) | Estudo territorial, climático (Köppen *Cfa*) e cooperativo (Lar, C.Vale, Copacol, Frimesa, Coopavel, Copagril, BRF) dos 11 municípios prioritários do Oeste do PR + matriz multicritério em 3 ondas |
| [`docs/img/mapa-oeste-parana-avicultura.svg`](docs/img/mapa-oeste-parana-avicultura.svg) | Mapa esquemático vetorial georreferenciado da Mesorregião Oeste Paranaense (50 municípios, 3 microrregiões, BR-277/BR-163 e ondas piloto a partir da UTFPR Medianeira) |
| [`firmware/avisense_oestepr/`](firmware/avisense_oestepr/) | Firmware ESP32 completo ([`avisense_oestepr.ino`](firmware/avisense_oestepr/avisense_oestepr.ino) + [`config_setpoints.h`](firmware/avisense_oestepr/config_setpoints.h)): calibração/compensação $T$/$UR$, ITU, máquina de estados (semanas 1–6), PWM 25 kHz, *fail-safe*, JSON/MQTT/ESP-NOW e *(Ciclo 11)* header TinyML |
| [`firmware/wokwi/`](firmware/wokwi/) | Projeto pronto para simulação online no Wokwi ([`diagram.json`](firmware/wokwi/diagram.json) e [`README.md`](firmware/wokwi/README.md)) com roteiro de 6 ensaios interativos |
| [`docs/index.html`](docs/index.html) (+ [`styles.css`](docs/styles.css), [`app.js`](docs/app.js)) | **Dashboard IoT Avícola Interativo (v1.0 — zero CDN):** telemetria 24h simulada (semanas 1–6 e clima *Cfa* Oeste PR), 9 KPIs, gráficos SVG nativos, injetor de falhas/onda de calor, controle de atuadores, calculadoras de calibração/payback e galerias SVG (circuitos, calibração e mapa Oeste PR; evoluído para v2.0 no Ciclo 15) |
| [`docs/09-analise-critica-limitacoes.md`](docs/09-analise-critica-limitacoes.md) | Análise crítica comparativa das 11 obras, limitações analíticas/eletrônicas, **Matriz FMEA** de 16 modos de falha (RPN antes/depois), plano de manutenção no vazio sanitário e segurança cibernética IoT/*fail-safe* |
| `docs/apresentacao-tca29.md` | *(Ciclos 10 e 15)* Roteiro completo da apresentação para a disciplina TCA29 |
| `tinyml/` / `docs/11-tinyml-classificacao-embarcada.md` | *(Ciclo 11)* Pipeline TinyML MLP 4–8–3, matriz de confusão SVG e pesos C++ para ESP32 |
| `simulacao/` / `docs/12-simulacao-lote-42-dias.md` | *(Ciclo 12)* Simulador de lote completo (42 dias) comparando AC vs. ANC + consumo elétrico/hídrico |
| `iot/` / `docs/13-infraestrutura-iot-mqtt-nodered.md` | *(Ciclo 13)* Stack Docker (Mosquitto MQTT + Node-RED), fluxo JSON, contrato de telemetria e simulador de nós |
| `docs/14-instalacao-campo-enclosure-posicionamento.md` | *(Ciclo 14)* Engenharia mecânica/elétrica de campo (IP65, filtro PTFE, DPS, vazio sanitário e planta baixa 100 m × 12 m) |
| `docs/15-artigo-tecnico-ppgtca.md` | *(Ciclo 15)* Artigo técnico-científico consolidado em formato acadêmico PPGTCA/ABNT |
| [`ROADMAP_5H.md`](ROADMAP_5H.md) / [`PROGRESSO_5H.json`](PROGRESSO_5H.json) | Controle dos 15 ciclos de execução (7h30 totais, 30 min por ciclo) |

---

## 4. Acompanhamento da Execução Contínua (7h30 — 15 Ciclos de 30 min)

### Fase 1 — Núcleo Técnico (Ciclos 01 a 10)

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
| **10** | Consolidação Fase 1 e Roteiro da Apresentação TCA29 | Pendente | — |

### Fase 2 — 5 Rodadas Extras de Aprofundamento (Ciclos 11 a 15)

| Ciclo | Módulo / Entregável | Status | Pull Request |
| :---: | :--- | :---: | :---: |
| **11** | TinyML Embarcado e Classificação de Conforto Ambiental (MLP 4–8–3 Python + C++) | Pendente | — |
| **12** | Simulação Dinâmica de Lote Completo (42 Dias) — AC vs. ANC e Energia/Água | Pendente | — |
| **13** | Infraestrutura IoT Pronta para Implantação (MQTT, Node-RED, Schema e Simulador) | Pendente | — |
| **14** | Projeto de Campo: Enclosure IP65, Proteção de Sensores e Planta Baixa 100 m × 12 m | Pendente | — |
| **15** | Dashboard IoT v2.0, Artigo Técnico-Científico PPGTCA (ABNT) e Encerramento Final | Pendente | — |

---

## 5. Como Visualizar o Dashboard IoT

1. **Localmente:** abra `docs/index.html` diretamente no navegador (não requer servidor ou build externo).
2. **Via GitHub Pages:** nas configurações do repositório (`Settings → Pages`), selecione a branch `main` e a pasta `/docs` para publicar automaticamente em `https://tassid.github.io/ppgtca-tca29/`.
