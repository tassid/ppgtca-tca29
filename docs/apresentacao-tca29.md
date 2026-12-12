# Roteiro de Apresentação — Disciplina TCA29 (PPGTCA / UTFPR Medianeira)

> **Projeto:** **AviSense-OestePR** — Sensores de Baixo Custo, Calibração Instrumental, TinyML e Controle Automático IoT para Ambiência Avícola no Oeste do Paraná  
> **Disciplina:** TCA29 — Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental  
> **Programa:** PPGTCA — Programa de Pós-Graduação em Tecnologias Computacionais para o Agronegócio (UTFPR — Câmpus Medianeira)  
> **Marco do Projeto:** **Consolidação Definitiva — Fases 1 e 2 Concluídas (15/15 Ciclos • 7h30 • 100%)**  
> **Tempo-Alvo:** **25 minutos** de exposição (incluindo 4,5 min de demonstração ao vivo do **Dashboard IoT v2.0**) + **10 minutos** de arguição da banca *(ver guia de adaptação para 15 minutos na Seção 5)*

---

## 1. Estrutura Geral e Cronograma dos 20 Slides

| Bloco Narrativo | Slides | Duração | Foco Acadêmico (TCA29 / PPGTCA) |
| :--- | :---: | :---: | :--- |
| **A. Contextualização & Estado da Arte** | Slides 01–03 | 3,0 min | Peso avícola do Oeste PR, gargalo metrológico e síntese das 11 obras |
| **B. Arquitetura, Sensores & Engenharia de Campo** | Slides 04–07 | 5,0 min | 5 camadas, 10 famílias de sensores, EMI/`JD-VCC`, planta baixa `100 m × 12 m` e IP65/ePTFE |
| **C. Calibração & Validação Metrológica** | Slides 08–09 | 3,0 min | ASTM E104, MQO linear/multivariado, compensação $T$/$UR$ (`MQ-135`) e $v_{\text{som}}(T)$ (`HC-SR04`) |
| **D. Firmware, TinyML, Simulação 42d & Edge IoT** | Slides 10–13 | 5,5 min | Malha fechada ESP32, **TinyML MLP 4–8–3**, **Simulação 42d AC vs. ANC** e **Docker Mosquitto + Node-RED** |
| **E. Demonstração ao Vivo (Dashboard IoT v2.0)** | Slides 14–15 | 4,5 min | Visão das 8 abas zero-CDN + roteiro cronometrado (TinyML, 42d, Planta 100 m e Calibração) |
| **F. Viabilidade, Oeste PR, FMEA & Fechamento** | Slides 16–20 | 4,0 min | BOM 3 níveis, TCO/payback, 3 ondas, limitações/FMEA (`227,1 → 32,2`), Artigo ABNT e Onda 1 |
| **Total da Exposição** | **20 slides** | **25 min** | **+ 10 min reservados para arguição (14 perguntas preparadas na Seção 4)** |

---

## 2. Roteiro Detalhado Slide a Slide (20 Slides)

### Slide 01 — Capa e Identificação do Trabalho *(0,5 min)*
- **Visual sugerido:** Capa escura industrial alinhada ao [`docs/index.html`](index.html), logotipo UTFPR/PPGTCA, subtítulo TCA29 e QR Code para `https://github.com/tassid/ppgtca-tca29`.
- **Conteúdo do slide:**
  - **AviSense-OestePR:** Arquitetura Aberta de Sensoriamento de Baixo Custo, Calibração Instrumental, TinyML e Controle Automático IoT para Aviários no Oeste do Paraná
  - Disciplina: **TCA29** — Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental
  - Programa: **PPGTCA** — UTFPR Câmpus Medianeira • Artigo consolidado: [`docs/15-artigo-tecnico-ppgtca.md`](15-artigo-tecnico-ppgtca.md)
- **Fala sugerida:**
  > *"Boa noite/bom dia, professores e colegas. Apresento o **AviSense-OestePR**, projeto completo de engenharia instrumental, computação embarcada e IoT desenvolvido para a disciplina TCA29 no PPGTCA da UTFPR Medianeira. Ao longo de 15 ciclos integrados, projetamos, calibramos, simulamos e criticamos uma arquitetura aberta para ambiência avícola de baixo custo sob medida para o clima e as cooperativas do Oeste do Paraná."*

---

### Slide 02 — O Problema Real na Avicultura e a Relevância do Oeste do Paraná *(1,5 min)*
- **Visual sugerido:** Indicadores oficiais **ABPA / SEAB-PR / IBGE** ([`docs/06-regioes-oeste-parana.md`](06-regioes-oeste-parana.md)) + tabela de variáveis críticas de 42 dias ([`docs/01-arquitetura-e-escopo.md`](01-arquitetura-e-escopo.md)).
- **Conteúdo do slide:**
  - **Peso econômico:** Brasil produz **15,29 mi t/ano** (ABPA 2025); Paraná lidera com **~5,0 mi t/ano** (~34,4% abates, >41% exportações) e **VBP de frango de corte ~R$ 31,8 bi** — o **Oeste PR concentra ~34%** em 50 municípios.
  - **Vulnerabilidade biológica:** galpões de ~15.600–19.500 aves em ciclos de 42 dias; $T_{\text{alvo}}$ cai de $32\,^\circ\text{C} \to 20{,}5\,^\circ\text{C}$; desvios térmicos ou gases ($\text{NH}_3 \ge 20\text{ ppm}$, $\text{CO}_2 \ge 3.000\text{ ppm}$) degradam conversão alimentar e causam mortalidade aguda em minutos.
  - **Lacuna de mercado:** controladores *Dark House* fechados custam **R$ 15 mil a R$ 40 mil+**, deixando galpões convencionais e túneis antigos sem medição multiponto de gases, silo ou água.
- **Fala sugerida:**
  > *"A UTFPR Medianeira está no epicentro da avicultura brasileira. Um terço do VBP de frango do Paraná está nos 50 municípios do Oeste. Dentro de um galpão com quase 20 mil aves, no verão úmido uma parada de exaustão gera mortalidade em massa em menos de 40 minutos; no inverno frio, fechar cortinas acumula amônia e CO₂ tóxicos. Nosso desafio em TCA29 foi provar até onde sensores de baixo custo chegam quando combinados a rigor metrológico e engenharia de campo séria."*

---

### Slide 03 — Estado da Arte: Síntese Crítica das 11 Obras Brasileiras *(1,0 min)*
- **Visual sugerido:** Matriz de capacidades das 11 obras verificadas ([`docs/09-analise-critica-limitacoes.md`](09-analise-critica-limitacoes.md) e Tabela 1 de [`docs/15-artigo-tecnico-ppgtca.md`](15-artigo-tecnico-ppgtca.md)).
- **Conteúdo do slide:**
  - **11 obras verificadas** (USP/FZEA, UNESP/FCA, **3 TCCs da UTFPR**, UFSC, IFMG, UFMT e SciELO/Agriambi).
  - **Referência âncora:** *Avi-Sense ViewFarm* (Trujillo, USP/FZEA, 2024) — `BME280` + `MQ-135` calibrado + `ESP-NOW` + TinyML (92%) + PWM + Node-RED + protocolo **AC vs. ANC**.
  - **Lacunas superadas pelo *AviSense-OestePR*:** compensação multivariada formal $T$/$UR$, par dedicado `MQ-137` + `MH-Z19B` (`ABC OFF`), isolação galvânica `JD-VCC` + DPS Classe II, proteção IP65/ePTFE para vazio sanitário e enlace `LoRa 915 MHz`.
