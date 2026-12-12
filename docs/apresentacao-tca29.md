# Roteiro de Apresentação — Disciplina TCA29 (PPGTCA / UTFPR Medianeira)

> **Projeto:** **AviSense-OestePR** — Sensores de Baixo Custo, Calibração Instrumental e Controle Automático IoT para Ambiência Avícola no Oeste do Paraná  
> **Disciplina:** TCA29 — Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental  
> **Programa:** PPGTCA — Programa de Pós-Graduação em Tecnologias Computacionais para o Agronegócio (UTFPR — Câmpus Medianeira)  
> **Marco do Projeto:** Consolidação da **Fase 1 (Ciclos 01 a 10)** — Preparado para evolução final com os módulos da Fase 2 no Ciclo 15  
> **Tempo-Alvo:** **22 minutos** de exposição (incluindo 4 min de demonstração ao vivo) + **10 minutos** de arguição da banca/professores *(ver guia de adaptação para 15 minutos na Seção 5)*

---

## 1. Estrutura Geral e Cronograma dos 18 Slides

| Bloco Narrativo | Slides | Duração | Foco Acadêmico (TCA29 / PPGTCA) |
| :--- | :---: | :---: | :--- |
| **A. Contextualização & Problema** | Slides 01–03 | 3 min | Motivação agroindustrial no Oeste PR, gargalo metrológico e síntese das 11 obras |
| **B. Arquitetura, Sensores & Circuitos** | Slides 04–07 | 5 min | 5 camadas, seleção de transdutores, condicionamento de sinal, EMI e topologia rural |
| **C. Calibração & Validação Metrológica** | Slides 08–09 | 3 min | ASTM E104, MQO linear/multivariado, compensação $T$/$UR$ (`MQ-135`) e $v_{\text{som}}(T)$ (`HC-SR04`) |
| **D. Firmware, Controle & Demo ao Vivo** | Slides 10–12 | 5 min | Máquina de estados (1ª–6ª sem.), PWM, *fail-safe* e demonstração interativa do Dashboard IoT |
| **E. Viabilidade Econômica & Oeste PR** | Slides 13–14 | 2,5 min | BOM 3 níveis, OPEX/TCO, payback Embrapa CIAS e 3 ondas de implantação (11 municípios) |
| **F. Análise Crítica, FMEA & Fechamento** | Slides 15–18 | 3,5 min | Limitações reais, Matriz FMEA (16 modos), manutenção no vazio sanitário e agenda Fase 2 |
| **Total da Exposição** | **18 slides** | **22 min** | **+ 10 min reservados para arguição (12 perguntas preparadas na Seção 4)** |

---

## 2. Roteiro Detalhado Slide a Slide (18 Slides)

### Slide 01 — Capa e Identificação do Trabalho *(0,5 min)*
- **Visual sugerido:** Título limpo com fundo escuro industrial (mesma identidade visual do [`docs/index.html`](index.html)), logotipo institucional da UTFPR/PPGTCA, subtítulo da disciplina TCA29 e QR Code apontando para `https://github.com/tassid/ppgtca-tca29`.
- **Conteúdo do slide:**
  - **AviSense-OestePR:** Arquitetura Aberta de Sensoriamento de Baixo Custo, Calibração Instrumental e Controle Automático IoT para Aviários no Oeste do Paraná
  - Disciplina: **TCA29** — Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental
  - Programa: **PPGTCA** — UTFPR Câmpus Medianeira
  - Repositório aberto: `github.com/tassid/ppgtca-tca29`
- **Fala sugerida:**
  > *"Boa noite/bom dia, professores e colegas. Apresento o **AviSense-OestePR**, um projeto de pesquisa aplicada e engenharia instrumental desenvolvido para a disciplina TCA29 no PPGTCA da UTFPR Medianeira. Nosso objetivo não foi montar mais um protótipo de protoboard que mede temperatura no laboratório, mas projetar, especificar, calibrar e criticar uma arquitetura aberta e replicável de ambiência avícola de baixo custo, pensada especificamente para o clima e o ecossistema cooperativo do Oeste do Paraná."*

---

### Slide 02 — O Problema Real na Avicultura e a Relevância do Oeste do Paraná *(1,5 min)*
- **Visual sugerido:** Dois cartões laterais: à esquerda, indicadores oficiais **ABPA / SEAB-PR / IBGE** ([`docs/06-regioes-oeste-parana.md`](06-regioes-oeste-parana.md)); à direita, tabela resumida das variáveis críticas de um lote de 42 dias ([`docs/01-arquitetura-e-escopo.md`](01-arquitetura-e-escopo.md)).
- **Conteúdo do slide:**
  - **Peso econômico:** Paraná produz **~5,0 mi t/ano** (>30% do Brasil, >41% das exportações); **VBP de frango de corte ~R$ 31,8 bilhões** — o **Oeste do Paraná concentra ~34%** em 50 municípios.
  - **Vulnerabilidade biológica:** galpões de ~19.500 aves operam em ciclos de 42–43 dias; desvios térmicos ($32\,^\circ\text{C} \to 20{,}5\,^\circ\text{C}$) ou acúmulo de $\text{NH}_3 \ge 20\text{ ppm}$ e $\text{CO}_2 \ge 3.000\text{ ppm}$ reduzem conversão alimentar e provocam mortalidade aguda em menos de 40 minutos.
  - **Lacuna de mercado:** controladores *Dark House* fechados custam **R$ 15 mil a R$ 40 mil+**, deixando pequenos e médios aviários convencionais/túneis antigos sem medição multiponto de gases, silo ou água.
- **Fala sugerida:**
  > *"A UTFPR Medianeira está no coração de um dos maiores polos avícolas do planeta: o Paraná responde por mais de 41% das exportações brasileiras de carne de frango, e cerca de um terço do Valor Bruto da Produção estadual está aqui nos 50 municípios do Oeste. Dentro de um galpão com quase 20 mil aves, a margem de erro ambiental é mínima: no verão úmido, uma parada de exaustão gera mortalidade em massa em minutos; no inverno frio, fechar demais as cortinas acumula amônia e dióxido de carbono. Sistemas proprietários top-tier custam dezenas de milhares de reais e são fechados. Daí nasce a pergunta do projeto: até onde conseguimos ir com sensores de baixo custo, aplicando rigor metrológico de TCA29?"*

---

### Slide 03 — Estado da Arte: Síntese Crítica das 11 Obras Brasileiras *(1,0 min)*
- **Visual sugerido:** Versão compacta da Matriz de Capacidades Comparativas de [`docs/09-analise-critica-limitacoes.md`](09-analise-critica-limitacoes.md) destacando a referência principal (*Avi-Sense ViewFarm*, USP 2024) e os três trabalhos da própria **UTFPR**.
- **Conteúdo do slide:**
  - **11 obras verificadas** (USP/FZEA, UNESP/FCA, **3 TCCs da UTFPR**, UFSC, IFMG, UFMT e SciELO/Agriambi).
  - **Referência âncora:** *Avi-Sense ViewFarm* (Trujillo, USP/FZEA, 2024) — `BME280` + `MQ-135` calibrado + `ESP-NOW` + TinyML (92%) + PWM + protocolo **AC vs. ANC** (postura).
  - **Lacunas recorrentes encontradas na literatura:**
    - Uso de `DHT11` de baixa exatidão ou `MQ-135` sem compensação $T$/$UR$ nem sensor NDIR para $\text{CO}_2$;
    - Ausência de projeto elétrico formal contra EMI/surtos (`JD-VCC`, snubber, DPS) e *fail-safe* físico;
    - Estudos fragmentados: quem monitora gases não integra manejo (ração/água) nem enlace rural `LoRa` de longo alcance.
- **Fala sugerida:**
  > *"Em vez de partir do zero, levantamos 11 trabalhos brasileiros verificados — incluindo a dissertação Avi-Sense ViewFarm da USP como âncora e três trabalhos recentes da própria UTFPR. Ao cruzar as capacidades, vimos um padrão claro: cada trabalho resolvia muito bem uma fatia — ventilação mínima, fotoperíodo, propagação RF ou manejo alimentar — mas quase nenhum fechava o ciclo completo com compensação multivariada de gases, proteção elétrica contra EMI de contatores e autonomia offline para granjas reais."*

