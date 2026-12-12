# AviSense-OestePR: Arquitetura Aberta de Sensoriamento de Baixo Custo, Calibração Instrumental, TinyML e Controle Automático IoT para Ambiência Avícola no Oeste do Paraná

**AviSense-OestePR: An Open-Source Architecture for Low-Cost Sensing, Instrumental Calibration, TinyML, and Automated IoT Control for Broiler House Microclimate in Western Paraná, Brazil**

> **Manuscrito Técnico-Científico Consolidado**  
> **Programa:** Programa de Pós-Graduação em Tecnologias Computacionais para o Agronegócio (**PPGTCA**) — Universidade Tecnológica Federal do Paraná (**UTFPR**), Câmpus Medianeira  
> **Disciplina:** **TCA29** — Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental  
> **Repositório Aberto dos Artefatos, Códigos, Circuitos e Dados:** `https://github.com/tassid/ppgtca-tca29`  
> **Nota de Transparência Científica:** Este artigo consolida o projeto de pesquisa aplicada e engenharia instrumental desenvolvido ao longo de 15 ciclos incrementais. Todos os resultados numéricos de calibração de bancada, treinamento do classificador TinyML, simulação dinâmica de lote de 42 dias, ensaios de telemetria MQTT e cenários de retorno financeiro baseiam-se em **dados sintéticos/simulados e estimativas analíticas de engenharia**, explicitamente rotulados em cada seção e no repositório, precedendo a validação experimental presencial em bancada física e aviários comerciais na Onda 1 (Medianeira/Matelândia).

---

## Resumo

A Mesorregião Oeste do Paraná concentra cerca de um terço do Valor Bruto da Produção (VBP) de frango de corte do Estado líder nacional em produção e exportação avícola. Em galpões comerciais com ciclos de 42 dias sob clima subtropical úmido (*Köppen Cfa*) e desnível altitudinal de 523 m (`258–781 m`), desvios de temperatura, umidade relativa e gases ($\text{NH}_3$ e $\text{CO}_2$) comprometem a conversão alimentar e elevam o risco de mortalidade aguda. Controladores comerciais proprietários (*Dark House*) impõem barreiras financeiras a pequenos e médios integrados, enquanto protótipos acadêmicos de baixo custo frequentemente negligenciam compensação metrológica de interferentes, proteção contra interferência eletromagnética (EMI) e operação *fail-safe* offline. Este trabalho propõe, especifica e avalia computacionalmente o **AviSense-OestePR**, uma arquitetura aberta em cinco camadas fundamentada em 11 obras científicas brasileiras verificadas. O sistema integra 10 famílias de sensores de baixo custo (`BME280`, `DS18B20`, `MQ-135`/`MQ-137`, `MH-Z19B` NDIR, `BH1750`, `JSN-SR04T`/`HC-SR04`, `YF-S201` e `HX711`), esquemas elétricos vetoriais com isolação galvânica (`JD-VCC`), proteção contra surtos rurais (DPS Classe II / ABNT NBR 5410), invólucro IP65 com membrana hidrofóbica ePTFE e rede híbrida `ESP-NOW` + `LoRa 915 MHz (AU915)`. Em pipeline reproduzível em Python sem dependências externas sobre dados sintéticos de bancada, a calibração e compensação multivariada reduziu o RMSE em **78,0%** (`BME280` temperatura), **89,7%** (`BME280` umidade), **80,5%** (`MQ-135` compensado em $T$/$UR$, elevando $R^2$ de `0,629` para `0,986`), **88,9%** (`HC-SR04` com correção de $v_{\text{som}}(T)$) e **83,7%** (`YF-S201`). Um classificador TinyML embarcado (`MLP 4–8–3`, `67` parâmetros, `268 B` em Flash, `56 MACs`) alcançou **94,86%** de acurácia de validação sintética (`Macro-F1 = 0,9487`, zero erros graves entre conforto e crítico) com paridade Python–C++–JavaScript inferior a $5{,}0\times 10^{-7}$. Na simulação dinâmica de lote completo (42 dias, passo de 5 min), o Ambiente Controlado (AC) ampliou o tempo em termoneutralidade em **+24,41 p.p.** no verão e **+29,37 p.p.** no inverno (**97,92%**), zerou episódios críticos de $\text{NH}_3$/$\text{CO}_2$, reduziu em **27,3% a 60,0%** a energia de ventilação via PWM/VFD frente ao acionamento liga-desliga de mesma vazão e poupou **65,0% a 80,5%** da água de nebulização. A análise FMEA de campo (16 modos de falha) reduziu o RPN médio em **85,8%** (`227,1` para `32,2`, zero riscos críticos residuais). Com orçamento completo Nível 3 de **R$ 3.198,00** (63% destinados à confiabilidade de campo) e custo total de propriedade (TCO) de **1,23 centavo por ave** em 3 anos, a arquitetura mostra-se tecnicamente estruturada para validação física na Onda 1 junto à UTFPR Medianeira e cooperativas regionais.

**Palavras-chave:** Ambiência avícola de precisão; Instrumentação de baixo custo; Calibração multivariada; TinyML embarcado; Internet das Coisas (IoT); Oeste do Paraná.

---

## Abstract

Western Paraná accounts for roughly one-third of the gross production value of broiler chickens in Brazil's leading poultry-producing and exporting state. In commercial broiler houses operating 42-day cycles under a humid subtropical climate (*Köppen Cfa*) with a 523 m elevation gradient (`258–781 m`), deviations in air temperature, relative humidity, and toxic gases ($\text{NH}_3$ and $\text{CO}_2$) degrade feed conversion and increase acute mortality risk. Proprietary *Dark House* controllers remain cost-prohibitive for small and medium integrated growers, whereas low-cost academic prototypes frequently overlook cross-sensitivity compensation, electromagnetic interference (EMI) protection, and offline fail-safe control. This paper proposes, specifies, and computationally evaluates **AviSense-OestePR**, a five-layer open-source architecture grounded in 11 verified Brazilian academic studies. The system integrates 10 low-cost sensor families (`BME280`, `DS18B20`, `MQ-135`/`MQ-137`, `MH-Z19B` NDIR, `BH1750`, `JSN-SR04T`/`HC-SR04`, `YF-S201`, and `HX711`), vector electrical schematics with galvanic isolation (`JD-VCC`), rural surge protection (Class II SPD / ABNT NBR 5410), IP65 enclosures with hydrophobic ePTFE membranes, and hybrid `ESP-NOW` + `LoRa 915 MHz (AU915)` telemetry. In a dependency-free Python pipeline evaluated on labeled synthetic benchtop data, linear and multivariate calibration reduced RMSE by **78.0%** (`BME280` temperature), **89.7%** (`BME280` humidity), **80.5%** (`MQ-135` $T$/$RH$-compensated, increasing $R^2$ from `0.629` to `0.986`), **88.9%** (`HC-SR04` speed-of-sound thermal compensation), and **83.7%** (`YF-S201`). An embedded TinyML classifier (`MLP 4–8–3`, `67` parameters, `268 B` Flash, `56 MACs`) achieved **94.86%** synthetic validation accuracy (`Macro-F1 = 0.9487`, zero severe comfort-vs-critical errors) with Python–C++–JavaScript parity below $5.0\times 10^{-7}$. In a 42-day dynamic flock simulation (5-minute time step), the Controlled Environment (CE) increased thermal comfort duration by **+24.41 percentage points** in summer and **+29.37 percentage points** in winter (**97.92%**), eliminated critical $\text{NH}_3$/$\text{CO}_2$ hours, lowered ventilation electricity by **27.3% to 60.0%** via PWM/VFD relative to equal-airflow on/off control, and saved **65.0% to 80.5%** of fogging water. Field FMEA across 16 failure modes reduced mean RPN by **85.8%** (`227.1` to `32.2`, zero residual critical modes). With a full Tier-3 bill of materials of **BRL 3,198.00** (63% allocated to field reliability) and a 3-year total cost of ownership of **BRL 0.0123 per bird**, the open architecture is ready for physical benchtop and paired-house validation (Wave 1) in Western Paraná.