- **Fala sugerida:**
  > *"Revisamos 11 trabalhos acadêmicos brasileiros verificados — incluindo o Avi-Sense ViewFarm da USP como referência principal e três TCCs recentes da própria UTFPR. Cada obra resolvia muito bem uma peça do quebra-cabeça, mas faltava integrar compensação metrológica de gases, proteção contra EMI de motores trifásicos, sobrevivência à lavagem de campo e autonomia offline em uma única arquitetura aberta."*

---

### Slide 04 — Arquitetura em 5 Camadas e Princípio *Safety-First* *(1,0 min)*
- **Visual sugerido:** Diagrama das 5 camadas ([`README.md`](../README.md)) + requisitos RF01–RNF02.
- **Conteúdo do slide:**
  1. **Sensoriamento e Condicionamento:** 10 famílias de transdutores distribuídas em 4 nós ao longo do galpão (`100 m × 12 m`).
  2. **Processamento Embarcado (`ESP32`):** filtragem digital, curvas calibradas, ITU, máquina de estados (1ª–6ª semana) e **TinyML MLP 4–8–3**.
  3. **Atuação & *Fail-Safe*:** 4 relés isolados (`JD-VCC`), PWM 25 kHz (`0–10 V` VFD), termostato bimetálico $38\,^\circ\text{C}$ em série e chaves `M/0/A`.
  4. **Comunicação Rural Híbrida:** `ESP-NOW` intra-galpão ($\le 42\text{ m}$) + `LoRa 915 MHz (AU915)` Galpão → Sede + `MicroSD`/`RTC`.
  5. **Borda, Analítica & Dashboard:** Docker (`Mosquitto + Node-RED`), JSON Schema, pipelines Python e **Dashboard IoT v2.0 zero-CDN**.
- **Fala sugerida:**
  > *"Estruturamos cinco camadas sob uma regra inegociável: soberania local de controle. O nó controlador do galpão nunca depende da internet rural nem da nuvem para manter as aves vivas."*

---

### Slide 05 — Catálogo Instrumental: 10 Famílias de Sensores de Baixo Custo *(1,25 min)*
- **Visual sugerido:** Tabela comparativa enxuta de [`docs/02-catalogo-sensores.md`](02-catalogo-sensores.md).
- **Conteúdo do slide:**
  - **`BME280`** (I2C, MEMS, *Forced Mode*, `chip_id == 0x60` contra `BMP280` falso) → substitui `DHT11`;
  - **`DS18B20` IP68** (1-Wire, 12 bits) → cama, silo e opção de globo negro;
  - **`MQ-135` / `MQ-137`** (MOX $\text{SnO}_2$, $R_L = 20\text{–}47\text{ k}\Omega$, *burn-in* 48 h) → amônia ($\text{NH}_3$) compensada por $T$/$UR$;
  - **`MH-Z19B`** (espectroscopia **NDIR** $4{,}26\,\mu\text{m}$, UART2, **`ABC OFF`** obrigatório no inverno) → $\text{CO}_2$ sem sensibilidade cruzada;
  - **`BH1750`** (I2C, lux direto) + manejo (**`JSN-SR04T` IP66** silo, **`YF-S201`** + Filtro Y água, **`HX711`** 24 bits balança).
- **Fala sugerida:**
  > *"Em TCA29, selecionar sensor é dominar princípio físico e modo de falha: trocamos o DHT11 pelo BME280 em Forced Mode com verificação de chip ID 0x60, corrigimos o resistor de carga dos sensores MOX e dedicamos um sensor óptico NDIR MH-Z19B para CO₂ com o algoritmo ABC desligado para não distorcer a leitura no inverno."*

---

### Slide 06 — Engenharia Elétrica: Condicionamento de Sinal e Proteção EMI/DPS *(1,25 min)*
- **Visual sugerido:** [`circuitos/01-no-sensor-esp32-ambiencia.svg`](../circuitos/01-no-sensor-esp32-ambiencia.svg) + [`circuitos/02-modulo-atuadores-rele-pwm.svg`](../circuitos/02-modulo-atuadores-rele-pwm.svg).
- **Conteúdo do slide:**
  - **Condicionamento $5\text{ V} \to 3{,}3\text{ V}$:** divisor `10 kΩ / 15 kΩ` ($k = 0{,}60$) + filtro `100 nF` em **`ADC1` (`GPIO34`)** (evita conflito de `ADC2` com Wi-Fi); divisor rápido `2,2 kΩ / 3,3 kΩ` no `ECHO` e `YF-S201`; pull-ups `4,7 kΩ` em I2C e 1-Wire.
  - **Isolação galvânica verdadeira:** remoção do **jumper `JD-VCC`** com segunda fonte $5\text{ V}$ isolada + Snubbers RC (`100 Ω + 100 nF X2`) e MOV `275 V` nos contatores.
  - **Proteção rural 3 estágios (ABNT NBR 5410/5419):** **2× DPS Classe II (`275 V / 20 kA`)** no quadro, fonte local `5 V 2 A` em cada nó (elimina queda de `1,31 V` de cabo longo), PTC `1,5 A` + TVS `SMBJ5.0A`, termostato $38\,^\circ\text{C}$ em série e chave `M/0/A`.
- **Fala sugerida:**
  > *"Nos quatro circuitos desenhados pino a pino, resolvemos o que costuma derrubar protótipos em campo: isolamos as bobinas dos relés removendo o jumper JD-VCC, suprimimos ruído de contatores com snubbers e MOVs, especificamos DPS Classe II contra raios e alimentamos cada nó com fonte local para evitar reset por queda de tensão ao longo de 100 metros."*

---