---

### Slide 04 — Arquitetura em 5 Camadas e Requisitos do AviSense-OestePR *(1,0 min)*
- **Visual sugerido:** Diagrama de blocos das 5 camadas ([`README.md`](../README.md)) + quadro lateral de requisitos RF01–RF03, RA01 e RNF01–RNF02 ([`docs/01-arquitetura-e-escopo.md`](01-arquitetura-e-escopo.md)).
- **Conteúdo do slide:**
  1. **Sensoriamento e Condicionamento:** 4 nós distribuídos (Entrada, Centro Crítico, Saída/Atuação e Silo/Água/Balança).
  2. **Processamento Embarcado (`ESP32`):** filtragem digital, curvas de calibração, compensação $T$/$UR$, cálculo de ITU e máquina de estados (semanas 1–6).
  3. **Atuação & *Fail-Safe*:** relés optoacoplados isolados (`JD-VCC`), PWM 25 kHz (`0–10 V` VFD) e travas mecânicas (termostato $38\,^\circ\text{C}$, chave `M/0/A`).
  4. **Comunicação Rural Híbrida:** `ESP-NOW` intra-galpão + `LoRa 915 MHz (AU915)` Galpão → Sede + Wi-Fi/MQTT local.
  5. **Camada Analítica & Dashboard:** calibração em Python, persistência `MicroSD` offline e Dashboard Web zero-CDN (`docs/index.html`).
- **Fala sugerida:**
  > *"Nossa resposta foi uma arquitetura modular em 5 camadas com dois princípios inegociáveis: **soberania local de controle** — o nó atuador no galpão nunca depende da internet rural para proteger as aves — e **rigor analítico**, exigindo $R^2 \ge 0{,}90$ nos protocolos de calibração e tratamento explícito de variáveis interferentes."*

---

### Slide 05 — Catálogo Instrumental: Seleção de 10 Famílias de Sensores *(1,5 min)*
- **Visual sugerido:** Tabela comparativa enxuta extraída de [`docs/02-catalogo-sensores.md`](02-catalogo-sensores.md) com colunas: Variável, Transdutor Escolhido, Princípio Físico, Interface e Por que substituiu a alternativa comum.
- **Conteúdo do slide:**
  - **Temperatura / UR / Pressão:** `BME280` (I2C, MEMS capacitivo/piezorresistivo, $\pm 0{,}5\,^\circ\text{C}$ / $\pm 3\%\text{ UR}$) em **Forced Mode** → substitui `DHT11` ($\pm 2\,^\circ\text{C}$, faixa curta, deriva rápida); checagem obrigatória `chip_id == 0x60` contra falsificação (`BMP280`).
  - **Temperatura de Cama / Globo / Silo:** `DS18B20` IP68 (1-Wire, 12 bits, $\pm 0{,}5\,^\circ\text{C}$).
  - **Amônia ($\text{NH}_3$):** `MQ-135` (bancada/nós auxiliares) e **`MQ-137`** (Nó 2 — maior seletividade $\text{NH}_3$ a partir de $5\text{ ppm}$), semicondutor MOX ($\text{SnO}_2$), resistor $R_L$ corrigido de $1\text{ k}\Omega$ para $20\text{–}47\text{ k}\Omega$.
  - **Dióxido de Carbono ($\text{CO}_2$):** **`MH-Z19B`** (espectroscopia **NDIR** $4{,}26\,\mu\text{m}$, UART, 0–5.000 ppm) — imune à sensibilidade cruzada do `MQ-135`, com **`ABC OFF`** obrigatório no inverno.
  - **Luminosidade:** `BH1750` (I2C, 1–65.535 lux direto) vs. `LDR` (contraste didático de não linearidade).
  - **Manejo (Nó 4):** `HC-SR04` (bancada) / **`JSN-SR04T` IP66** (silo), `YF-S201` (efeito Hall, vazão de água) e `HX711` (ADC 24 bits, ponte de Wheatstone) para balança.
- **Fala sugerida:**
  > *"Na ótica de TCA29, escolher um sensor significa entender o seu princípio físico e os seus modos de erro. Trocamos o DHT11 pelo BME280 em Forced Mode para evitar autoaquecimento e incluímos a checagem do chip ID `0x60` no firmware, porque no mercado brasileiro vendem BMP280 sem umidade como se fosse BME280. Para gases, reconhecemos que o MQ-135 sozinho sofre forte interferência cruzada: por isso, no nó central crítico especificamos MQ-137 dedicado a amônia e um sensor óptico NDIR MH-Z19B para CO₂, que mede absorção infravermelha específica em 4,26 micrômetros."*

---

### Slide 06 — Engenharia Elétrica: Condicionamento de Sinal e Proteção EMI *(1,5 min)*
- **Visual sugerido:** Imagens vetoriais lado a lado de [`circuitos/01-no-sensor-esp32-ambiencia.svg`](../circuitos/01-no-sensor-esp32-ambiencia.svg) e [`circuitos/02-modulo-atuadores-rele-pwm.svg`](../circuitos/02-modulo-atuadores-rele-pwm.svg) (zoom nos blocos de condicionamento e isolação).
- **Conteúdo do slide:**
  - **Proteção do ADC do ESP32 (`3,3 V` max):** saída $0\text{–}5\text{ V}$ do `MQ-135`/`MQ-137` condicionada por **divisor resistivo $10\text{ k}\Omega / 15\text{ k}\Omega$ ($k = 0{,}60$)** + capacitor passa-baixas $100\text{ nF}$ ligado exclusivamente em **`ADC1` (`GPIO34`)** (pois `ADC2` conflita com Wi-Fi/ESP-NOW).
  - **Barramentos digitais:** pull-ups externos `4,7 kΩ` no I2C (`GPIO21/22`, 100 kHz) e 1-Wire (`GPIO4`); divisor rápido `2,2 kΩ / 3,3 kΩ` no `ECHO` do ultrassom e pulsos do `YF-S201`.
  - **Isolação galvânica real nos atuadores:** remoção do **jumper `JD-VCC`** com **segunda fonte `5 V` isolada** para as bobinas dos relés optoacoplados (`PC817`), evitando que o ruído de contatores trifásicos resete o ESP32.
  - **Supressão de transientes e *fail-safe* físico:** Snubbers RC + varistores MOV nas cargas indutivas, TVS `SMBJ5.0A` + PTC `1,5 A`, MOSFET `IRLZ44N` / interface `PWM → 0–10 V` (inversor VFD), **termostato bimetálico $38\,^\circ\text{C}$ em série com o aquecimento** e chave `Manual / 0 / Automático`.
- **Fala sugerida:**
  > *"Muitos protótipos acadêmicos travam no primeiro dia de campo quando um exaustor trifásico desliga. Nos quatro esquemas vetoriais desenhados pino a pino, atacamos isso na raiz: condicionamos todo sinal 5 V para 3,3 V com divisores calculados, usamos apenas ADC1 para não conflitar com o rádio do ESP32 e aplicamos isolação galvânica verdadeira removendo o jumper JD-VCC com segunda fonte dedicada. Além disso, o aquecimento passa fisicamente em série por um termostato bimetálico de 38 °C — impossível de ser burlado por qualquer bug de software."*

---