**Keywords:** Precision poultry housing; Low-cost instrumentation; Multivariate calibration; Embedded TinyML; Internet of Things (IoT); Western Paraná.

---

## 1. Introdução

A avicultura industrial brasileira consolidou-se como uma das cadeias agroindustriais mais eficientes do mundo. Segundo os boletins estatísticos da Associação Brasileira de Proteína Animal (ABPA, 2025), o Brasil produziu **15,289 milhões de toneladas** de carne de frango e exportou **5,32 milhões de toneladas** em 2025. Nesse cenário, o Estado do Paraná ocupa liderança isolada, respondendo por aproximadamente **5,0 milhões de toneladas anuais**, cerca de **34,4% dos abates nacionais** e mais de **41% das exportações brasileiras** (ABPA, 2025; SEAB/DERAL, 2024). O Valor Bruto da Produção (VBP) de frango de corte no Paraná atingiu aproximadamente **R$ 31,8 bilhões**, sendo que a **Mesorregião Oeste Paranaense** — composta por 50 municípios e estruturada em torno de cooperativas agroindustriais de grande porte como Lar, C.Vale, Copacol, Frimesa, Coopavel e Copagril, além da BRF — concentra cerca de **34% desse faturamento** (SEAB/DERAL, 2024; IBGE, 2024).

Sob a perspectiva bioclimática e zootécnica, o frango de corte moderno opera em ciclos de 42 a 43 dias com elevada taxa metabólica e janela estreita de termoneutralidade, que evolui progressivamente de **$32{,}0\,^\circ\text{C}$** na 1ª semana (fase de pinteiro) até **$20{,}5\,^\circ\text{C}$** na 6ª semana (terminação), sob umidade relativa ideal de **$55\text{–}70\%$** (CIGR, 2002; EMBRAPA, 2024). No Oeste do Paraná, o clima subtropical úmido (**Köppen *Cfa***, precipitação anual de $1.600\text{–}1.900\text{ mm}$) combina-se a um desnível topográfico de **$523\text{ m}$** entre a calha do Lago de Itaipu (Santa Helena a $258\text{ m}$ e São Miguel do Iguaçu a $312\text{ m}$) e o espigão do Terceiro Planalto (Céu Azul a $620\text{ m}$ e Cascavel a $781\text{ m}$) (IDR-PARANÁ, 2024). Essa amplitude impõe dois extremos antagônicos ao manejo ambiental: no verão quente e úmido, a elevação da temperatura de bulbo úmido limita o resfriamento evaporativo e favorece mortalidade aguda em menos de 40 minutos sob falha de exaustão; no inverno, incursões da Massa Polar Atlântica (mPa) induzem o fechamento prolongado de cortinas para economia térmica, elevando concentrações de amônia ($\text{NH}_3 \ge 20\text{ ppm}$) e dióxido de carbono ($\text{CO}_2 \ge 3.000\text{ ppm}$), com lesão traqueal, ascite e perda de conversão alimentar (CAMPOS JUNIOR, 2021; TIMBOLA, 2026).

Apesar da maturidade tecnológica dos controladores comerciais de aviários *Dark House*, seu custo de aquisição (frequentemente entre **R$ 15.000 e R$ 40.000+**) e a arquitetura fechada dificultam o *retrofit* de galpões convencionais e túneis mais antigos operados por pequenos e médios produtores integrados, bem como a instrumentação multiponto voltada à pesquisa acadêmica. Por outro lado, protótipos acadêmicos de baixo custo descritos na literatura frequentemente concentram-se em provas de conceito de bancada, omitindo elementos críticos para operação contínua em granjas: compensação multivariada de interferentes ($T$ e $UR$) em sensores químicos MOX, mitigação de interferência eletromagnética (EMI) gerada por contatores trifásicos, proteção física contra poeira orgânica e lavagem de alta pressão no vazio sanitário, autonomia de controle sem internet (*fail-safe*) e análise formal de riscos de campo.