### Slide 07 — Projeto de Campo: Planta Baixa (`100 m × 12 m`), IP65/ePTFE e RF *(1,5 min)*
- **Visual sugerido:** Planta baixa em escala [`circuitos/05-planta-baixa-posicionamento-galpao.svg`](../circuitos/05-planta-baixa-posicionamento-galpao.svg) (Ciclo 14).
- **Conteúdo do slide:**
  - **4 nós longitudinais ao nível das aves ($z = 0{,}40\text{ m}$):** `NO-01` (`12 m`, placas evaporativas), `NO-02` (`33 m`, pinteiro), `NO-03` (`67 m`, `MQ-137` + `MH-Z19B` + balança `HX711`), `NO-04` (`92 m`, exaustão + quadro de atuadores externo em `103 m`).
  - **Propagação RF (Nunes et al., SciELO 2011):** Gateway no **centro geométrico ($x = 50\text{ m}$)** limita `ESP-NOW` a $\le 42\text{ m}$ (*fade margin* estimado `+23,3 dB`), enquanto a antena **`LoRa 915 MHz AU915`** ($5\text{ dBi}$, $h = 5{,}8\text{ m}$ acima da cumeeira) atinge a sede a $2\text{ km}$ (*fade margin* `+34,3 dB`).
  - **Invólucro IP65 (IEC 60529) & Vazio Sanitário:** O-ring EPDM (**proibição absoluta de silicone/siloxanos**), **membrana hidrofóbica ePTFE** no `BME280` com barreira térmica $\ge 5\text{ cm}$ frente ao `MQ`, *conformal coating*, prensa-cabos `PG9` inferiores com *drip loop* e **içamento ao forro ($z \ge 2{,}6\text{ m}$) + tampa estanque** antes da lavagem de `80–150 bar` + checklist de **20 itens de comissionamento**.
- **Fala sugerida:**
  > *"Esta planta baixa em escala mostra a engenharia real de campo em um galpão de 100 por 12 metros: sensores descem por roldana até 40 cm da cama onde as aves respiram e sobem ao forro com tampa estanque na lavagem de alta pressão do vazio sanitário — porque IP65 sozinho não suporta 150 bar. Também proibimos silicone acético porque siloxanos envenenam permanentemente o MQ-135/137."*

---

### Slide 08 — Metodologia de Calibração Instrumental e Pipeline Python *(1,25 min)*
- **Visual sugerido:** Fluxo ASTM E104 + gráfico [`calibracao/graficos/01-calibracao-bme280-temp-ur.svg`](../calibracao/graficos/01-calibracao-bme280-temp-ur.svg).
- **Conteúdo do slide:**
  - **Padrões rastreáveis:** soluções salinas saturadas **ASTM E104** ($\text{MgCl}_2$ `32,8%`, $\text{NaCl}$ `75,3%`, $\text{K}_2\text{SO}_4$ `97,3%`), câmara de gás $\text{NH}_3$ sob variações $T$/$UR$, gravimetria (`YF-S201`) e massas padrão (`HX711`).
  - **Pipeline `calibracao/calibracao_sensores.py` (Python puro, zero libs externas):** ajusta MQO linear e multivariado, calcula $R^2$, RMSE, MAE e MAPE, desenha 4 gráficos SVG e exporta equações direto para o firmware.
  - **Transparência:** validado sobre **dataset sintético de bancada** explicitamente rotulado (`dados_bancada_exemplo.csv`), pronto para receber os ensaios físicos da UTFPR Medianeira na Onda 1.
- **Fala sugerida:**
  > *"No coração de TCA29, estruturamos protocolos rastreáveis — incluindo pontos fixos de sais saturados ASTM E104 — e um pipeline reproduzível em Python puro. Deixamos transparente desde o início que os números a seguir validam o pipeline sobre dados sintéticos de bancada antes da coleta física."*

---

### Slide 09 — Resultados do Pipeline de Compensação Metrológica *(1,75 min)*
- **Visual sugerido:** [`calibracao/graficos/02-calibracao-mq135-compensacao-tur.svg`](../calibracao/graficos/02-calibracao-mq135-compensacao-tur.svg) + [`03-calibracao-hcsr04-compensacao-termica.svg`](../calibracao/graficos/03-calibracao-hcsr04-compensacao-termica.svg) + tabela consolidada.
- **Conteúdo do slide *(bancada sintética — Ciclo 05)*:**

| Sensor / Grandeza | Antes ($R^2$ / RMSE) | Depois ($R^2$ / RMSE) | Redução RMSE | Modelo Embarcado no Firmware |
| :--- | :---: | :---: | :---: | :--- |
| **`BME280` — Temperatura** | `0,9943` / `0,88 °C` | **`0,9997` / `0,19 °C`** | **−78,0%** | $T_{\text{cal}} = 0{,}98748\,T - 0{,}4837$ |
| **`BME280` — Umidade** | `0,9767` / `3,38 %` | **`0,9998` / `0,35 %`** | **−89,7%** | $UR_{\text{cal}} = 1{,}03755\,UR + 0{,}9953$ |
| **`MQ-135` — $\text{NH}_3$ (Comp. $T$/$UR$)** | `0,6292` / `10,08 ppm` | **`0,9859` / `1,97 ppm`** | **−80,5%** | $k_{T/UR} = e^{-0{,}01409\Delta T - 0{,}00684\Delta UR}$ |
| **`HC-SR04` — Silo ($v_{\text{som}}(T)$)** | `0,9974` / `3,71 cm` | **`0,99997` / `0,41 cm`** | **−88,9%** | $v = 331{,}3 + 0{,}606\,T$ + ajuste offset |
| **`YF-S201` — Vazão Água** | `0,9795` / `1,02 L/min` | **`0,9995` / `0,17 L/min`** | **−83,7%** | $Q = 0{,}14321\,f + 0{,}1449$ (`419 pls/L`) |
| **`HX711` — Balança** | — | **`0,999998` / `2,11 g`** | MAPE `0,15%` | $m = (\text{counts} - 638{,}9)/428{,}449$ |

- **Fala sugerida:**
  > *"Compensar interferentes transforma sensores de baixo custo: sem corrigir T e UR, o MQ-135 apresenta R² de 0,63 e erro médio de 36%; com a correção exponencial multivariada usando o BME280 local, o R² sobe para 0,986 e o RMSE cai 80,5%. No silo metálico a 45 °C, compensar a velocidade do som corta quase 89% do erro."*

---

### Slide 10 — Firmware ESP32, Controle Malha Fechada e Wokwi *(1,25 min)*
- **Visual sugerido:** Máquina de estados + tabela `SETPOINTS_SEMANA` (`config_setpoints.h`) + circuito Wokwi (`firmware/wokwi/README.md`).
- **Conteúdo do slide:**
  - **Curva zootécnica 1ª–6ª semana:** $T_{\text{alvo}}$ de `32,0 °C → 20,5 °C`; fotoperíodo `23h → 18h → 20h`; ventilação mínima `45 s → 180 s / 300 s`.
  - **Proteções embarcadas (`avisense_oestepr.ino`):** PWM `LEDC 25 kHz` (30%–100%), histerese (`0,8 °C`, `5% UR`, `3 ppm NH3`), anti-curto-ciclo (`15 s`), **nebulização pulsada bloqueada nas semanas 1–2 e em $UR \ge 80\%$**, *Watchdog* `15 s` e **`ESTADO_FAIL_SAFE`** após 3 leituras inválidas.
  - **Validação local:** compilado em C++17 com *mocks* determinísticos e pronto para 6 ensaios interativos no **Wokwi** (`AVISENSE_WOKWI_MODE 1`).