### Slide 07 — Topologia de Rede Rural e Manejo Integrado (Nó 4 + LoRa 915 MHz) *(1,0 min)*
- **Visual sugerido:** Diagrama vetorial [`circuitos/04-topologia-rede-rural-lora-espnow.svg`](../circuitos/04-topologia-rede-rural-lora-espnow.svg) + detalhe do [`circuitos/03-no-racao-agua-ultrassom-fluxo.svg`](../circuitos/03-no-racao-agua-ultrassom-fluxo.svg).
- **Conteúdo do slide:**
  - **Por que multiponto?** Oliveira (USP, 2016) demonstrou microambientes heterogêneos ao longo de galpões de 100 m → posicionamos 3 nós térmicos/gasosos (Entrada, Centro Crítico, Exaustão) + Nó 4 (Silo, Hidrômetro, Balança).
  - **Lição de propagação RF (Nunes et al., SciELO 2011):** telhas metálicas e massa de aves atenuam severamente $2{,}4\text{ GHz}$.
  - **Solução híbrida:**
    - **Intra-galpão:** `ESP-NOW` ($2{,}4\text{ GHz}$, sem roteador, Gateway no centro geométrico — máx. 50 m por lado);
    - **Galpão → Sede (300 m a 2,5 km):** **`LoRa SX1276 915 MHz (AU915 — ANATEL Res. 680/2017)`** com antena 5 dBi acima da cumeeira, vencendo o relevo do Terceiro Planalto Paranaense;
    - **Resiliência local:** Gateway com `MicroSD` + `RTC DS3231` + `OLED` + **Nobreak 600 VA** + **Sirene 120 dB**.
- **Fala sugerida:**
  > *"Na zona rural do Oeste do Paraná, os aviários frequentemente ficam em cotas mais baixas que a sede da propriedade, onde o Wi-Fi não chega e a internet oscila. Baseados no estudo de propagação RF de Nunes et al., mantivemos o ESP-NOW apenas em visada curta sob o forro interno e adotamos LoRa 915 MHz na faixa legal brasileira AU915 para cruzar telhados e mata até a sede — sempre com gravação offline em MicroSD e sirene local de 120 dB."*

---

### Slide 08 — Metodologia de Calibração Instrumental e Validação em Python *(1,5 min)*
- **Visual sugerido:** Fluxo metodológico de [`docs/05-metodologia-calibracao-validacao.md`](05-metodologia-calibracao-validacao.md) + gráfico [`calibracao/graficos/01-calibracao-bme280-temp-ur.svg`](../calibracao/graficos/01-calibracao-bme280-temp-ur.svg).
- **Conteúdo do slide:**
  - **Protocolos de bancada rastreáveis:**
    - `BME280`: câmara climática/banho comparativo ($T$) e **soluções salinas saturadas ASTM E104** ($\text{MgCl}_2$ `32,8%`, $\text{NaCl}$ `75,3%`, $\text{K}_2\text{SO}_4$ `97,3%`) para $UR$;
    - `MQ-135` / `MQ-137`: *burn-in* obrigatório de **48 h** + câmara selada com padrão de $\text{NH}_3$ sob variações controladas de $T$ e $UR$;
    - `YF-S201` e `HX711`: calibração gravimétrica (cronômetro + proveta/balança) e massas padrão conhecidas.
  - **Pipeline reproduzível:** [`calibracao/calibracao_sensores.py`](../calibracao/calibracao_sensores.py) (Python puro, zero dependências externas) — ajusta MQO linear e multivariado, calcula $R^2$, RMSE, MAE, MAPE e gera automaticamente os gráficos SVG e o JSON com as equações prontas para o `config_setpoints.h`.
  - **Transparência metodológica:** os resultados numéricos da Fase 1 validam o pipeline com um **dataset sintético de bancada explicitamente rotulado** (`dados_bancada_exemplo.csv`), pronto para receber os dados reais da UTFPR Medianeira na Onda 1.
- **Fala sugerida:**
  > *"Este é o coração da disciplina TCA29. Em vez de confiar cegamente no valor cru da biblioteca do sensor, estruturamos um protocolo completo de calibração — incluindo pontos fixos de umidade por sais saturados conforme a norma ASTM E104 e um pipeline reproduzível em Python puro que calcula regressão, métricas de erro e exporta as equações direto para o firmware. Faço questão de deixar transparente: os números que apresento a seguir foram obtidos em um conjunto sintético de bancada criado para validar o algoritmo e o fluxo metrológico, ainda antes dos ensaios físicos em laboratório."*

---

### Slide 09 — Resultados do Pipeline de Compensação: Ganhos de Exatidão *(1,5 min)*
- **Visual sugerido:** Gráficos [`calibracao/graficos/02-calibracao-mq135-compensacao-tur.svg`](../calibracao/graficos/02-calibracao-mq135-compensacao-tur.svg) e [`calibracao/graficos/03-calibracao-hcsr04-compensacao-termica.svg`](../calibracao/graficos/03-calibracao-hcsr04-compensacao-termica.svg) + tabela consolidada de [`calibracao/relatorio_calibracao_exemplo.json`](../calibracao/relatorio_calibracao_exemplo.json).
- **Conteúdo do slide *(dados sintéticos de bancada — validação do pipeline)*:**

| Sensor / Grandeza | Antes ($R^2$ / RMSE) | Depois ($R^2$ / RMSE) | Redução RMSE | Modelo Embarcado no Firmware |
| :--- | :---: | :---: | :---: | :--- |
| **`BME280` — Temperatura** | `0,9943` / `0,88 °C` | **`0,9997` / `0,19 °C`** | **−78,0%** | $T_{\text{cal}} = 0{,}98748\,T - 0{,}4837$ |
| **`BME280` — Umidade** | `0,9767` / `3,38 %` | **`0,9998` / `0,35 %`** | **−89,7%** | $UR_{\text{cal}} = 1{,}03755\,UR + 0{,}9953$ |
| **`MQ-135` — $\text{NH}_3$ (comp. $T$/$UR$)** | `0,6292` / `10,08 ppm` | **`0,9859` / `1,97 ppm`** | **−80,5%** | $k_{T/UR} = e^{-0{,}01409(T-20)-0{,}00684(UR-65)}$ |
| **`HC-SR04` — Silo ($v_{\text{som}}(T)$)** | `0,9974` / `3,71 cm` | **`0,99997` / `0,41 cm`** | **−88,9%** | $v = 331{,}3 + 0{,}606\,T$ + ajuste offset |
| **`YF-S201` — Vazão Água** | `0,9795` / `1,02 L/min` | **`0,9995` / `0,17 L/min`** | **−83,7%** | $Q = 0{,}14321\,f + 0{,}1449$ (`419 pls/L`) |
| **`HX711` — Balança** | — | **`0,999998` / `2,11 g`** | MAPE `0,15%` | $m = (\text{counts} - 638{,}9)/428{,}449$ |

- **Destaque de impacto prático:** no verão (`32 °C / 75% UR`), a calibração do `BME280` reduz o erro no **ITU** de `+0,58` para `−0,13`; no `MQ-135`, ignorar temperatura e umidade gera erro médio de **36,3%** (falso alarme ou omissão de ventilação).
- **Fala sugerida:**
  > *"Os gráficos mostram por que a compensação de interferentes muda completamente o comportamento de sensores baratos. No MQ-135, sem compensar temperatura e umidade, o $R^2$ cai para 0,63 e o erro médio ultrapassa 36% — o que tornaria o acionamento de ventilação inviável. Ao introduzir a correção exponencial multivariada $k_{T/UR}$ usando os dados do BME280 ao lado, o RMSE cai mais de 80% no ensaio sintético. O mesmo vale para o ultrassom no topo de um silo metálico a 45 °C no verão do Oeste do Paraná: corrigir a velocidade do som pela temperatura elimina quase 10 cm de erro máximo."*

---