Diante desse problema, este trabalho — desenvolvido no âmbito da disciplina **TCA29 (Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental)** do **PPGTCA/UTFPR Câmpus Medianeira** — tem como **objetivo geral** conceber, especificar e avaliar computacionalmente a arquitetura aberta **AviSense-OestePR** para monitoramento multiponto, calibração instrumental, classificação embarcada (TinyML) e controle automático *fail-safe* de aviários no Oeste do Paraná. Os objetivos específicos compreendem: (i) sintetizar criticamente 11 trabalhos científicos brasileiros de referência; (ii) catalogar 10 famílias de sensores de baixo custo e projetar esquemas elétricos e planta baixa de campo ($100\text{ m} \times 12\text{ m}$) em formato vetorial SVG; (iii) estruturar e validar em Python um pipeline de calibração e compensação instrumental; (iv) desenvolver firmware ESP32 com controle em malha fechada, modo Wokwi e classificador embarcado TinyML (`MLP 4–8–3`); (v) quantificar, por simulação dinâmica de 42 dias, o desempenho de Ambiente Controlado (AC) frente a Ambiente Não Controlado (ANC); (vi) prover infraestrutura *Edge IoT* (Docker Mosquitto + Node-RED + JSON Schema) e Dashboard Web v2.0 zero-CDN; e (vii) avaliar viabilidade econômica (BOM/TCO/*payback*), confiabilidade (FMEA) e estratégia territorial em três ondas no Oeste do Paraná.

---

## 2. Referencial Teórico e Estado da Arte

A fundamentação do *AviSense-OestePR* apoiou-se no levantamento e análise comparativa de **11 trabalhos acadêmicos brasileiros verificados** em repositórios institucionais e periódicos científicos (USP, UNESP, UTFPR, UFSC, IFMG, UFMT e SciELO), sintetizados na Tabela 1.

**Tabela 1 — Síntese comparativa das 11 obras brasileiras base e posicionamento do *AviSense-OestePR*.**

| # | Autor(es) e Instituição | Foco Principal | Hardware / Comunicação | Lacunas Supridas pelo *AviSense-OestePR* |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Trujillo (USP/FZEA, 2024)** — *Avi-Sense ViewFarm* *(âncora)* | Automação ambiental de postura, TinyML (92%), protocolo AC vs. ANC | `ESP32`, `BME280`, `MQ-135` calibrado, `ESP-NOW`, Raspberry Pi 4, Node-RED, ThingSpeak | Adaptação a corte (6 semanas), adição de `MQ-137` + `MH-Z19B` NDIR, compensação $T$/$UR$ formal, `LoRa 915 MHz`, DPS/IP65 e FMEA |
| 2 | **Campos Junior (UNESP/FCA, 2021)** | Monitoramento e controle de $\text{NH}_3$ (*Aerem NH3 Controller*) | Sensoriamento e controle embarcado de amônia em frangos de corte | Integração simultânea de $\text{CO}_2$ NDIR, conforto térmico (ITU), manejo (silo/água) e dashboard aberto |
| 3 | **Sakata (UNESP, 2025)** | Infraestrutura IoT para pequenos/médios produtores com baixa conectividade | Arquitetura IoT voltada à restrição de rede rural | Controle autônomo local *fail-safe* + buffer `MicroSD` + enlace `LoRa AU915` até a sede |
| 4 | **Oliveira (USP/FZEA, 2016)** | Mapeamento espacial de microambientes em galpão comercial | Rede de sensores sem fio (RSSF / ZigBee) | Substituição por `ESP-NOW` intra-galpão + 4 nós longitudinais com gradiente térmico e atuação PWM |
| 5 | **Timbola (UTFPR, 2026)** | Ventilação mínima microcontrolada por $\text{NH}_3$ e $\text{CO}_2$ | Sensores de gases e automação em frangos de corte | Integração com malha térmica completa, comando `ABC OFF` no `MH-Z19B` e simulação 42d de inverno |
| 6 | **Herreira (UTFPR, 2025)** | Automação IoT de baixo custo por fase do lote | `ESP32`, `DHT11`, luminosidade e gases | Substituição de `DHT11` por `BME280` (`chip_id 0x60`), `BH1750`, isolação `JD-VCC` e calibração MQO |
| 7 | **Ximenes; Chweszczuk (UTFPR, 2022)** | Arquitetura IoT de monitoramento com nuvem e app móvel | `ESP32` ($T$, $UR$, luminosidade) | Fechamento de malha de atuação local, medição de gases/manejo e política de nuvem somente leitura |
| 8 | **Santos; Borges (IFMG, 2022)** | Monitoramento de baixo custo para pequenos galpões | `LoRa` de longo alcance + display local + internet | Adição de atuação automatizada, proteção elétrica NBR 5410/DPS e pipeline de calibração reproduzível |
| 9 | **Nunes; Cappelli; Umezu (SciELO, 2011)** | Propagação RF $2{,}4\text{ GHz}$ em granja comercial real | Avaliação empírica de atenuação (*shadowing*) em galpão | Embasamento físico para Gateway central ($x = 50\text{ m}$, $\le 42\text{ m}$) e salto externo em `LoRa 915 MHz` |
| 10 | **Borges et al. (UFMT, 2022)** | Automação de baixo custo da iluminação artificial (fotoperíodo) | Arduino + sensor de luminosidade | Incorporação do programa de fotoperíodo (23h→18h→20h) com `BH1750` I2C no mesmo controlador |
| 11 | **Nunes (UFSC, 2023)** | Monitoramento IoT do manejo alimentar para pequenos produtores | Sensoriamento de ração/alimentação em IoT | Expansão para Nó 4 integrado: `JSN-SR04T` (comp. $v_{\text{som}}(T)$), `YF-S201` (água) e `HX711` (peso) |

A análise transversal da Tabela 1 evidencia que, embora cada estudo resolva com mérito um subproblema específico — controle de amônia, ventilação mínima de inverno, fotoperíodo, manejo alimentar ou propagação de radiofrequência —, nenhum dos trabalhos anteriores consolida simultaneamente: (i) compensação matemática multivariada embarcada de interferentes em sensores baratos; (ii) engenharia elétrica detalhada contra EMI e descargas atmosféricas rurais; (iii) proteção mecânica para sobrevivência ao vazio sanitário; (iv) inferência TinyML transparente e auditável acoplada a travas determinísticas de segurança; e (v) análise econômica e territorial calibrada à realidade cooperativa do Oeste do Paraná.

---

## 3. Materiais e Métodos

### 3.1 Arquitetura Modular em Cinco Camadas

O *AviSense-OestePR* adota uma arquitetura em cinco camadas desacopladas, guiada pelo princípio de **soberania local de controle** (*Safety-First*):

1. **Camada 1 — Sensoriamento e Condicionamento de Sinal:** 10 famílias de transdutores selecionadas por princípio físico, exatidão e custo-benefício (`docs/02-catalogo-sensores.md`), distribuídas em 4 nós ao longo de um galpão túnel padrão ($100\text{ m} \times 12\text{ m}$): `BME280` (MEMS capacitivo/piezorresistivo I2C em *Forced Mode* com verificação `chip_id == 0x60` contra falsificações `BMP280`), `DS18B20` IP68 (1-Wire para cama/silo/globo negro), `MQ-135` (nós auxiliares) e `MQ-137` (Nó 3 central, mais seletivo a $\text{NH}_3$, com resistor de carga $R_L$ corrigido de $1\text{ k}\Omega$ para $20\text{–}47\text{ k}\Omega$), `MH-Z19B` (espectroscopia óptica NDIR a $4{,}26\,\mu\text{m}$ para $\text{CO}_2$, UART2, com **`ABC OFF`** via comando `0x79 0x00`), `BH1750` (I2C, iluminância direta em lux), `HC-SR04`/`JSN-SR04T` IP66 (nível de silo por ultrassom), `YF-S201` (efeito Hall + Filtro Y na linha de água *nipple*) e `HX711` (ADC 24 bits + célula de carga $20\text{ kg}$ a 10 SPS com rejeição 50/60 Hz).
2. **Camada 2 — Processamento Embarcado e Controle:** microcontrolador `ESP32 DevKit v1` (dual-core 240 MHz) executando média móvel (10 amostras em `ADC1`, evitando `ADC2` por conflito com Wi-Fi/ESP-NOW), mediana de 5 pulsos no ultrassom, equações calibradas, cálculo do Índice de Temperatura e Umidade (ITU) de Thom (1959), inferência TinyML (`MLP 4–8–3`) e máquina de estados zootécnica (1ª a 6ª semana em `firmware/avisense_oestepr/`).
3. **Camada 3 — Atuação e *Fail-Safe* Físico:** módulo de 4 relés optoacoplados (`PC817`) com **jumper `JD-VCC` removido** e segunda fonte $5\text{ V}$ isolada, Snubbers RC ($100\;\Omega + 100\text{ nF X2}$) e varistores MOV ($275\text{ V}$) nas bobinas dos contatores, saída PWM `LEDC 25 kHz` (`GPIO25`) acoplada a conversor `PWM → 0–10 V` para inversor de frequência (VFD) ou MOSFET `IRLZ44N`, **termostato bimetálico mecânico de $38\,^\circ\text{C}$ em série** com o aquecimento e chaves físicas `Manual / 0 / Automático`.
4. **Camada 4 — Comunicação Rural Híbrida:** `ESP-NOW 2,4 GHz` intra-galpão até o Gateway no centro geométrico ($x = 50\text{ m}$, enlace máximo de $42\text{ m}$), armazenamento local offline em `MicroSD` + `RTC DS3231`, **Nobreak 600 VA**, **Sirene 120 dB** e ponte sub-GHz **`LoRa SX1276 915 MHz (AU915)`** (conforme Resolução ANATEL nº 680/2017) com antena externa $5\text{ dBi}$ a $5{,}8\text{ m}$ ($1{,}3\text{ m}$ acima da cumeeira metálica) para o salto até a sede ($0{,}5\text{–}3{,}0\text{ km}$).
5. **Camada 5 — Infraestrutura *Edge IoT*, Analítica e Dashboard:** pilha Docker Compose *Local-First* (`Eclipse Mosquitto 2.0.20` + `Node-RED 4.0.9`, < 260 MB RAM), contrato **JSON Schema Draft 2020-12** (`iot/schema-telemetria.json`), scripts Python reproduzíveis sem dependências externas e **Dashboard Web v2.0** (`docs/index.html`) 100% nativo (zero CDN).

### 3.2 Protocolo de Calibração e Compensação Metrológica

O protocolo metrológico (`docs/05-metodologia-calibracao-validacao.md` e `calibracao/calibracao_sensores.py`) foi estruturado em conformidade com os métodos instrumentais de TCA29:
- **Temperatura e Umidade (`BME280`):** regressão linear por Mínimos Quadrados Ordinários (MQO) contra termo-higrômetro de referência e pontos fixos de umidade por soluções salinas saturadas conforme **ASTM E104** ($\text{MgCl}_2 = 32{,}8\%$, $\text{NaCl} = 75{,}3\%$, $\text{K}_2\text{SO}_4 = 97{,}3\%$ a $25\,^\circ\text{C}$);
- **Amônia (`MQ-135`/`MQ-137`):** *burn-in* de 48 h seguido de regressão log-linear multivariada compensando a deriva térmica e higrométrica pela Equação (1), onde $k_{T/UR}$ corrige a razão $R_s/R_0$ frente às condições de referência ($T_{\text{ref}} = 20\,^\circ\text{C}$, $UR_{\text{ref}} = 65\%$):
  $$k_{T/UR} = \exp\!\left[k_T (T - 20) + k_{UR} (UR - 65)\right], \qquad \text{NH}_3 = a \cdot \left(\frac{R_s / R_0}{k_{T/UR}}\right)^b \tag{1}$$
- **Ultrassom no Silo (`HC-SR04`/`JSN-SR04T`):** compensação física da velocidade do som pela temperatura interna do silo metálico ($v_{\text{som}}(T) = 331{,}3 + 0{,}606\,T$) combinada a ajuste linear de *offset*;
- **Manejo (`YF-S201` e `HX711`):** calibração gravimétrica de vazão ($Q = a\cdot f_{\text{Hz}} + b$) e regressão linear da célula de carga com massas padrão conhecidas.

Para depuração e validação do pipeline matemático antes da coleta em laboratório, utilizou-se um conjunto sintético rotulado (`calibracao/dados_bancada_exemplo.csv`).

### 3.3 Classificador Embarcado TinyML (`MLP 4–8–3`)

Inspirado na classificação de conforto ambiental do *Avi-Sense ViewFarm* (TRUJILLO, 2024), projetou-se uma rede neural *Multilayer Perceptron* (**MLP 4–8–3**) treinada em Python puro (`tinyml/treinar_modelo_tinyml.py`, `SEED = 20260429`) sobre dataset sintético estratificado ($n = 3.600$ amostras: $80\%$ treino / $20\%$ validação, $600$ amostras por semana de vida, com injeção de ruído instrumental calibrado no Ciclo 05). Para tornar o modelo invariante à idade do lote (semanas 1 a 6), a primeira entrada foi formulada como o **desvio térmico relativo** $\Delta T = T_{\text{medida}} - T_{\text{alvo}}(\text{semana})$, completando o vetor $\mathbf{x} = [\Delta T, UR, \text{NH}_3, \text{CO}_2]$ padronizado via *Z-score* calculado exclusivamente no treino. A camada oculta emprega `8` neurônios com ativação `ReLU` e a saída utiliza `3` classes (`0: Confortável`, `1: Alerta Baixo`, `2: Alerta Crítico`) com `Softmax` numericamente estável. O treinamento utilizou otimizador Adam (200 épocas, *cosine annealing*, regularização $L_2 = 10^{-4}$, *checkpoint* na época 65), exportando automaticamente os pesos em `float32` (`67` parâmetros, `268 B` em `.rodata`) para `firmware/avisense_oestepr/modelo_tinyml.h` com verificação de paridade numérica entre Python, C++ e JavaScript. No firmware, o TinyML atua como camada analítica e antecipatória subordinada às travas determinísticas de segurança (*fail-safe* e corte térmico).

### 3.4 Simulação Dinâmica de Lote Completo (42 Dias: AC vs. ANC)

Para estimar o impacto microclimático, energético e hídrico ao longo de um ciclo produtivo completo antes da instalação em granja, desenvolveu-se o simulador físico-zootécnico em Python `simulacao/simular_lote_42dias.py` (`SEED = 20260512`, passo $\Delta t = 5\text{ min}$, totalizando $12.096$ iterações / $1.008\text{ h}$ por lote). O modelo de parâmetros concentrados representa um galpão padrão do Oeste do Paraná ($100\text{ m} \times 12\text{ m} \times 3{,}0\text{ m}$, $15.600$ aves a $13\text{ aves/m}^2$, potência máxima de exaustores de $8{,}8\text{ kW}$ e vazão máxima de $320.004\text{ m}^3/\text{h}$), incorporando produção alométrica de calor sensível/latente e $\text{CO}_2$ (CIGR, 2002), emissão de $\text{NH}_3$ da cama dependente de temperatura e umidade, aproximação de bulbo úmido (STULL, 2011) e a **lei de afinidade cúbica** para ventilação modulada por PWM/VFD ($P \propto Q^{2{,}6}$ com piso de perdas do inversor) em contraste com acionamento liga-desliga. Comparou-se **Ambiente Controlado (AC)** contra **Ambiente Não Controlado / Manual (ANC)** sob dois perfis climáticos sintéticos *Köppen Cfa* (Verão e Inverno), com avaliação estatística via **testes $t$ pareados diários ($n = 42$ dias)**.

### 3.5 Engenharia de Campo, Viabilidade Econômica e Análise FMEA

A engenharia de campo (`docs/14-instalacao-campo-enclosure-posicionamento.md` e `circuitos/05-planta-baixa-posicionamento-galpao.svg`) especificou invólucro **IP65** (ABNT NBR IEC 60529) com proibição de selantes à base de siloxanos (envenenadores da camada de $\text{SnO}_2$), membrana hidrofóbica **ePTFE** ($0{,}2\text{–}0{,}45\,\mu\text{m}$) sobre o `BME280`, barreira térmica $\ge 5\text{ cm}$ frente ao aquecedor do `MQ`, içamento retrátil ao forro ($z \ge 2{,}60\text{ m}$) com tampas estanques para a lavagem de $80\text{–}150\text{ bar}$ no vazio sanitário, alimentação local $5\text{ V}$ em cada nó (eliminando queda de tensão de $1{,}31\text{ V}$ de cabo longo), proteção em 3 estágios com **2× DPS Classe II (`275 V / 20 kA`)** conforme ABNT NBR 5410/5419 e checklist de 20 itens de comissionamento. A análise econômica (`docs/04-custos-bom-viabilidade.md` e `dados/bom_custos.csv`, 51 itens) estruturou a BOM em 3 níveis, OPEX anual, TCO por ave e análise de sensibilidade (VPL, TIR e *payback* com TMA de $12\%\text{ a.a.}$ sobre a base de custos da Embrapa CIAS PR: $19.500$ aves/lote e $6{,}28$ lotes/ano). A confiabilidade foi avaliada via **FMEA de projeto (IEC 60812)** sobre 16 modos de falha reais ($\text{RPN} = S \times O \times D$).

---

## 4. Resultados

### 4.1 Calibração e Compensação Instrumental *(Dados Sintéticos de Bancada)*

A execução do pipeline `calibracao/calibracao_sensores.py` sobre o dataset sintético rotulado (`calibracao/dados_bancada_exemplo.csv`) demonstrou reduções substanciais de erro em todos os transdutores avaliados (Tabela 2).

**Tabela 2 — Desempenho do pipeline de calibração e compensação (`calibracao/relatorio_calibracao_exemplo.json`, dados sintéticos de validação do método).**

| Sensor / Grandeza | $R^2$ Antes | RMSE Antes | $R^2$ Depois | RMSE Depois | Redução RMSE | Equação Embarcada no Firmware |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`BME280` — Temperatura** | `0,9943` | `0,88 °C` | **`0,9997`** | **`0,19 °C`** | **−78,0%** | $T_{\text{cal}} = 0{,}98748\,T - 0{,}4837$ |
| **`BME280` — Umidade Relativa** | `0,9767` | `3,38 %` | **`0,9998`** | **`0,35 %`** | **−89,7%** | $UR_{\text{cal}} = 1{,}03755\,UR + 0{,}9953$ |
| **`MQ-135` — $\text{NH}_3$ (Comp. $T$/$UR$)** | `0,6292` | `10,08 ppm` | **`0,9859`** | **`1,97 ppm`** | **−80,5%** | $k_{T/UR}=e^{-0{,}01409\Delta T - 0{,}00684\Delta UR}$; $\text{NH}_3 = 43{,}025((R_s/R_0)/k)^{-2{,}4296}$ |
| **`HC-SR04` — Silo ($v_{\text{som}}(T)$)** | `0,9974` | `3,71 cm` | **`0,99997`** | **`0,41 cm`** | **−88,9%** | $v = 331{,}3 + 0{,}606\,T$; $d = 1{,}00049(v\Delta t/20000) - 0{,}7691$ |
| **`YF-S201` — Vazão de Água** | `0,9795` | `1,02 L/min` | **`0,9995`** | **`0,17 L/min`** | **−83,7%** | $Q = 0{,}14321\,f_{\text{Hz}} + 0{,}1449$ (`419 pulsos/L`) |
| **`HX711` — Balança de Aves** | — | — | **`0,999998`** | **`2,11 g`** | MAPE `0,15%` | $m = (\text{counts} - 638{,}9) / 428{,}449$ |

O resultado de maior relevância instrumental para TCA29 ocorre no `MQ-135`: sem compensação térmica e higrométrica, o sensor apresenta $R^2 = 0{,}6292$ e erro percentual médio (MAPE) de **`36,28%`** (erro máximo de `25,45 ppm`), inviabilizando decisões confiáveis de ventilação mínima; após a compensação multivariada por $T$ e $UR$ fornecidos pelo `BME280` adjacente, o $R^2$ alcança **`0,9859`** e o MAPE cai para **`5,25%`**. No verão (`32 °C / 75% UR`), a calibração do `BME280` reduz ainda o erro propagado no ITU de **`+0,58`** para **`−0,13`**, enquanto a compensação de $v_{\text{som}}(T)$ no ultrassom elimina desvios de até `9,98 cm` em silos metálicos aquecidos ao sol.

### 4.2 Classificação Embarcada TinyML `MLP 4–8–3` *(Dataset Sintético)*

No conjunto de validação sintético estratificado ($n = 720$, `tinyml/metricas_tinyml_exemplo.json`), o modelo **MLP 4–8–3** alcançou **acurácia global de `94,86%`** (`683/720` acertos), **`Macro-F1 = 0,9487`** e **zero erros graves** entre `Confortável (0)` e `Alerta Crítico (2)`:
- **Desempenho por classe:** `Confortável` ($F1 = 0{,}9339$, *precision* `0,9262`, *recall* `0,9417`), `Alerta Baixo` ($F1 = 0{,}9228$, *precision* `0,9247`, *recall* `0,9208`) e `Alerta Crítico` ($F1 = 0{,}9895$, *precision* `0,9958`, *recall* `0,9833`, com `236/240` acertos e `4` rebaixamentos apenas para a classe adjacente `Alerta Baixo`).
- **Invariância à idade do lote:** a acurácia manteve-se estável entre **`94,17%`** (semanas 3, 5 e 6) e **`95,83%`** (semanas 1 e 4), comprovando a eficácia da engenharia de atributo $\Delta T = T - T_{\text{alvo}}(\text{semana})$.
- **Eficiência embarcada e paridade:** o modelo consome apenas **`268 B`** de pesos (`324 B` totais em Flash `.rodata`), `0 B` de alocação dinâmica (*heap*) e **`56` operações MAC** (~`130 FLOPs`, latência estimada de **`12–25 µs`** no `ESP32` a 240 MHz). A simulação de quantização simétrica `INT8` preservou exatamente **`94,86%`** de acurácia. Nos 6 casos de referência de `modelo_tinyml.h`, a divergência máxima entre as probabilidades calculadas em Python, C++ e no motor JavaScript do Dashboard v2.0 foi **`4,72 × 10⁻⁷`**.

### 4.3 Simulação Dinâmica de Lote Completo — 42 Dias AC vs. ANC *(Dados Simulados)*

A Tabela 3 sintetiza os resultados da simulação dinâmica de 42 dias (`1.008 h`) sob clima sintético *Köppen Cfa* do Oeste do Paraná (`simulacao/resumo_simulacao_exemplo.json`).

**Tabela 3 — Comparativo AC vs. ANC em lote simulado de 42 dias (15.600 aves, galpão 100 m × 12 m, `SEED = 20260512`).**

| Indicador (Lote de 42 Dias = 1.008 h) | Verão — AC | Verão — ANC | Ganho AC (Verão) | Inverno — AC | Inverno — ANC | Ganho AC (Inverno) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tempo em Conforto Térmico (%)** | **57,74%** (`582 h`) | 33,33% (`336 h`) | **+24,41 p.p.** ($p < 10^{-12}$) | **97,92%** (`987 h`) | 68,55% (`691 h`) | **+29,37 p.p.** ($p < 10^{-12}$) |
| **Horas Fora da Termoneutralidade** | **426 h** | 672 h | **−246 h (−36,6%)** | **21 h** | 317 h | **−296 h (−93,4%)** |
| **Horas com ITU Crítico** | **253 h** | 345 h | **−92 h (−26,7%)** | **0 h** | 29 h | **−29 h (−100%)** |
| **Horas com $\text{NH}_3 \ge 20\text{ ppm}$ (Pico)** | **0 h** (`14,8 ppm`) | 42 h (`38,5 ppm`) | **−100%** ($p = 1{,}1\times 10^{-5}$) | **0 h** (`14,1 ppm`) | 175 h (`59,2 ppm`) | **−100%** ($p = 4{,}3\times 10^{-11}$) |
| **Horas com $\text{CO}_2 \ge 3.000\text{ ppm}$ (Pico)** | **0 h** (`1.765 ppm`) | 3 h (`3.187 ppm`) | **−100%** ($p = 2{,}1\times 10^{-6}$) | **0 h** (`2.296 ppm`) | 154 h (`5.334 ppm`) | **−100%** ($p < 10^{-12}$) |
| **Energia Ventilação AC vs. ON/OFF mesma vazão** | **3.064,8 kWh** | 4.218,1 kWh* | **−27,34% (R$ 980,31)** | **440,1 kWh** | 1.099,0 kWh* | **−59,95% (R$ 560,06)** |
| **Energia Elétrica Total (Custo a R$ 0,85/kWh)** | **3.391,8 kWh** (R$ 2.883) | 3.599,4 kWh (R$ 3.059) | **−5,77% (R$ 176,46)** | **810,1 kWh** (R$ 689) | 808,4 kWh (R$ 687) | +0,21% (−R$ 1,45) |
| **Água de Nebulização Consumida** | **104,34 m³** | 297,90 m³ | **−64,98% (−193,6 m³)** | **10,97 m³** | 56,35 m³ | **−80,54% (−45,4 m³)** |

*\*Contrafactual ON/OFF de mesma vazão horária do AC sem inversor VFD. Demanda térmica de aquecimento (biomassa/lenha): no inverno, AC = 42.399 kWh_th vs. ANC = 22.176 kWh_th devido à renovação de ar frio para manter 0 h de gases críticos e 99,4% de conforto na 1ª–2ª semana.*

Os resultados revelam três achados relevantes de engenharia: (1) no **inverno**, o controle baseado em sensores de gases (`MQ-137` + `MH-Z19B`) elimina completamente as `175 h` de amônia tóxica (pico de `59,2 ppm`) e `154 h` de $\text{CO}_2$ crítico (pico de `5.334 ppm`) observadas no manejo manual; (2) a modulação **PWM/VFD** gera economia projetada de **`R$ 4.836,76/ano`** ($6{,}28$ lotes/ano) frente a exaustão liga-desliga de mesma vazão, enquanto a economia elétrica direta AC vs. ANC (**`R$ 549,53/ano`**) já supera em 125% o OPEX anual do sistema (`R$ 439,15/ano`); e (3) no **verão** (semanas 5 e 6), o modelo expõe honestamente o **limite termodinâmico do resfriamento evaporativo** sob alta umidade do Oeste do Paraná (onde a temperatura de bulbo úmido excede o alvo de $20{,}5\,^\circ\text{C}$), evidenciando a necessidade de alta velocidade do ar (*wind-chill*) e o valor da trava higrométrica em $UR \ge 80\%$ que poupou `193,6 m³` de água por lote de verão.

### 4.4 Infraestrutura *Edge IoT*, Engenharia de Campo e Dashboard v2.0

A pilha *Edge IoT* (`iot/docker-compose.yml`, `Mosquitto 2.0.20` + `Node-RED 4.0.9`) ocupa menos de `260 MB` de RAM (adequada a um Raspberry Pi 4) e foi validada localmente em Python/Node.js com **`40/40` pacotes sintéticos aprovados** contra `iot/schema-telemetria.json` nos 5 cenários operacionais e teste ponta a ponta dos `30` nós nativos do fluxo Node-RED (persistência CSV/JSONL/SQLite, anti-spam e *watchdog* LWT de `60 s`). No projeto de campo (`circuitos/05-planta-baixa-posicionamento-galpao.svg`), o posicionamento do Gateway no centro geométrico ($x = 50\text{ m}$, antena LoRa a $5{,}8\text{ m}$) resultou em orçamentos analíticos de margem de enlace (*fade margin*) de **`+23,3 dB`** para `ESP-NOW 2,4 GHz` ($d = 42\text{ m}$, conservador com $-18\text{ dB}$ de *shadowing* por aves/estrutura) e **`+34,3 dB`** para `LoRa 915 MHz AU915` ($d = 2{,}0\text{ km}$, SF9/125 kHz). Por fim, o **Dashboard IoT v2.0** (`docs/index.html`, `docs/app.js`, `docs/styles.css`, zero CDN) unificou em 8 abas interativas a telemetria 24h, inferência TinyML em tempo real + sandbox de 6 casos de paridade, comparativo 42 dias Verão/Inverno, inspetor interativo da planta baixa $100\text{ m} \times 12\text{ m}$, 12 diagramas vetoriais SVG ampliáveis e calculadoras de calibração e *payback*.

### 4.5 Custos (BOM 3 Níveis), TCO e Viabilidade Econômica

O levantamento de 51 itens cotados no mercado brasileiro (`dados/bom_custos.csv`) resultou em três configurações progressivas: **Nível 1 (Bancada Didática TCA29): R$ 271,00** (`R$ 199,50–389,00`); **Nível 2 (Nó Piloto IP65): R$ 575,00** (`R$ 413,50–799,00`, ou `R$ 902,00` com `MQ-137` + `MH-Z19B`); e **Nível 3 (Galpão Comercial 100 m completo): R$ 3.198,00** (`R$ 2.374–4.317`), representando redução de **51% a 87%** frente a controladores comerciais (`R$ 6.500–25.000+`). Um achado estrutural de engenharia de custos é que **63,0% do CAPEX Nível 3 (`R$ 2.014`)** concentram-se em **confiabilidade rural** (Nobreak 600 VA, 2× DPS, IP65/ePTFE, fontes isoladas, EMI e LoRa), enquanto apenas **37,0% (`R$ 1.184`)** correspondem a sensores e microcontroladores. Somando o **OPEX anual de R$ 439,15** (troca bienal dos sensores MOX e trienal da bateria do nobreak), o **TCO em 3 anos** equivale a **R$ 0,0123 por ave (1,23 centavo/frango)**. Nos cenários simulados de sensibilidade (base Embrapa CIAS PR, TMA 12% a.a., 3 anos), o *payback* simples varia de **14,3 meses** (`VPL +R$ 3.248`, cenário conservador C1 do produtor) a **2,0 meses / 1,1 lote** (`VPL +R$ 42.710`, cenário C3 na ótica da cadeia cooperativa), sendo que evitar um único evento agudo de mortalidade de 3% (`585 aves`) gera economia estimada de **R$ 6.728** na cadeia (**2,1× o CAPEX total**).

### 4.6 Estratégia Territorial no Oeste do Paraná (3 Ondas)

A matriz multicritério aplicada a 11 municípios prioritários (`docs/06-regioes-oeste-parana.md` e `docs/img/mapa-oeste-parana-avicultura.svg`) ordenou a implantação a partir do *hub* da **UTFPR Câmpus Medianeira** em três ondas de 12 meses: **Onda 1 (Meses 1–4, 0–18 km, corredor BR-277):** Medianeira (`4,60`), Matelândia (`4,45`) e São Miguel do Iguaçu (`4,40`) — bancada física + 2 galpões pareados AC vs. ANC; **Onda 2 (Meses 5–8, contraste climático *Cfa*):** Cascavel (`4,20`, $781\text{ m}$), Toledo (`4,20`), Santa Helena (`4,15`, $258\text{ m}$) e Céu Azul (`3,90`, $620\text{ m}$); e **Onda 3 (Meses 9–12, escala cooperativa):** Palotina (`3,80`), Marechal Cândido Rondon (`3,70`), Assis Chateaubriand (`3,60`) e Nova Aurora (`3,55`).

---

## 5. Discussão Crítica, Análise FMEA e Limitações

O rigor metodológico exige explicitar tanto as reduções de risco obtidas quanto os limites inerentes à instrumentação de baixo custo (`docs/09-analise-critica-limitacoes.md`):

1. **Confiabilidade via FMEA de Campo (16 Modos de Falha):** sem proteções, o sistema apresentava **8 modos críticos** ($\text{RPN} \ge 200$) e **8 altos**, com **RPN médio de `227,1`** — liderados por queda de energia rural (`F01 = 420`), deslocamento silencioso do zero pelo `ABC ON` do `MH-Z19B` no inverno (`F07 = 343`), deriva/interferência cruzada do `MQ-135` (`F06 = 336`) e colagem do relé de aquecimento (`F02 = 320`). Após a incorporação das barreiras físicas, elétricas, metrológicas e de firmware, o **RPN médio caiu 85,8% (`227,1 → 32,2`)**, eliminando todos os modos críticos e altos e mantendo apenas dois riscos residuais moderados sob vigilância contínua (`F01 Energia = 63` e `F06 MOX = 60`).
2. **Limitações Analíticas e Operacionais Declaradas:**
   - **Sensores químicos MOX (`MQ-135`/`MQ-137`):** sujeitos a sensibilidade cruzada ($\text{H}_2\text{S}$, poeira, desinfetantes) e envenenamento irreversível por siloxanos (silicone acético proibido); mesmo compensados, estima-se incerteza real de campo de **$\pm 15\text{–}25\%$**, qualificando o sistema para **controle operacional e disparo de ventilação**, mas **não** para laudos ambientais/legais (que exigem células eletroquímicas calibradas).
   - **Óptica, vazão e bioclimatologia:** o `BH1750` segue a curva fotópica humana ($555\text{ nm}$), não o espectro tetracromático das aves (*gallilux*), garantindo repetibilidade operacional apenas com o mesmo modelo de luminária; o `YF-S201` perde sensibilidade em microvazões da 1ª semana e exige limpeza trimestral do Filtro Y; o **ITU de Thom (1959)** não incorpora velocidade do ar (*wind-chill*) nem radiação térmica, sendo recomendada a evolução para **ITGU** (`DS18B20` em globo negro) + sensor diferencial de pressão estática (`SDP810`/`MPXV7002DP`).
   - **Segurança cibernética e rotina sanitária:** a arquitetura impõe **nuvem/dashboard estritamente somente leitura** (impedindo atuação remota sobre relés pela internet), proibição de atualizações OTA durante lote ativo e manutenção metrológica sincronizada ao vazio sanitário de 10–14 dias.
   - **Fronteira de validação atual:** todos os testes numéricos até este marco são **computacionais, sintéticos ou de bancada simulada**; a validação experimental com padrões rastreáveis RBC/Inmetro e lotes vivos em galpões pareados AC vs. ANC constitui a etapa presencial obrigatória da Onda 1.

---

## 6. Conclusões e Trabalhos Futuros

O projeto **AviSense-OestePR** demonstrou ser tecnicamente coerente conceber uma arquitetura aberta, modular e de baixo custo para ambiência avícola de precisão sem abrir mão de rigor metrológico, proteção elétrica rural e segurança operacional. Ao articular 11 referências brasileiras verificadas em um repositório auditável de 15 ciclos — contemplando catálogo instrumental, 5 diagramas vetoriais de engenharia elétrica e planta baixa ($100\text{ m} \times 12\text{ m}$), pipeline Python de calibração multivariada, firmware ESP32 + Wokwi, classificador TinyML (`MLP 4–8–3`, `268 B` Flash, `94,86%` sintético), simulador dinâmico de 42 dias, infraestrutura Docker MQTT/Node-RED, matriz FMEA (−85,8% no RPN médio) e Dashboard IoT v2.0 zero-CDN — o trabalho estabelece uma plataforma pronta para uso didático na disciplina **TCA29** e para pesquisa aplicada no **PPGTCA/UTFPR Câmpus Medianeira**.

Como trabalhos futuros imediatos para a etapa experimental de mestrado (**Onda 1**), destacam-se: (i) montagem da bancada física Nível 1 (`R$ 271`) na UTFPR Medianeira para calibração real em soluções salinas ASTM E104 e gás padrão de $\text{NH}_3$; (ii) integração de globo negro (ITGU) e sensor diferencial de pressão estática para capturar o efeito *wind-chill* em ventilação túnel; (iii) alimentação do simulador de 42 dias com séries horárias reais de estações INMET/SIMEPAR do Oeste do Paraná; e (iv) ensaio pareado **AC vs. ANC** ao longo de dois ciclos completos (verão e inverno) em aviários integrados de Medianeira/Matelândia para retreinamento do modelo TinyML com dados reais de campo e validação estatística de mortalidade, conversão alimentar e IEP.

---

## Referências

ABNT — ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **NBR 5410**: Instalações elétricas de baixa tensão. Rio de Janeiro: ABNT, 2004 (versão corrigida 2008).

ABNT — ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **NBR 5419**: Proteção contra descargas atmosféricas — Partes 1 a 4. Rio de Janeiro: ABNT, 2015.

ABNT — ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **NBR IEC 60529**: Graus de proteção providos por invólucros (Códigos IP). Rio de Janeiro: ABNT, 2017.

ABPA — ASSOCIAÇÃO BRASILEIRA DE PROTEÍNA ANIMAL. **Relatório Anual e Boletins Estatísticos da Avicultura Brasileira (2024–2026)**. São Paulo: ABPA, 2025. Disponível em: <https://abpa-br.org/>.

ANATEL — AGÊNCIA NACIONAL DE TELECOMUNICAÇÕES. **Resolução nº 680, de 27 de junho de 2017**. Aprova o Regulamento sobre Equipamentos de Radiocomunicação de Radiação Restrita. Brasília: ANATEL, 2017.

ASTM INTERNATIONAL. **ASTM E104-20**: Standard Practice for Maintaining Constant Relative Humidity by Means of Aqueous Solutions. West Conshohocken, PA: ASTM International, 2020.

BORGES, P. H. M. et al. Automação de baixo custo da iluminação artificial para aves de corte. In: **Open Science Research II**. Guarujá: Editora Científica Digital, 2022. Disponível em: <https://downloads.editoracientifica.com.br/articles/220207607.pdf>.

BOSCH SENSORTEC. **BME280 Combined Humidity and Pressure Sensor — Datasheet (BST-BME280-DS002)**. Reutlingen: Bosch Sensortec GmbH, 2022.

CAMPOS JUNIOR, J. **Monitoramento e controle da amônia no ambiente de alojamento de frangos de corte utilizando o Aerem NH3 Controller**. 2021. Dissertação (Mestrado) — Faculdade de Ciências Agronômicas, Universidade Estadual Paulista (UNESP), Botucatu, 2021. Disponível em: <https://repositorio.unesp.br/entities/publication/9e4ac2a6-234d-4344-8481-e5da4101d650>.

CIGR — PEDERSEN, S.; SÄLLVIK, K. **4th Report of Working Group on Climatization of Animal Houses**: Heat and Moisture Production at Animal and House Levels. Horsens: Danish Institute of Agricultural Sciences, 2002.

EMBRAPA SUÍNOS E AVES. **Central de Inteligência de Aves e Suínos (CIAS)**: Custos de Produção de Frango de Corte no Paraná. Concórdia: Embrapa, 2024. Disponível em: <https://www.embrapa.br/suinos-e-aves/cias>.

HERREIRA, M. M. Z. **Projeto de automação de baixo custo para um aviário baseado em internet das coisas**. 2025. Trabalho de Conclusão de Curso (Graduação) — Universidade Tecnológica Federal do Paraná (UTFPR), 2025. Disponível em: <https://portaldeinformacao.utfpr.edu.br/Record/riut-1-37113/Details>.

IBGE — INSTITUTO BRASILEIRO DE GEOGRAFIA E ESTATÍSTICA. **Pesquisa da Pecuária Municipal (PPM — Tabela SIDRA 3939)**. Rio de Janeiro: IBGE, 2024.

IDR-PARANÁ — INSTITUTO DE DESENVOLVIMENTO RURAL DO PARANÁ (IAPAR-EMATER). **Cartas Climáticas do Paraná — Classificação de Köppen e Normais Climatológicas**. Londrina: IDR-Paraná, 2024.

IEC — INTERNATIONAL ELECTROTECHNICAL COMMISSION. **IEC 60812**: Failure modes and effects analysis (FMEA and FMECA). Geneva: IEC, 2018.

NUNES, E. F.; CAPPELLI, N. L.; UMEZU, C. K. Avaliação da propagação de sinais de radiofrequência para tecnologia Zigbee em granja de frango de corte. **Revista Brasileira de Engenharia Agrícola e Ambiental (Agriambi)**, Campina Grande, v. 15, n. 1, p. 102–107, 2011. Disponível em: <https://www.scielo.br/j/rbeaa/a/HSW4gH9DvN4CXtfDqdtPwKv/?lang=pt>.

NUNES, G. C. **Sistema de monitoração alimentar de animais em IoT**. 2023. Trabalho de Conclusão de Curso (Graduação) — Universidade Federal de Santa Catarina (UFSC), 2023. Disponível em: <https://repositorio.ufsc.br/bitstream/handle/123456789/248659/TCC.pdf?sequence=1&isAllowed=y>.

OLIVEIRA, M. E. **Desenvolvimento de sistema automatizado de monitoramento de ambientes de produção animal, utilizando uma rede de sensores sem fio**. 2016. Dissertação (Mestrado) — Faculdade de Zootecnia e Engenharia de Alimentos, Universidade de São Paulo (USP/FZEA), Pirassununga, 2016. Disponível em: <https://teses.usp.br/teses/disponiveis/74/74134/tde-01062016-102252/pt-br.html>.

SAKATA, G. Y. A. **Desenvolvimento de infraestrutura IoT para monitoramento das condições ambientais na avicultura**. 2025. Dissertação (Mestrado) — Universidade Estadual Paulista (UNESP), 2025. Disponível em: <https://repositorio.unesp.br/entities/publication/8385654a-8a9b-4ad1-bc85-018d14ee6dd4>.

SANTOS, C. R. B.; BORGES, E. P. C. Sistema de monitoramento de baixo custo para galpões avícolas de pequeno porte utilizando IoT. **ForScience**, Formiga (IFMG), 2022. Disponível em: <https://forscience.ifmg.edu.br/index.php/forscience/pt_BR/article/view/1116>.

SEAB/DERAL — SECRETARIA DE ESTADO DA AGRICULTURA E DO ABASTECIMENTO DO PARANÁ. **Valor Bruto da Produção Agropecuária (VBP) do Paraná — Ciclos 2023–2024**. Curitiba: SEAB/DERAL, 2024.

STULL, R. Wet-bulb temperature from relative humidity and air temperature. **Journal of Applied Meteorology and Climatology**, v. 50, n. 11, p. 2267–2269, 2011.

THOM, E. C. The Discomfort Index. **Weatherwise**, v. 12, n. 2, p. 57–61, 1959.

TIMBOLA, G. **Automação microcontrolada da ventilação mínima em uma granja de frangos de corte a partir de sensores de amônia e dióxido de carbono**. 2026. Trabalho de Conclusão de Curso (Graduação) — Universidade Tecnológica Federal do Paraná (UTFPR), 2026. Disponível em: <https://portaldeinformacao.utfpr.edu.br/Record/riut-1-39417/Details>.

TRUJILLO, P. A. R. **Avi-Sense ViewFarm: automação dos parâmetros ambientais de um aviário de galinhas de postura**. 2024. Dissertação (Mestrado) — Faculdade de Zootecnia e Engenharia de Alimentos, Universidade de São Paulo (USP/FZEA), Pirassununga, 2024. Disponível em: <https://teses.usp.br/teses/disponiveis/74/74134/tde-25042025-101130/pt-br.html>.

WINSEN ELECTRONICS. **MQ-135, MQ-137 and MH-Z19B Gas Sensor Datasheets**. Zhengzhou: Winsen Electronics Technology Co., 2022.

XIMENES, E. L.; CHWESZCZUK, M. B. **Desenvolvimento de uma arquitetura IOT para sensoriamento de aviários**. 2022. Trabalho de Conclusão de Curso (Graduação) — Universidade Tecnológica Federal do Paraná (UTFPR), 2022. Disponível em: <https://repositorio.utfpr.edu.br/items/2a37e958-ff80-49fb-a115-1b811181036a>.