- **Fala sugerida:**
  > *"Traduzimos todo o manejo das seis semanas em firmware modular C++ para o ESP32, incluindo travas psicrométricas — como o bloqueio de nebulização acima de 80% de umidade — e entrada automática em modo Fail-Safe se o BME280 falhar."*

---

### Slide 11 — TinyML Embarcado: Classificador Neural `MLP 4–8–3` no ESP32 *(1,5 min)*
- **Visual sugerido:** Gráfico vetorial [`tinyml/graficos/matriz-confusao-tinyml.svg`](../tinyml/graficos/matriz-confusao-tinyml.svg) + esquema da arquitetura `4 → 8 (ReLU) → 3 (Softmax)`.
- **Conteúdo do slide *(dataset sintético `n=3.600`, divisão 80%/20% — Ciclo 11)*:**
  - **Engenharia de atributo invariante à idade:** $\mathbf{x} = [\Delta T = T - T_{\text{alvo}}(\text{sem}),\; UR,\; \text{NH}_3,\; \text{CO}_2]$ padronizado por *Z-score*.
  - **Resultados na validação (`n = 720`):** acurácia **`94,86%`** (`683/720`), **`Macro-F1 = 0,9487`**, **zero erros graves** (`Confortável ↔ Crítico`), consistência de **`94,17%–95,83%`** nas 6 semanas e **`94,86%`** mantidos em quantização `INT8` simulada.
  - **Pegada ultraleve (`firmware/avisense_oestepr/modelo_tinyml.h`):** apenas **67 parâmetros (`268 B` Flash)**, **56 MACs (`~12–25 µs` no ESP32)**, zero *heap* e paridade numérica Python ↔ C++ ↔ JS de **`4,72 × 10⁻⁷`**.
  - **Arquitetura híbrida:** o TinyML fornece alerta multivariado antecipatório, mas **nunca sobrepõe as travas determinísticas de segurança**.
- **Fala sugerida:**
  > *"Na Fase 2, embarcamos uma rede neural MLP 4–8–3 inspirada no Avi-Sense ViewFarm. Ao trocar a temperatura bruta pelo desvio térmico ΔT relativo à semana do lote, uma única rede de apenas 268 bytes classifica conforto com 94,86% de acurácia sintética nas 6 semanas, zero erros graves e execução abaixo de 25 microssegundos no ESP32 — sempre subordinada ao Fail-Safe determinístico."*

---

### Slide 12 — Simulação Dinâmica de Lote Completo (42 Dias): AC vs. ANC *(1,5 min)*
- **Visual sugerido:** Painel vetorial [`simulacao/graficos/comparativo-ac-vs-anc-42d.svg`](../simulacao/graficos/comparativo-ac-vs-anc-42d.svg) (Ciclo 12).
- **Conteúdo do slide *(simulação físico-zootécnica 15.600 aves, `dt = 5 min`, `SEED = 20260512`)*:**
  - **Conforto térmico (1.008 h):** AC ganha **+24,41 p.p.** no Verão (`57,7%` vs `33,3%`) e **+29,37 p.p.** no Inverno (**`97,9%`** vs `68,6%`), ambos com $p < 10^{-12}$.
  - **Qualidade do ar (Gases):** AC zera **100% das horas críticas** — no inverno elimina **`175 h` de $\text{NH}_3 \ge 20\text{ ppm}$** (pico `59,2 ppm` no ANC) e **`154 h` de $\text{CO}_2 \ge 3.000\text{ ppm}$** (pico `5.334 ppm`).
  - **Energia e água:** modulação **PWM/VFD** reduz em **−27,3% (Verão)** a **−60,0% (Inverno)** o consumo elétrico de ventilação vs. ON/OFF mesma vazão (**`R$ 4.836,76/ano`** em 6,28 lotes); economia direta AC vs. ANC (**`R$ 549,53/ano`**) já cobre 125% do OPEX; **−65% a −80,5%** de água de nebulização (`−193,6 m³` no verão).
  - **Honestidade termodinâmica:** expõe o limite de bulbo úmido na 5ª–6ª semana do verão *Cfa* (importância do *wind-chill*) e o *trade-off* de biomassa no inverno para renovar ar frio sem sufocar as aves.
- **Fala sugerida:**
  > *"Simulamos dois lotes inteiros de 42 dias no clima Cfa do Oeste PR. Os números deixam claro por que os sensores de gases se pagam no inverno — eliminando 175 horas de amônia tóxica — e por que o conversor PWM para inversor VFD de R$ 35 poupa quase R$ 5 mil por ano pela lei de afinidade dos ventiladores."*

---

### Slide 13 — Infraestrutura *Edge IoT* Pronta para Deploy (`MQTT + Node-RED`) *(1,25 min)*
- **Visual sugerido:** Arquitetura de dados [`docs/13-infraestrutura-iot-mqtt-nodered.md`](13-infraestrutura-iot-mqtt-nodered.md) + diagrama `Docker Mosquitto → Node-RED → CSV/SQLite/API`.
- **Conteúdo do slide:**
  - **Stack *Local-First* (`iot/docker-compose.yml`):** `Eclipse Mosquitto 2.0.20` (128 MiB) + `Node-RED 4.0.9` (512 MiB) — consumo real **< 260 MB RAM** (roda em Raspberry Pi 4 na sede da granja).
  - **Contrato formal (`iot/schema-telemetria.json`):** JSON Schema Draft 2020-12 com validação estrita dos 4 nós e flag `simulado`.
  - **Fluxo `iot/nodered-flow-avisense.json`:** **30 nós exclusivamente nativos** (validador, motor de regras com anti-spam, persistência CSV/JSONL/SQLite, *watchdog* LWT `60 s` e API REST `/api/avisense/estado`).
  - **Validação E2E:** `iot/simulador_nos_mqtt.py --dry-run --validate-schema` aprovou **40/40 pacotes sintéticos** nos 5 cenários operacionais; dimensionamento para 42 dias: `1,45 milhão` de mensagens (~`270 MB` CSV bruto / `25 MB` `.gz`).
- **Fala sugerida:**
  > *"Da placa até o banco de dados na sede da granja, deixamos a infraestrutura pronta em um único comando Docker Compose — com contrato JSON Schema, fluxo Node-RED sem pacotes externos frágeis e simulador de 4 nós já testado de ponta a ponta."*

---

### Slide 14 — Dashboard IoT Interativo v2.0 (8 Abas • Zero CDN) *(0,5 min)*
- **Visual sugerido:** Captura de tela do [`docs/index.html`](index.html) v2.0 destacando as 8 abas e o card de inferência TinyML em tempo real.
- **Conteúdo do slide:**
  - **100% nativo (HTML5 + CSS3 + JS + SVG):** zero CDN externa, abre offline direto do repositório ou via GitHub Pages.
  - **8 módulos unificados:** (1) *Telemetria & Controle 24h + TinyML Live*, (2) *TinyML 4–8–3 (Sandbox + 6 Casos de Paridade)*, (3) *Simulação 42d (AC vs. ANC Verão/Inverno)*, (4) *Planta Baixa 100 m × 12 m Interativa & Circuitos SVG*, (5) *Calibração & 2 Calculadoras*, (6) *Custos BOM & Payback*, (7) *Oeste do Paraná (Cfa)* e (8) *Progresso 15/15 & Artigo PPGTCA*.