### Slide 10 — Firmware ESP32 e Controle Automático em Malha Fechada *(1,5 min)*
- **Visual sugerido:** Diagrama da máquina de estados + tabela resumida de `SETPOINTS_SEMANA` ([`firmware/avisense_oestepr/config_setpoints.h`](../firmware/avisense_oestepr/config_setpoints.h)) + captura do circuito no Wokwi ([`firmware/wokwi/README.md`](../firmware/wokwi/README.md)).
- **Conteúdo do slide:**
  - **Tabela zootécnica (1ª a 6ª semana):** $T_{\text{alvo}}$ cai progressivamente de **`32,0 °C` (Sem. 1)** para **`20,5 °C` (Sem. 6)**; fotoperíodo evolui (`23 h → 20 h → 18 h → 20 h`); ventilação mínima cresce de `45 s/300 s` para `180 s/300 s`.
  - **Regras de controle e proteção embarcada (`avisense_oestepr.ino`):**
    - Média móvel (10 amostras ADC) + mediana de 5 pings no ultrassom;
    - **Exaustão gradual PWM (`LEDC 25 kHz`, 30%–100%)** em vez de liga-desliga brusco;
    - **Histerese** (`0,8 °C`, `5% UR`, `3 ppm NH3`) + anti-curto-ciclo (`15 s`) nos relés;
    - **Nebulização pulsada (`20 s ON / 40 s OFF`)**, **bloqueada automaticamente nas semanas 1–2** (risco de hipotermia) e quando **`UR ≥ 80%`** (evita cama encharcada);
    - **Watchdog de hardware (`15 s`)** + **`ESTADO_FAIL_SAFE`** automático após 3 leituras inválidas consecutivas;
    - Pronto para simulação online no **Wokwi** (`AVISENSE_WOKWI_MODE 1`) e validado localmente via compilação C++17 com *mocks* determinísticos.
- **Fala sugerida:**
  > *"Todo esse conhecimento metrológico e zootécnico foi traduzido em firmware C++ modular para o ESP32. Em vez de um único limiar fixo, a máquina de estados acompanha as seis semanas de vida do frango de corte com travas críticas: bloqueia a nebulização para pintainhos nas duas primeiras semanas e também acima de 80% de umidade relativa — onde molhar o ar só piora a sensação térmica. O firmware ainda inclui um modo Wokwi que permite simular todos os cenários sem hardware físico."*

---

### Slide 11 — Arquitetura do Dashboard IoT Interativo (Zero CDN) *(0,5 min)*
- **Visual sugerido:** Captura limpa da tela principal do [`docs/index.html`](index.html) apontando as 6 abas e os controles de simulação.
- **Conteúdo do slide:**
  - **100% nativo (HTML5 + CSS3 + JS + SVG):** sem bibliotecas externas nem CDN — abre offline em qualquer computador da granja ou laboratório UTFPR e pode ser publicado direto no GitHub Pages.
  - **6 módulos integrados:**
    1. *Telemetria & Controle 24h* (9 KPIs, gráficos SVG interativos, atuadores e payload JSON MQTT);
    2. *Circuitos SVG & Pinagem* (4 esquemas ampliáveis + mapa de GPIOs);
    3. *Calibração & Compensação* (tabela de métricas + **2 calculadoras interativas** `MQ-135` e `HC-SR04`);
    4. *Custos BOM & Payback* (3 tiers + simulador financeiro VPL/TIR);
    5. *Oeste do Paraná (Cfa)* (mapa vetorial georreferenciado + filtro das 3 ondas);
    6. *Progresso (15 Ciclos)*.
- **Fala sugerida:**
  > *"Antes de entrar nos custos e na análise crítica, vamos fazer uma demonstração rápida ao vivo do Dashboard IoT que construímos com a mesma lógica de controle do firmware ESP32."*

---

### Slide 12 — Demonstração ao Vivo: Dashboard IoT (+ Opcional Wokwi) *(3,5 min)*
- **Visual sugerido:** Troca de janela para o navegador com [`docs/index.html`](index.html) aberto localmente (ou via GitHub Pages). *(Seguir exatamente o roteiro passo a passo da Seção 3 abaixo).*
- **Ações-chave ao vivo (4 cenas em 3,5 minutos):**
  1. **Cena 1 — Onda de Calor Úmida (Verão Santa Helena, 5ª/4ª Sem., 14:00):** mostrar exaustão indo a `100% PWM` e **nebulização travada** quando $UR \ge 80\%$ + JSON MQTT pronto para broker;
  2. **Cena 2 — Acúmulo de Gases no Inverno (Cascavel/Céu Azul):** mostrar $\text{NH}_3$/$\text{CO}_2$ sobrepondo o conforto térmico para forçar ventilação mínima/exaustão;
  3. **Cena 3 — Falha do `BME280` → `ESTADO_FAIL_SAFE`:** provar visualmente que o sistema corta aquecimento/nebulização e mantém ventilação segura (`60% PWM`);
  4. **Cena 4 — Aba *Calibração* (Calculadora `MQ-135` T/UR) + Aba *Circuitos SVG* (Zoom no esquema do nó).**
- **Fala sugerida:**
  > *"Observem aqui na aba de Telemetria: estamos no verão do Oeste do Paraná às 14h. Ao injetar uma Onda de Calor Úmida com umidade acima de 80%, o controlador leva o exaustor PWM a 100%, mas bloqueia deliberadamente a nebulização para não encharcar a cama. Agora, se simularmos três falhas seguidas no BME280, o sistema entra imediatamente em modo Fail-Safe: corta cargas perigosas e garante ventilação de sobrevivência. E aqui na aba de Calibração, movimentando apenas temperatura e umidade no slider do MQ-135, vemos na hora o tamanho do erro que existiria sem a compensação multivariada."*

---

### Slide 13 — Levantamento de Custos (BOM 3 Níveis), TCO e Viabilidade Financeira *(1,5 min)*
- **Visual sugerido:** Gráfico de barras da Anatomia do CAPEX Nível 3 + tabela de cenários de Payback/VPL ([`docs/04-custos-bom-viabilidade.md`](04-custos-bom-viabilidade.md)).
- **Conteúdo do slide:**
  - **3 Níveis de Implantação (51 itens cotados no Brasil, 2025/2026):**
    - **Nível 1 — Bancada Didática TCA29:** **R$ 271,00** (R$ 199,50–389,00)
    - **Nível 2 — Nó Piloto de Campo (IP65 + EMI + Relés + PWM):** **R$ 575,00** *(upgrade gases `MQ-137` + `MH-Z19B`: **R$ 902,00**)*
    - **Nível 3 — Galpão Comercial 100 m (4 nós + Gateway LoRa + Nobreak + DPS):** **R$ 3.198,00** (R$ 2.374–4.317)
  - **Achado central de engenharia de custos:** **63,0% do Nível 3 (R$ 2.014)** vai para **confiabilidade rural** (NBR 5410, nobreak, DPS, IP65/ePTFE, EMI, LoRa) e apenas **37,0% (R$ 1.184)** para sensores/MCUs.
  - **Comparativo comercial:** **−51%** vs. nacional avançado (R$ 6.500) e **−87%** vs. *Dark House* top-tier (R$ 25.000).
  - **OPEX & TCO (Embrapa CIAS PR — 19.500 aves, 6,28 lotes/ano):** OPEX = **R$ 439,15/ano** (inclui troca bienal dos MOX e bateria trienal) → **TCO = R$ 0,0123/ave (1,23 centavo por frango)**.
  - **Retorno *(cenários simulados de sensibilidade, TMA 12% a.a., 3 anos)*:**
    - **C1 Conservador (Produtor):** Payback **14,3 meses** | VPL **+R$ 3.248** | TIR **65,4% a.a.**
    - **C3 Cooperativa (Cadeia):** Payback **2,0 meses (~1,1 lote)** | VPL **+R$ 42.710** | TIR **595,9% a.a.**
    - **C4 Evento Agudo (evitar perda de 3% = 585 aves numa tarde):** economiza **R$ 6.728** na cadeia (**2,1× o CAPEX total em um único evento**).
- **Fala sugerida:**
  > *"Um erro frequente em projetos IoT é orçar apenas placa e sensor em protoboard por R$ 60. Quando fazemos a engenharia séria para um galpão de 100 metros, o CAPEX médio chega a R$ 3.198 — sendo 63% investidos em proteção elétrica, IP65, nobreak e rádio LoRa. Mesmo incluindo a reposição bienal dos sensores químicos no OPEX, o custo total cai para apenas 1,23 centavo por ave produzida. Sob a ótica de uma cooperativa que arca com ração e pintainhos, os cenários simulados na base da Embrapa CIAS apontam retorno próximo de um único lote."*

---

### Slide 14 — Estratégia de Implantação no Oeste do Paraná (Clima Cfa e 3 Ondas) *(1,0 min)*
- **Visual sugerido:** Mapa georreferenciado [`docs/img/mapa-oeste-parana-avicultura.svg`](img/mapa-oeste-parana-avicultura.svg) ocupando 60% do slide + quadro das 3 ondas ([`docs/06-regioes-oeste-parana.md`](06-regioes-oeste-parana.md)).
- **Conteúdo do slide:**
  - **Desnível altitudinal de 523 m** em clima **Köppen *Cfa*** (`19–21 °C`, `1.600–1.900 mm/ano`):
    - **Extremo quente/úmido:** Santa Helena (`258 m`), São Miguel (`312 m`), Palotina (`338 m`) → estresse de bulbo úmido;
    - **Extremo frio/geadas (mPa):** Céu Azul (`620 m`) e Cascavel (`781 m`) → risco de condensação e $\text{NH}_3$/$\text{CO}_2$ no inverno.
  - **Ecossistema cooperativo:** Lar (sede Medianeira, >1 mi aves/dia), C.Vale (Palotina, 600–650 mil/dia), Copacol (Cafelândia, 360–400 mil/dia), Frimesa, Coopavel, Copagril e BRF.
  - **Escalonamento multicritério (11 municípios em 12 meses):**
    - **Onda 1 (Meses 1–4, 0–18 km UTFPR):** Medianeira (`4,60`), Matelândia (`4,45`), São Miguel do Iguaçu (`4,40`) — bancada + 2 galpões pareados AC vs. ANC;
    - **Onda 2 (Meses 5–8, contraste *Cfa*):** Cascavel (`4,20`), Toledo (`4,20`), Santa Helena (`4,15`), Céu Azul (`3,90`);
    - **Onda 3 (Meses 9–12, escala cooperativa):** Palotina (`3,80`), Marechal Cândido Rondon (`3,70`), Assis Chateaubriand (`3,60`), Nova Aurora (`3,55`).
- **Fala sugerida:**
  > *"Usando o câmpus Medianeira como hub, desenhamos um plano em três ondas sobre 11 municípios que cobrem mais de 500 metros de desnível altitudinal. Começamos na Onda 1 a menos de 20 minutos da UTFPR — Medianeira, Matelândia e São Miguel — para acompanhar calibração semanalmente; depois levamos o sistema para os dois extremos térmicos na Onda 2 — calor úmido às margens do Lago de Itaipu em Santa Helena e inverno frio em Cascavel e Céu Azul — antes da transferência às cooperativas na Onda 3."*

---

### Slide 15 — Análise Crítica Honesta: Limitações Instrumentais e de Escopo *(1,0 min)*
- **Visual sugerido:** Lista estruturada em 4 blocos de risco real extraída da Seção 2 de [`docs/09-analise-critica-limitacoes.md`](09-analise-critica-limitacoes.md).
- **Conteúdo do slide:**
  - **Química MOX (`MQ-135`/`137`):** sensibilidade cruzada ($\text{H}_2\text{S}$, fumaça, desinfetantes), **envenenamento irreversível por siloxanos (silicone acético proibido!)** e incerteza real em campo estimada em **$\pm 15\text{–}25\%$** → uso operacional, **não** substitui analisador eletroquímico para laudo legal.
  - **Armadilhas específicas:** `MH-Z19B` subestima até `−800 ppm` se o **`ABC`** ficar ligado no inverno; `BH1750` segue curva fotópica humana ($555\text{ nm}$), não a visão tetracromática das aves (*gallilux*); `YF-S201` acumula biofilme e perde partida em baixa vazão na 1ª semana; cone/funil de ração gera $\pm 8\text{–}15\%$ no silo.
  - **Bioclimatologia e eletrônica:** ITU (Thom, 1959) ignora velocidade do ar (*wind-chill*) e radiação (evolução futura: **ITGU** + sensor diferencial de pressão); ADC 12 bits do ESP32 exige `eFuse` e média móvel (ou `ADS1115` externo).
  - **Estágio atual:** engenharia detalhada + simulação + bancada sintética → **validação em lote vivo de 42 dias é etapa da Onda 1**; posicionamento comercial realista em ***retrofit* de galpões convencionais** e **auditoria paralela em *Dark Houses*** (sem violar garantia).
- **Fala sugerida:**
  > *"Em pós-graduação, declarar os limites do sistema é tão importante quanto mostrar o que funciona. Nosso sensor MOX tem incerteza de campo na casa de 15 a 25% e serve para controle operacional, não para laudo ambiental. Proibimos silicone acético na vedação porque siloxanos envenenam irreversivelmente a camada de SnO₂. Também reconhecemos que o ITU clássico não captura o efeito do vento de um galpão túnel e que, até o momento, nossa validação é sintética e simulada — faltando o ensaio em aves vivas na Onda 1."*

---

### Slide 16 — Engenharia de Confiabilidade: Matriz FMEA de Campo (16 Modos) *(1,0 min)*
- **Visual sugerido:** Gráfico comparativo **RPN Inicial vs. RPN Residual** (Top 10 modos) + destaques dos 5 maiores riscos de [`docs/09-analise-critica-limitacoes.md`](09-analise-critica-limitacoes.md).
- **Conteúdo do slide:**
  - **Avaliação IEC 60812 (16 modos de falha, $\text{RPN} = S \times O \times D$ — *design FMEA*):**
    - **Antes das mitigações:** **8 Críticos** ($\ge 200$) + **8 Altos**; **RPN médio = `227,1`**;
    - **Após mitigações do AviSense-OestePR:** **0 Críticos**, **0 Altos**, **2 Moderados** (`F01 Energia = 63` e `F06 MQ-135 = 60`), **14 Baixos**; **RPN médio = `32,2` (−85,8%)**.
  - **Top 4 reduções mais críticas:**
    - `F01` Queda de energia rural: `420 → 63` (−85,0%) via Nobreak + Sirene 120 dB + LoRa;
    - `F07` `MH-Z19B` `ABC ON` no inverno: `343 → 30` (−91,3%) via comando `0x79 0x00` no boot;
    - `F06` Deriva/erro `MQ-135`: `336 → 60` (−82,1%) via $R_L$ correto + comp. $T$/$UR$ + `MQ-137` + troca bienal;
    - `F02` Relé de aquecimento colado: `320 → 24` (−92,5%) via termostato bimetálico $38\,^\circ\text{C}$ em série.
- **Fala sugerida:**
  > *"Aplicamos uma matriz FMEA de projeto com 16 modos de falha reais do Oeste do Paraná. Sem mitigações, tínhamos 8 modos críticos — liderados por queda de energia rural, erro silencioso do ABC do sensor de CO₂ e travamento do relé de aquecimento. As proteções elétricas, metrológicas e de firmware reduziram o RPN médio em 85,8%, eliminando todos os modos críticos e altos e deixando em evidência os dois riscos que exigem vigilância contínua: energia rural e deriva química MOX."*

---

### Slide 17 — Manutenção no Vazio Sanitário e Segurança IoT em Camadas *(0,75 min)*
- **Visual sugerido:** Fluxograma de **Defesa em Profundidade (Camadas 0 a 4)** + linha do tempo do ciclo `43 dias de lote + 10–14 dias de vazio sanitário` ([`docs/09-analise-critica-limitacoes.md`](09-analise-critica-limitacoes.md)).
- **Conteúdo do slide:**
  - **Manutenção sincronizada ao vazio sanitário (~6,28 lotes/ano):**
    - *Pré-lavagem:* içar nós ao forro e encaixar **tampas estanques** (zero jato de alta pressão ou desinfetante nos sensores);
    - *Pós-desinfecção (48 h antes do alojamento):* limpar `BH1750`, inspecionar membrana **ePTFE**, *burn-in* + `CAL_R0`, zero manual `400 ppm` do `MH-Z19B`, tara `HX711`, teste da chave `M/0/A`, nobreak e sirene;
    - *Semestral / Bienal / Trienal:* filtro Y + gravimetria `YF-S201` (3 lotes); troca `MQ-135`/`137` (2 anos); bateria nobreak (3 anos).
  - **Segurança cibernética *Safety-First* (5 camadas):**
    - **Nuvem/Dashboard estritamente somente leitura** (jamais comanda relés pela internet);
    - **OTA proibido durante lote ativo** (somente vazio sanitário com *rollback*);
    - `ESP-NOW` com criptografia CCMP + lista branca MAC; `Mosquitto` com `allow_anonymous false`, ACL por tópico e TLS `8883` + VLAN IoT isolada.