- **Fala sugerida:**
  > *"Tudo o que construímos nas Fases 1 e 2 converge agora no Dashboard IoT v2.0. Vamos alternar para o navegador e demonstrar ao vivo em quatro minutos."*

---

### Slide 15 — Demonstração ao Vivo: Dashboard IoT v2.0 *(4,0 min)*
- **Visual sugerido:** Navegador aberto localmente em [`docs/index.html`](index.html) seguindo o roteiro cronometrado da **Seção 3**.
- **5 cenas ao vivo (4 minutos):**
  1. **Cena 1 (Aba 1):** Injetar *Onda de Calor Úmida* → ver `PWM 100%`, **nebulização travada (`UR ≥ 80%`)**, **TinyML Live mudando para `ALERTA CRÍTICO (100%)`** e bloco `tinyml` no JSON MQTT;
  2. **Cena 2 (Aba 1):** Injetar *Falha Sensor BME280* → ver `ESTADO_FAIL_SAFE` sobrepondo o TinyML (`INFERÊNCIA SUSPENSA — Soberania Fail-Safe`);
  3. **Cena 3 (Aba 2 — TinyML):** Clicar nos presets dos 6 casos de paridade e observar neurônios `H0..H7` (ReLU) e Softmax idênticos ao C++;
  4. **Cena 4 (Aba 3 — Simulação 42d):** Alternar **☀ Verão ↔ ❄ Inverno** para contrastar `97,9%` de conforto, `0 h` de gases e economia PWM/VFD;
  5. **Cena 5 (Aba 4 + Aba 5):** Clicar nos nós da **Planta Baixa 100 m × 12 m** (`NO-01` → `NO-04` → `Gateway LoRa`) e arrastar o slider da **Calculadora `MQ-135` T/UR**.
- **Fala sugerida:**
  > *"Observem o TinyML real rodando em JavaScript com os mesmos 67 pesos do ESP32: numa onda de calor úmida ele marca Alerta Crítico, mas se injetarmos falha no BME280, o Fail-Safe determinístico suspende a rede neural e garante 60% de ventilação. Na aba de 42 dias alternamos Verão e Inverno em um clique, e na planta baixa de 100 metros inspecionamos o gradiente longitudinal e o orçamento RF de cada nó."*

---

### Slide 16 — Custos (BOM 3 Níveis), TCO e Viabilidade Financeira *(1,25 min)*
- **Visual sugerido:** Anatomia do CAPEX Nível 3 + tabela de sensibilidade Embrapa CIAS ([`docs/04-custos-bom-viabilidade.md`](04-custos-bom-viabilidade.md)).
- **Conteúdo do slide:**
  - **51 itens cotados no Brasil:** **Nível 1 (Bancada): R$ 271** • **Nível 2 (Piloto IP65): R$ 575** • **Nível 3 (Galpão 100 m completo): R$ 3.198** (**−51% a −87%** vs. comerciais).
  - **Achado central:** **63,0% do Nível 3 (`R$ 2.014`)** estão em **confiabilidade rural** (NBR 5410, nobreak, DPS, IP65/ePTFE, EMI, LoRa); apenas 37% em sensores/MCUs.
  - **OPEX & TCO:** `R$ 439,15/ano` → **TCO = `1,23 centavo/ave`** (3 anos).
  - **Payback simulado (Embrapa CIAS PR, 19.500 aves, 6,28 lotes/ano, TMA 12%):** **14,3 meses** (C1 produtor) a **2,0 meses / 1,1 lote** (C3 cooperativa); evitar 1 evento agudo de 3% de mortalidade poupa **R$ 6.728** (`2,1×` o CAPEX).
- **Fala sugerida:**
  > *"Fugimos do orçamento ilusório de R$ 60 em protoboard. Mesmo alocando 63% do CAPEX em confiabilidade rural e incluindo troca bienal dos sensores químicos no OPEX, o custo cai para 1,23 centavo por ave, com retorno simulado próximo de um único lote na ótica cooperativa."*

---

### Slide 17 — Estratégia de Implantação no Oeste do Paraná (3 Ondas) *(0,75 min)*
- **Visual sugerido:** Mapa vetorial georreferenciado [`docs/img/mapa-oeste-parana-avicultura.svg`](img/mapa-oeste-parana-avicultura.svg).
- **Conteúdo do slide:**
  - **Desnível `258–781 m` em clima *Cfa***: calor úmido (Santa Helena/Palotina) vs. frio/geadas (Cascavel/Céu Azul).
  - **Escalonamento multicritério (11 municípios em 12 meses, hub UTFPR Medianeira):**
    - **Onda 1 (Meses 1–4, 0–18 km):** Medianeira (`4,60`), Matelândia (`4,45`), São Miguel do Iguaçu (`4,40`) — bancada + 2 galpões pareados AC vs. ANC;
    - **Onda 2 (Meses 5–8, contraste *Cfa*):** Cascavel, Toledo, Santa Helena, Céu Azul;
    - **Onda 3 (Meses 9–12, cooperativas):** Palotina, Marechal Cândido Rondon, Assis Chateaubriand, Nova Aurora (Lar, C.Vale, Copacol, Frimesa, Coopavel, Copagril, BRF).
- **Fala sugerida:**
  > *"Partindo da UTFPR Medianeira, escalonamos em três ondas: primeiro validamos bancada e dois galpões pareados a menos de 20 minutos do câmpus; depois testamos os dois extremos altitudinais do Oeste PR antes da transferência às equipes técnicas das cooperativas."*

---

### Slide 18 — Análise Crítica Honesta: Limitações Instrumentais e de Escopo *(0,75 min)*
- **Visual sugerido:** 4 blocos de limitações declaradas ([`docs/09-analise-critica-limitacoes.md`](09-analise-critica-limitacoes.md)).
- **Conteúdo do slide:**
  - **MOX (`MQ-135`/`137`):** incerteza de campo estimada em **$\pm 15\text{–}25\%$** (uso operacional, **não** laudo ambiental/legal); proibição estrita de siloxanos.
  - **Espectro e psicrometria:** `BH1750` mede curva humana ($555\text{ nm}$), não *gallilux*; ITU (Thom, 1959) ignora *wind-chill* (evolução futura: **ITGU** + pressão estática).
  - **Estágio científico:** validação atual 100% **sintética/simulada/computacional**; posicionamento comercial realista em ***retrofit* de galpões convencionais** e **auditoria paralela em *Dark Houses***.
- **Fala sugerida:**
  > *"Declarar limites com honestidade é marca de rigor científico: nossos sensores MOX têm incerteza operacional de 15 a 25% e não substituem células eletroquímicas para laudo legal, e nossa validação até aqui é computacional — exigindo o ensaio em aves vivas na Onda 1."*