- **Fala sugerida:**
  > *"Um sistema só sobrevive na granja se respeitar a rotina do produtor. Por isso, amarramos toda a manutenção ao vazio sanitário entre lotes — com proteção estanque antes da lavagem e recalibração rápida antes do novo alojamento. Na segurança cibernética, adotamos uma regra de ouro: a nuvem apenas observa e alerta; ninguém pela internet pode desligar um exaustor ou ligar um aquecedor sobre 19 mil aves."*

---

### Slide 18 — Síntese da Fase 1 e Próximos Passos (Fase 2 + Onda 1 UTFPR) *(0,75 min)*
- **Visual sugerido:** Linha do tempo dividida em **Entregue na Fase 1 (Ciclos 01–10)** à esquerda e **Em Desenvolvimento na Fase 2 (Ciclos 11–15) + Validação Presencial** à direita.
- **Conteúdo do slide:**
  - **Consolidado na Fase 1 (Ciclos 01–10):** 9 documentos técnicos completos, 4 circuitos SVG pino a pino, 4 gráficos de calibração SVG + script Python, mapa georreferenciado SVG, BOM 51 itens (CSV), firmware ESP32 + Wokwi, Dashboard IoT zero-CDN e roteiro de defesa.
  - **Agenda imediata — Fase 2 (Ciclos 11–15):**
    - **Ciclo 11:** **TinyML embarcado (MLP 4–8–3)** em Python + exportação C++ (`modelo_tinyml.h`);
    - **Ciclo 12:** **Simulação dinâmica de lote completo (42 dias)** — AC vs. ANC no clima *Cfa* (energia/água);
    - **Ciclo 13:** **Infraestrutura IoT pronta para deploy** (`Docker` Mosquitto + Node-RED + JSON Schema + simulador);
    - **Ciclo 14:** **Projeto mecânico de campo** (Enclosure IP65, ePTFE, DPS e **Planta Baixa 100 m × 12 m**);
    - **Ciclo 15:** **Dashboard IoT v2.0** + **Artigo Técnico-Científico PPGTCA (ABNT)**.
  - **Etapa experimental presencial:** bancada física na UTFPR Medianeira (Nível 1, R$ 271) seguida da **Onda 1** em galpões pareados (AC vs. ANC) em Medianeira/Matelândia.
- **Fala sugerida:**
  > *"Encerramos a Fase 1 com uma base de engenharia totalmente aberta, documentada e auditável no GitHub. Nas próximas rodadas da Fase 2 avançaremos para TinyML embarcado no ESP32, simulação térmica de 42 dias, stack Docker MQTT/Node-RED, planta baixa de instalação de campo e a redação do artigo técnico no padrão do PPGTCA — deixando o terreno pronto para a validação física em bancada aqui na UTFPR Medianeira. Muito obrigado e fico à disposição para as perguntas da banca."*

---

## 3. Roteiro Passo a Passo de Demonstração ao Vivo (3,5 a 5 Minutos)

### 3.1 Preparação Pré-Apresentação (5 minutos antes da aula)
1. Abrir [`docs/index.html`](index.html) **diretamente de uma pasta local clonada** no navegador (Chrome/Edge/Firefox) — elimina 100% do risco de queda da internet do auditório, pois o dashboard tem **zero dependências externas/CDN**.
2. Manter uma segunda aba opcional pronta com o projeto no **Wokwi** (`AVISENSE_WOKWI_MODE 1`, conforme [`firmware/wokwi/README.md`](../firmware/wokwi/README.md)) caso algum professor peça para ver o código C++ executando em tempo real.
3. Ajustar o zoom do navegador para **90% ou 100%** (resolução projetor 1920×1080 ou 1366×768) e testar o botão `Copiar JSON` e o modal de zoom dos SVGs.

### 3.2 Sequência Exata de Cliques no Dashboard IoT (`docs/index.html`)

| Passo | Aba / Controle Exato no Dashboard | O que Mostrar à Banca | Mensagem Técnica de TCA29 |
| :---: | :--- | :--- | :--- |
| **1** | Aba **`Telemetria & Controle 24h`** → `Semana = 4ª Semana`, `Estação = Verão Quente/Úmido`, `Hora = 14:00` | Mostrar os 9 cards KPI, a banda verde de termoneutralidade (`22,5–26,0 °C`) nos gráficos SVG 24h e o estado nominal dos atuadores. | Apresentar a integração multiparâmetro ($T$, $UR$, ITU, $\text{NH}_3$, $\text{CO}_2$, lux, silo, água) espelhando `config_setpoints.h`. |
| **2** | Em `Evento / Falha Injetada`, selecionar **`Onda de Calor Úmida (+7,5 °C • UR ≥ 81%)`** | Apontar imediatamente o badge vermelho no topo, **Exaustor PWM em `100%`** e **Nebulização `BLOQUEADA (UR ≥ 80%)`** no painel de atuadores + alerta no Log. | Demonstrar decisão baseada em psicrometria real do Oeste PR (Lago de Itaipu): nebulizar com $UR > 80\%$ encharca a cama e piora o conforto. |
| **3** | Trocar `Estação = Inverno Frio / mPa` e selecionar **`Acúmulo de Gases Inverno (+16 ppm NH₃ • +1350 ppm CO₂)`** | Mostrar que, mesmo com temperatura controlada/fria, o controlador sobrepõe a malha térmica e força **ventilação/exaustão por demanda gasosa**. | Conectar diretamente ao problema de Timbola (UTFPR, 2026) no inverno de Cascavel/Céu Azul. |
| **4** | Selecionar **`Falha Sensor BME280 (3 leituras inválidas → FAIL-SAFE)`** | Mostrar o estado **`FAIL-SAFE`**: Aquecimento `OFF`, Nebulização `OFF`, Ventilação Mínima `ON` + PWM `60%` + payload JSON MQTT com `"fail_safe": true`. | Comprovar a arquitetura *Safety-First* do firmware antes de qualquer dependência de rede ou nuvem. |
| **5** | Clicar em **`↺ Resetar Normal`** e abrir a aba **`Calibração & Compensação`** | Movimentar os sliders da **Calculadora Interativa `MQ-135`** (`T = 36 °C`, `UR = 85%`, `Rs/R0 = 1,05`) e da **Calculadora `HC-SR04`** (`T_silo = 48 °C`). | Tornar tangível o ganho analítico do Ciclo 05 (redução de ~80% no RMSE) em menos de 30 segundos. |
| **6** | Passagem rápida (15 s cada) pelas abas **`Circuitos SVG & Pinagem`** (clicar em um SVG para abrir o modal ampliado), **`Custos BOM & Payback`** (alternar `C1` → `C3`) e **`Oeste do Paraná (Cfa)`** (filtrar `Onda 1`). | Evidenciar que engenharia elétrica, economia (Embrapa CIAS) e geografia regional estão integradas em um único artefato aberto. | Fechar a demonstração com credibilidade interdisciplinar (computação + instrumentação + agronegócio). |

### 3.3 Bônus Opcional na Arguição: Demonstração Wokwi (1 minuto)
Se a banca perguntar pelo código embarcado rodando:
- Abrir a aba do Wokwi com `avisense_oestepr.ino` + `config_setpoints.h` (`AVISENSE_WOKWI_MODE 1`) + `diagram.json`;
- Enviar `SEM=1` no Serial Monitor e baixar o `dht_ambiencia` para `28 °C` → `relay_aquec` liga;
- Subir para `35,5 °C` → `led_pwm_exaustor` acende gradualmente, enquanto `relay_nebuliz` permanece desligado (`nebulizacao_permitida = false`);
- Enviar `SEM=5` e subir `pot_mq135` acima de `70%` → `ESTADO_EMERGENCIA_GAS` no JSON Serial.

---

## 4. Banco de Respostas a Perguntas Prováveis da Banca / Professores (12 Q&As)

### Q1. *“Sensores da família MQ (`MQ-135`/`MQ-137`) têm alta deriva e sensibilidade cruzada. Eles são realmente confiáveis para um aviário?”*
**Resposta objetiva:** Não são confiáveis se usados de forma ingênua (com resistor $R_L = 1\text{ k}\Omega$ de fábrica, sem *burn-in* e sem compensação de $T$/$UR$), onde o erro facilmente passa de 35–100%. No *AviSense-OestePR*, reduzimos esse problema com cinco camadas: (1) troca de $R_L$ para $20\text{–}47\text{ k}\Omega$ e *burn-in* de 48 h; (2) compensação multivariada $k_{T/UR}$ usando o `BME280` local; (3) uso do **`MQ-137`** (mais seletivo a $\text{NH}_3$) no nó central crítico junto a um **`MH-Z19B` NDIR** dedicado para $\text{CO}_2$; (4) recalibração de $R_0$ no vazio sanitário e troca bienal já prevista no OPEX (R$ 93/ano). Mesmo assim, declaramos honestamente no Doc 09 uma incerteza de campo estimada em **$\pm 15\text{–}25\%$**: o sistema é adequado para **tendência operacional e disparo de ventilação mínima**, mas **não substitui** células eletroquímicas calibradas para laudos ambientais/legais.

### Q2. *“Os resultados de calibração do Ciclo 05 (redução de 80% no RMSE) são de experimentos reais em laboratório?”*
**Resposta objetiva:** Não — e fazemos questão de rotular isso explicitamente em todos os arquivos (`dados_bancada_exemplo.csv`, JSON, gráficos SVG e dashboard). O conjunto atual é um **dataset sintético de bancada** construído a partir dos modelos físicos e dos *datasheets* dos sensores para **desenvolver, depurar e validar matematicamente o pipeline Python (`calibracao_sensores.py`)** e a integração dos coeficientes no firmware C++. A coleta experimental real com soluções salinas ASTM E104 e instrumentos de referência rastreáveis RBC/Inmetro está planejada exatamente como primeira atividade da **Onda 1** na UTFPR Medianeira (bancada Nível 1 de R$ 271).

### Q3. *“Por que vocês usaram o ITU de Thom (1959) se em galpões túnel a velocidade do ar (*wind-chill*) e a radiação do telhado alteram muito a sensação térmica?”*
**Resposta objetiva:** Excelente observação — essa é uma das limitações que registramos explicitamente na Seção 2.2 do Doc 09. Adotamos o ITU de Thom nesta primeira arquitetura por ser amplamente padronizado na literatura avícola (incluindo nossa referência âncora USP/2024) e calculável diretamente a partir de $T$ e $UR$ do `BME280` sem encarecer o nó básico. Reconhecemos que a $2{,}5\text{ m/s}$ de vento a sensação térmica pode ser $4\text{–}6\,^\circ\text{C}$ menor. Como evolução natural sem alterar a arquitetura, o `DS18B20` já cabeado no projeto pode operar dentro de um globo negro de $15\text{ cm}$ para computar o **ITGU**, somado a um sensor diferencial de pressão estática (`SDP810` / `MPXV7002DP`) para estimar a velocidade do ar.

### Q4. *“O projeto se diz de baixo custo, mas o Nível 3 custa R$ 3.198. Por que não ficou em R$ 300?”*
**Resposta objetiva:** Porque R$ 271 é o custo da **bancada didática (Nível 1)** para laboratório, onde não há poeira de cama, amônia corrosiva, lavagem com jato de alta pressão, ruído eletromagnético de motores trifásicos nem distância de 100 metros + 1 km até a sede. No **Nível 3** (galpão comercial completo com 4 nós distribuídos), **63% do CAPEX (R$ 2.014)** vai para confiabilidade de campo — nobreak 600 VA, 2× DPS Classe II, caixas IP65 + membrana ePTFE, fontes isoladas, proteções EMI e rádio LoRa 915 MHz. Ainda assim, R$ 3.198 é **51% mais barato** que um controlador nacional intermediário e **87% mais barato** que um *Dark House* top-tier, resultando em um TCO de apenas **1,23 centavo por ave**.

### Q5. *“Qual é o risco específico do sensor NDIR `MH-Z19B` no inverno do Oeste do Paraná?”*
**Resposta objetiva:** O `MH-Z19B` sai de fábrica com o algoritmo **`ABC` (*Automatic Baseline Correction*)** ativado, que assume que o menor valor lido em 24 horas equivale a `400 ppm` (ar externo). Em um galpão fechado durante uma frente fria em Cascavel ou Céu Azul, o $\text{CO}_2$ pode ficar continuamente acima de `1.200 ppm` por dias; com o `ABC` ligado, o sensor desloca o zero interno e passa a subestimar o gás em até **`−800 ppm`** de forma silenciosa (`F07` na nossa FMEA, RPN inicial `343`). Nossa mitigação é obrigatória no firmware: enviar o comando UART `0x79 0x00` (`ABC OFF`) em todo boot e fazer calibração manual de zero (`400 ppm`) no vazio sanitário com o galpão aberto.

### Q6. *“O que acontece se o ESP32 travar, o sensor `BME280` falhar ou a internet cair durante uma onda de calor de 38 °C em Santa Helena?”*
**Resposta objetiva:** O projeto segue o princípio *Safety-First* em camadas: (1) o controle local no Nó 3 **nunca depende de Wi-Fi, MQTT ou nuvem**; (2) se o `BME280` retornar 3 leituras inválidas ou fora de faixa (`-5..60 °C`, `5..100% UR`), o firmware entra em **`ESTADO_FAIL_SAFE`**, cortando aquecimento/nebulização e fixando ventilação segura (`60% PWM`); (3) se o ESP32 travar, o **Watchdog de hardware (15 s)** reinicia a placa com relés em estado seguro; (4) no pior cenário físico, o aquecimento tem um **termostato bimetálico mecânico de 38 °C em série**, o painel tem chave física **`Manual / 0 / Automático`** e o Gateway alimentado por **Nobreak 600 VA** dispara **sirene local de 120 dB** e alerta via **`LoRa 915 MHz`** até a sede.

### Q7. *“Como os sensores eletrônicos sobrevivem à lavagem com alta pressão e aos desinfetantes do vazio sanitário?”*
**Resposta objetiva:** Sensores abertos não sobrevivem — esse é o modo de falha `F05` da nossa FMEA (`RPN 240`). Por isso combinamos projeto mecânico (caixa **IP65**, prensa-cabos `PG9` na face inferior com *drip loop*, verniz *conformal coating* na PCB e **membrana hidrofóbica ePTFE** sobre o `BME280`) com um procedimento operacional obrigatório no vazio sanitário: antes da retirada da cama e lavagem, o produtor **iça os nós ao forro** pelo cabo de aço e encaixa **tampas estanques** sobre as câmaras de sensores, removendo-as somente após a secagem e ventilação total do galpão (48 h antes do próximo alojamento).

### Q8. *“Por que o `BME280` precisa de `Forced Mode` e de verificação do `chip_id`?”*
**Resposta objetiva:** Dois motivos práticos de instrumentação: primeiro, em *Normal Mode* contínuo de alta taxa, o próprio circuito interno do `BME280` sofre **autoaquecimento**, introduzindo viés positivo de $+0{,}5\text{ a }+1{,}5\,^\circ\text{C}$ (e reduzindo artificialmente a UR medida); o *Forced Mode* desperta o sensor apenas na janela de amostragem de 5 s e o coloca em *sleep* no restante do tempo. Segundo, há forte incidência no mercado brasileiro de módulos vendidos como `BME280` que na verdade trazem o **`BMP280`** (sem umidade); verificar `chip_id == 0x60` (`BMP280` retorna `0x58`) impede erro silencioso na montagem.