---

### Slide 19 — Engenharia de Confiabilidade: FMEA (16 Modos) & Segurança IoT *(0,75 min)*
- **Visual sugerido:** Comparativo RPN Inicial vs. Residual (`227,1 → 32,2`) + Defesa em Profundidade (Camadas 0–4).
- **Conteúdo do slide:**
  - **Matriz FMEA IEC 60812 (16 modos):** **8 Críticos + 8 Altos → 0 Críticos + 0 Altos**; RPN médio reduzido em **−85,8% (`227,1 → 32,2`)**; maiores reduções em `F01 Energia` (`420 → 63`), `F07 MH-Z19B ABC` (`343 → 30`), `F06 MQ-135` (`336 → 60`) e `F02 Relé colado` (`320 → 24`).
  - **Segurança cibernética *Safety-First*:** **nuvem/dashboard estritamente somente leitura**, **OTA proibido durante lote ativo**, `ESP-NOW` CCMP + MAC whitelist e `Mosquitto` TLS `8883` + ACL por nó.
- **Fala sugerida:**
  > *"A FMEA sobre 16 falhas reais de campo derrubou o risco médio em 85,8% e zerou falhas críticas residuais. Na cibersegurança, a nuvem apenas observa: nenhum ataque externo pode desligar um exaustor ou ligar um aquecedor."*

---

### Slide 20 — Consolidação Final (15/15 Ciclos), Artigo PPGTCA e Próximo Passo Experimental *(0,5 min)*
- **Visual sugerido:** Resumo visual das entregas dos **15 ciclos (7h30)** + QR Code para o Artigo Técnico-Científico ([`docs/15-artigo-tecnico-ppgtca.md`](15-artigo-tecnico-ppgtca.md)).
- **Conteúdo do slide:**
  - **Projeto 100% consolidado (15/15 ciclos, 16 PRs mergeados):** 15 documentos técnicos + **Artigo Científico PPGTCA (ABNT)**, **12 diagramas vetoriais SVG**, 4 pipelines Python zero-dependência, firmware ESP32 + Wokwi + TinyML C++, stack Docker MQTT/Node-RED e **Dashboard IoT v2.0**.
  - **Próximo passo presencial (Dissertação / Onda 1 UTFPR Medianeira):** bancada física Nível 1 (`R$ 271`) com padrões RBC/ASTM E104 seguida de ensaio pareado **AC vs. ANC** (verão + inverno) em aviários integrados de Medianeira/Matelândia para retreinamento do TinyML com dados reais.
- **Fala sugerida:**
  > *"Encerramos todos os 15 ciclos com um repositório aberto, reproduzível, acompanhado de artigo científico em padrão ABNT e pronto para a bancada física na UTFPR Medianeira e a Onda 1 em campo. Muito obrigado e fico à disposição da banca."*

---

## 3. Roteiro Passo a Passo de Demonstração ao Vivo (Dashboard IoT v2.0 — 4 Minutos)

### 3.1 Preparação Pré-Apresentação
1. Abrir [`docs/index.html`](index.html) **diretamente da cópia local clonada** no navegador (zero CDN externa, imune à queda de internet da sala).
2. Opcionalmente deixar aberta uma segunda aba no **Wokwi** (`AVISENSE_WOKWI_MODE 1`, conforme [`firmware/wokwi/README.md`](../firmware/wokwi/README.md)).

### 3.2 Sequência Cronometrada de Cliques

| Passo | Aba / Controle Exato no Dashboard v2.0 | O que Mostrar à Banca | Mensagem Técnica de TCA29 / PPGTCA |
| :---: | :--- | :--- | :--- |
| **1** | Aba **`Telemetria & Controle 24h`** → `4ª Semana`, `Verão`, `14:00` → selecionar **`Onda de Calor Úmida`** | Badge vermelho, `PWM 100%`, **Nebulização `BLOQUEADA (UR ≥ 80%)`**, card **TinyML Live = `ALERTA CRÍTICO`** e bloco `tinyml` no JSON MQTT. | Integração entre psicrometria real, controle em malha fechada e inferência neural embarcada. |
| **2** | Ainda na Aba 1 → selecionar **`Falha Sensor BME280 (→ FAIL-SAFE)`** | Mostrar **`ESTADO_FAIL_SAFE`** (60% PWM, aquecimento/nebulização cortados) e card TinyML exibindo **`INFERÊNCIA SUSPENSA (Soberania Fail-Safe)`**. | Prova visual de segurança determinística acima de IA e acima da nuvem. |
| **3** | Aba **`TinyML 4–8–3 (Tempo Real)`** → clicar em **`Caso 1`** e depois **`Caso 6`** | Mostrar vetor Z-score, ativações dos 8 neurônios ReLU (`H0..H7`), Softmax idêntico ao C++ (`erro ≤ 4,7×10⁻⁷`), matriz de confusão (`0` erros graves) e acurácia por semana. | Demonstrar que IA embarcada cabe em 268 bytes no ESP32 mantendo transparência matemática. |
| **4** | Aba **`Simulação 42d (AC vs. ANC)`** → alternar **`☀ Verão`** ↔ **`❄ Inverno`** | Mostrar salto de conforto para `97,9%` no inverno, `0 h` vs `175 h` de $\text{NH}_3$ crítico, economia PWM/VFD (−27% a −60%) e tabela de testes $t$ pareados. | Evidenciar o valor físico e econômico dos sensores de gases e do controle PWM/VFD. |
| **5** | Aba **`Planta 100 m & Circuitos SVG`** → clicar em `NO-01`, `NO-03`, `NO-04` e `Gateway LoRa` + ampliar a planta SVG | Mostrar coordenadas `(x,y,z)`, gradiente longitudinal, margem RF (`+23,3 dB` / `+34,3 dB`) e regras IP65/ePTFE/vazio sanitário. | Mostrar que a instrumentação foi projetada para sobreviver a um galpão comercial real. |
| **6** | Passagem rápida (30 s): Aba **`Calibração`** (slider `MQ-135` T/UR) e Aba **`Custos`** (`C1 → C3`) | Comprovar o erro de ~36% sem compensação $T$/$UR$ e o *payback* cooperativo de ~1,1 lote. | Fechar a demonstração conectando metrologia, computação e agronegócio. |

---

## 4. Banco de Respostas a Perguntas Prováveis da Banca (14 Q&As)

### Q1. *“Sensores da família MQ (`MQ-135`/`MQ-137`) têm alta deriva e sensibilidade cruzada. Eles são confiáveis para um aviário?”*
**Resposta objetiva:** Não sem engenharia instrumental. Reduzimos o erro com cinco barreiras: (1) $R_L = 20\text{–}47\text{ k}\Omega$ + *burn-in* de 48 h; (2) compensação exponencial $k_{T/UR}$ usando o `BME280` local; (3) **`MQ-137`** dedicado a $\text{NH}_3$ no nó crítico + **`MH-Z19B` NDIR** para $\text{CO}_2$; (4) proibição de siloxanos e recalibração de $R_0$ no vazio sanitário; e (5) troca bienal já prevista no OPEX. Ainda assim, declaramos incerteza de campo de **$\pm 15\text{–}25\%$**: adequado para controle operacional de ventilação, não para laudo ambiental legal.