### Q9. *“O sensor `BH1750` mede adequadamente a iluminação percebida por frangos de corte?”*
**Resposta objetiva:** Parcialmente — e isso também está documentado no Doc 09. O `BH1750` é calibrado para a curva fotópica do olho humano $V(\lambda)$ (pico em $555\text{ nm}$), enquanto as aves possuem visão tetracromática com maior sensibilidade no azul/UV próximo e no vermelho (*gallilux* / *clux*). Portanto, o `BH1750` não serve para comparar espectros de lâmpadas diferentes como se fosse um espectrorradiômetro, mas é plenamente válido e muito superior ao `LDR` para **garantir repetibilidade de fotoperíodo e intensidade operacional** mantendo-se o mesmo modelo de luminária LED no galpão.

### Q10. *“Por que uma cooperativa como Lar, C.Vale ou Copacol aceitaria testar um sistema acadêmico sem homologação industrial?”*
**Resposta objetiva:** Porque não propomos substituir o controlador comercial de um *Dark House* recém-financiado (o que violaria garantias e assistência 24 h). Propomos dois nichos de entrada sem atrito: (1) ***retrofit* de baixo custo em galpões convencionais e túneis mais antigos** de pequenos/médios integrados que hoje têm apenas termostato simples; e (2) **camada paralela e não invasiva de auditoria multiponto** (gases $\text{NH}_3$/$\text{CO}_2$, gradiente longitudinal, silo e água) em *Dark Houses* para pesquisa PPGTCA/extensão. Além disso, sob a ótica da cooperativa (que financia ração e pintainhos), o *payback* simulado de ~1,1 lote viabiliza projetos-piloto assistidos junto à UTFPR Medianeira.

### Q11. *“Por que usar `ESP-NOW` dentro do galpão e `LoRa 915 MHz` para fora, em vez de usar apenas Wi-Fi ou apenas LoRa em tudo?”*
**Resposta objetiva:** Por otimização de custo e física de propagação RF. Usar `LoRa` em todos os 4 nós internos encareceria a BOM em ~R$ 400–500 sem necessidade, já que o `ESP-NOW` vem embutido no próprio `ESP32` a custo zero, com baixa latência e sem precisar de roteador Wi-Fi no galpão. Por outro lado, o artigo clássico de Nunes et al. (SciELO, 2011) mostrou forte atenuação de $2{,}4\text{ GHz}$ em galpões avícolas; por isso limitamos o `ESP-NOW` ao corredor interno (máx. 50 m até o Gateway central) e usamos um único par **`LoRa 915 MHz (AU915)`** para o salto externo de 300 m a 2,5 km até a sede da fazenda.

### Q12. *“O que falta para este projeto evoluir de trabalho de disciplina para uma dissertação ou artigo científico do PPGTCA?”*
**Resposta objetiva:** Dividimos a evolução em duas etapas claras. No curto prazo (já em andamento na **Fase 2 — Ciclos 11 a 15**), estamos adicionando o **TinyML embarcado (MLP 4–8–3)** em C++, a **simulação dinâmica de 42 dias (AC vs. ANC)** no clima *Cfa*, a **infraestrutura Docker MQTT/Node-RED**, a **planta baixa de engenharia de campo (100 m × 12 m)** e o **manuscrito técnico-científico em padrão ABNT/PPGTCA**. No passo experimental presencial para dissertação, entra a **Onda 1**: calibração física dos sensores na UTFPR Medianeira contra padrões rastreáveis e ensaio pareado **AC vs. ANC** ao longo de pelo menos 2 ciclos completos (verão e inverno) em aviários integrados de Medianeira/Matelândia, permitindo validar estatisticamente mortalidade, CA, IEP e deriva real de campo.

---

## 5. Guia Rápido de Adaptação de Tempo e Checklist Final

### Adaptação para Tempo Reduzido (Slot de 15 Minutos)
Se a aula disponibilizar apenas **15 minutos** de apresentação:
- **Fundir Slides 02 + 03** (2 min: peso do Oeste PR + lacuna das 11 obras);
- **Fundir Slides 06 + 07** (2 min: mostrar o SVG 01 + SVG 04 destacando `ADC1`, `JD-VCC` e `LoRa 915 MHz`);
- **Condensar Demo ao Vivo (Slide 12)** para **2 minutos** (apenas *Onda de Calor Úmida* + *Falha BME280 → FAIL-SAFE* + slider do `MQ-135`);
- **Fundir Slides 15 + 16 + 17** (2,5 min: top limitações + gráfico FMEA `227,1 → 32,2` + regra nuvem somente leitura);
- Manter integralmente os **Slides 05, 08, 09, 10 e 13** (núcleo avaliativo de sensores, calibração, firmware e viabilidade).

### Checklist Pré-Apresentação
- [ ] Repositório clonado localmente e [`docs/index.html`](index.html) testado offline no navegador da sala;
- [ ] Todos os 9 SVGs renderizando nítidos (4 circuitos em `circuitos/`, 4 gráficos em `calibracao/graficos/` e 1 mapa em `docs/img/`);
- [ ] Aviso verbal ensaiado de que o dataset de bancada do Ciclo 05 e os cenários de sensibilidade do Ciclo 04 são **exemplos sintéticos/simulados** (rigor científico PPGTCA);
- [ ] Valores-chave decorados para arguição rápida: **R$ 271 / R$ 575 / R$ 3.198**, **63% confiabilidade**, **1,23 centavo/ave**, **RMSE `MQ-135` −80,5%**, **FMEA `227,1 → 32,2` (−85,8%)**, **523 m de desnível Oeste PR** (`258–781 m`).

---

## 6. Índice de Artefatos da Fase 1 Referenciados nesta Apresentação

- **Arquitetura e 11 Referências:** [`docs/01-arquitetura-e-escopo.md`](01-arquitetura-e-escopo.md)
- **Catálogo de 10 Famílias de Sensores:** [`docs/02-catalogo-sensores.md`](02-catalogo-sensores.md)
- **Circuitos Elétricos e 4 SVGs Pino a Pino:** [`docs/03-circuitos-e-implementacao.md`](03-circuitos-e-implementacao.md) | [`circuitos/`](../circuitos/)
- **Custos BOM (51 Itens) e Payback Embrapa CIAS:** [`docs/04-custos-bom-viabilidade.md`](04-custos-bom-viabilidade.md) | [`dados/bom_custos.csv`](../dados/bom_custos.csv)
- **Calibração, Compensação e Pipeline Python:** [`docs/05-metodologia-calibracao-validacao.md`](05-metodologia-calibracao-validacao.md) | [`calibracao/calibracao_sensores.py`](../calibracao/calibracao_sensores.py) | [`calibracao/relatorio_calibracao_exemplo.json`](../calibracao/relatorio_calibracao_exemplo.json)
- **Estudo Regional Oeste do Paraná e Mapa SVG:** [`docs/06-regioes-oeste-parana.md`](06-regioes-oeste-parana.md) | [`docs/img/mapa-oeste-parana-avicultura.svg`](img/mapa-oeste-parana-avicultura.svg)
- **Firmware ESP32 e Simulação Wokwi:** [`firmware/avisense_oestepr/avisense_oestepr.ino`](../firmware/avisense_oestepr/avisense_oestepr.ino) | [`firmware/avisense_oestepr/config_setpoints.h`](../firmware/avisense_oestepr/config_setpoints.h) | [`firmware/wokwi/README.md`](../firmware/wokwi/README.md)
- **Dashboard IoT Interativo (v1.0):** [`docs/index.html`](index.html) | [`docs/styles.css`](styles.css) | [`docs/app.js`](app.js)
- **Análise Crítica, FMEA, Manutenção e Segurança IoT:** [`docs/09-analise-critica-limitacoes.md`](09-analise-critica-limitacoes.md)