### Q2. *“Os resultados de calibração (Ciclo 05), TinyML (Ciclo 11) e simulação 42 dias (Ciclo 12) vêm de medições físicas reais?”*
**Resposta objetiva:** Não — e rotulamos isso explicitamente em todos os CSVs, JSONs, gráficos SVG, no Dashboard v2.0 e no Artigo PPGTCA. Eles são **datasets sintéticos e modelos físico-zootécnicos determinísticos** criados para desenvolver, depurar e validar matematicamente todo o software embarcado, os scripts de calibração e a arquitetura de controle antes de mobilizar uma granja comercial. A coleta física rastreável RBC/ASTM E104 e o ensaio pareado AC vs. ANC em aves vivas constituem a **Onda 1** presencial na UTFPR Medianeira.

### Q3. *“Por que usar o ITU de Thom (1959) se em galpões túnel a velocidade do ar (*wind-chill*) altera a sensação térmica?”*
**Resposta objetiva:** Adotamos o ITU nesta versão base por ser o padrão direto com `BME280` ($T$ e $UR$) e comparável ao *Avi-Sense ViewFarm* (USP, 2024). Reconhecemos na Seção 5 do Artigo e na simulação de verão (semanas 5–6) que o ITU não captura o resfriamento convectivo de $4\text{–}6\,^\circ\text{C}$ a $2{,}5\text{ m/s}$. Como evolução sem alterar a placa, o `DS18B20` já cabeado pode operar em globo negro (**ITGU**) somado a um sensor diferencial de pressão estática (`SDP810`/`MPXV7002DP`).

### Q4. *“Por que o sistema de baixo custo Nível 3 chegou a R$ 3.198 e não R$ 300?”*
**Resposta objetiva:** Porque R$ 271 é o kit didático de bancada (Nível 1). Para sobreviver em um galpão comercial de 100 m, **63% do CAPEX (`R$ 2.014`)** correspondem a confiabilidade rural (Nobreak 600 VA, 2× DPS Classe II, 4× IP65 + ePTFE, fontes isoladas, EMI e ponte LoRa 915 MHz). Ainda assim, é **51% a 87% mais barato** que equivalentes comerciais, resultando em TCO de **1,23 centavo por ave**.

### Q5. *“Qual o risco específico do sensor `MH-Z19B` no inverno do Oeste do Paraná?”*
**Resposta objetiva:** O algoritmo de fábrica **`ABC`** (*Automatic Baseline Correction*) assume que a mínima diária equivale a `400 ppm`. Em galpões fechados sob massa polar no Oeste PR, o $\text{CO}_2$ permanece alto por dias e o `ABC` introduz subestimação silenciosa de até `−800 ppm` (FMEA `F07`, RPN inicial `343`). Nossa mitigação obrigatória envia `0x79 0x00` (`ABC OFF`) em todo boot e faz calibração manual de zero no vazio sanitário.

### Q6. *“O que acontece se o ESP32 travar, o `BME280` falhar ou a energia/internet cair numa onda de calor?”*
**Resposta objetiva:** Operação *Safety-First* em 5 camadas: (1) controle local 100% independente de internet/nuvem; (2) 3 leituras inválidas do `BME280` disparam **`ESTADO_FAIL_SAFE`** (60% PWM, aquecimento/nebulização desligados, TinyML suspenso); (3) *Watchdog* de hardware de `15 s`; (4) **termostato bimetálico de $38\,^\circ\text{C}$ em série** e chaves manuais **`M/0/A`**; e (5) **Nobreak 600 VA + Sirene 120 dB + alerta LoRa 915 MHz** para a sede.

### Q7. *“Como os sensores sobrevivem à lavagem com lavadora de alta pressão e desinfetantes no vazio sanitário?”*
**Resposta objetiva:** Explicitamos no Ciclo 14 (IEC 60529) que **IP65 não suporta jato de 80–150 bar**. Por isso adotamos solução mecânica + operacional de baixo custo: caixa IP65 + O-ring EPDM + membrana **ePTFE** + *conformal coating* durante o lote, combinada ao **içamento rápido dos nós ao forro ($z \ge 2{,}6\text{ m}$)** com encaixe de **tampas estanques** antes da lavagem e desinfecção, retornando após secagem e ventilação total.

### Q8. *“Por que o `BME280` precisa de `Forced Mode`, membrana ePTFE e barreira térmica de 5 cm?”*
**Resposta objetiva:** Em *Normal Mode* contínuo o próprio chip se autoaquece; além disso, o aquecedor do `MQ-135`/`137` dissipa ~`800 mW`, podendo elevar o `BME280` em $+1{,}5\text{ a }+3{,}5\,^\circ\text{C}$ na mesma cavidade. *Forced Mode* + divisória térmica $\ge 5\text{ cm}$ eliminam esse viés, enquanto a membrana hidrofóbica **ePTFE** ($0{,}2\text{–}0{,}45\,\mu\text{m}$) bloqueia poeira e gotículas aumentando $\tau_{63}$ para apenas `15–45 s` (desprezível frente à inércia de 5–15 min do galpão).

### Q9. *“O `BH1750` mede a iluminação como as aves enxergam?”*
**Resposta objetiva:** Não integralmente: o `BH1750` segue a curva fotópica humana ($555\text{ nm}$), enquanto aves têm visão tetracromática (*gallilux*). Por isso o utilizamos para garantir repetibilidade do fotoperíodo e intensidade operacional mantendo o mesmo modelo de luminária LED.

### Q10. *“Por que uma cooperativa aceitaria testar uma arquitetura aberta sem homologação industrial?”*
**Resposta objetiva:** Não propomos substituir o controlador de garantia de um *Dark House* novo, mas atuar em dois nichos sem atrito: (1) ***retrofit* de galpões convencionais/túneis antigos**; e (2) **camada paralela não invasiva de auditoria multiponto** (gases, gradiente longitudinal, silo e água) em pesquisa PPGTCA/extensão.

### Q11. *“Por que combinar `ESP-NOW 2,4 GHz` e `LoRa 915 MHz` em vez de usar uma só tecnologia?”*
**Resposta objetiva:** Otimização de custo e física RF (Nunes et al., SciELO 2011): `ESP-NOW` já está embutido no ESP32 a custo zero e opera com margem `+23,3 dB` até `42 m` graças ao Gateway no centro ($x = 50\text{ m}$); já o salto externo até a sede (`0,5–3 km` sobre telhados e relevo do Oeste PR) usa um único par **`LoRa 915 MHz AU915`** (margem `+34,3 dB`), evitando encarecer os 4 nós internos.

### Q12. *“Por que uma rede neural TinyML `MLP 4–8–3` em vez de apenas regras `if/else`, e não há risco de caixa-preta?”*
**Resposta objetiva:** Regras `if/else` univariadas avaliam limiares isolados e não capturam bem zonas de transição multivariadas (por exemplo, temperatura levemente elevada somada a umidade e amônia simultaneamente perto do limite). Nossa MLP 4–8–3 captura fronteiras não lineares combinadas em apenas `268 bytes` (`< 25 µs`), sem risco de caixa-preta porque: (1) todos os 67 pesos são abertos e auditáveis; (2) o erro grave `0↔2` foi zero; e (3) as travas determinísticas e o `ESTADO_FAIL_SAFE` sempre têm precedência absoluta no firmware.

### Q13. *“Por que na simulação de 42 dias o Ambiente Controlado consumiu mais energia térmica (biomassa/lenha) no inverno do que o ANC?”*
**Resposta objetiva:** Esse é um *trade-off* físico real e propositalmente exposto no Ciclo 12: o ANC consome menos lenha porque fecha o galpão e deixa os pintinhos passarem frio noturno (`24,99 °C` na 2ª semana) enquanto acumula `175 h` de amônia tóxica (pico `59,2 ppm`) e `154 h` de $\text{CO}_2$ crítico (`5.334 ppm`). Para renovar esse ar frio e manter `97,9%` de conforto térmico com `0 h` de gases críticos, o AC precisa aquecer o ar admitido — custo de biomassa amplamente superado em campo pela menor mortalidade, melhor conversão alimentar e redução de condenações respiratórias no abatedouro.

### Q14. *“O que falta agora, após concluir os 15 ciclos, para transformar o projeto em dissertação ou artigo publicado do PPGTCA?”*
**Resposta objetiva:** A engenharia completa, o software embarcado, a infraestrutura Docker, o Dashboard v2.0 e o manuscrito ABNT já estão prontos. O próximo marco é puramente experimental (**Onda 1**): montar a bancada física Nível 1 (`R$ 271`) na UTFPR Medianeira para calibração real (ASTM E104 + gás padrão $\text{NH}_3$ + RBC/Inmetro), seguido do ensaio pareado **AC vs. ANC** durante 2 lotes reais (verão e inverno) em aviários integrados de Medianeira/Matelândia, permitindo retreinar o TinyML com dados de campo e publicar resultados experimentais com significância zootécnica real.

---

## 5. Guia Rápido de Adaptação de Tempo (Slot de 15 Minutos) e Checklist Final

### Adaptação para 15 Minutos
- **Fundir Slides 02 + 03** (1,5 min) e **Slides 06 + 07** (2,0 min: mostrar Planta 100 m + `JD-VCC`/DPS);
- **Compactar Slides 11 + 12 + 13** (3,0 min: destaques TinyML `94,86% / 268 B`, Simulação 42d `97,9% / 0 h gases / −60% PWM` e stack Docker);
- **Condensar Demo ao Vivo (Slide 15)** para **2,5 min** (*Onda de Calor* + *FAIL-SAFE* + toggle *Verão/Inverno 42d* + slider `MQ-135`);
- **Fundir Slides 18 + 19 + 20** (2,0 min: limitações + FMEA `−85,8%` + Onda 1);
- Preservar integralmente os **Slides 05, 08, 09, 10 e 16**.

### Checklist Pré-Apresentação
- [ ] Repositório clonado localmente e [`docs/index.html`](index.html) v2.0 testado offline (todas as 8 abas);
- [ ] Todos os **12 SVGs** renderizando nítidos (4 circuitos, 1 planta baixa `100 m × 12 m`, 4 calibração, 1 mapa Oeste PR, 1 matriz TinyML e 1 painel 42d);
- [ ] Aviso metodológico claro de que calibração, TinyML, simulação 42d, MQTT e sensibilidade financeira são **dados sintéticos/simulados**;
- [ ] Números-chave na ponta da língua: **R$ 271 / R$ 575 / R$ 3.198**, **63% confiabilidade**, **1,23 ¢/ave**, **RMSE `MQ-135` −80,5%**, **TinyML `94,86%` / 268 B / 0 erros graves**, **42d `97,9%` inverno / `0 h` gases / `−60%` PWM**, **FMEA `227,1 → 32,2` (−85,8%)**.

---

## 6. Índice Completo dos Artefatos Consolidados (Ciclos 01 a 15)

- **Artigo Técnico-Científico PPGTCA (ABNT):** [`docs/15-artigo-tecnico-ppgtca.md`](15-artigo-tecnico-ppgtca.md)
- **Dashboard IoT Interativo v2.0 (8 Abas, Zero CDN):** [`docs/index.html`](index.html) | [`docs/styles.css`](styles.css) | [`docs/app.js`](app.js)
- **Arquitetura, Sensores e Circuitos:** [`docs/01-arquitetura-e-escopo.md`](01-arquitetura-e-escopo.md) | [`docs/02-catalogo-sensores.md`](02-catalogo-sensores.md) | [`docs/03-circuitos-e-implementacao.md`](03-circuitos-e-implementacao.md) | [`circuitos/`](../circuitos/)
- **Custos BOM (51 Itens) e Oeste PR:** [`docs/04-custos-bom-viabilidade.md`](04-custos-bom-viabilidade.md) | [`dados/bom_custos.csv`](../dados/bom_custos.csv) | [`docs/06-regioes-oeste-parana.md`](06-regioes-oeste-parana.md) | [`mapa SVG`](img/mapa-oeste-parana-avicultura.svg)
- **Calibração e Compensação Metrológica:** [`docs/05-metodologia-calibracao-validacao.md`](05-metodologia-calibracao-validacao.md) | [`calibracao/`](../calibracao/)
- **Firmware ESP32, Wokwi e TinyML C++:** [`firmware/avisense_oestepr/`](../firmware/avisense_oestepr/) | [`firmware/wokwi/`](../firmware/wokwi/) | [`tinyml/`](../tinyml/) | [`docs/11-tinyml-classificacao-embarcada.md`](11-tinyml-classificacao-embarcada.md)
- **Simulação Dinâmica 42 Dias (AC vs. ANC):** [`simulacao/`](../simulacao/) | [`docs/12-simulacao-lote-42-dias.md`](12-simulacao-lote-42-dias.md)
- **Infraestrutura *Edge IoT* (Docker MQTT + Node-RED):** [`iot/`](../iot/) | [`docs/13-infraestrutura-iot-mqtt-nodered.md`](13-infraestrutura-iot-mqtt-nodered.md)
- **Engenharia de Campo, IP65/ePTFE e Planta `100 m × 12 m`:** [`docs/14-instalacao-campo-enclosure-posicionamento.md`](14-instalacao-campo-enclosure-posicionamento.md) | [`circuitos/05-planta-baixa-posicionamento-galpao.svg`](../circuitos/05-planta-baixa-posicionamento-galpao.svg)
- **Análise Crítica, FMEA e Manutenção:** [`docs/09-analise-critica-limitacoes.md`](09-analise-critica-limitacoes.md)
