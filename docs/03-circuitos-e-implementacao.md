# 03 — Esquemas Elétricos, Circuitos Desenhados (SVG) e Guia de Implementação

> **Projeto:** AviSense-OestePR — PPGTCA / TCA29 (UTFPR — Câmpus Medianeira)  
> **Escopo:** Engenharia elétrica detalhada pino a pino dos nós de sensoriamento, módulo de atuadores (relés optoacoplados + MOSFET PWM / VFD), condicionamento de sinais ($5\text{ V} \to 3{,}3\text{ V}$), proteção contra interferência eletromagnética (EMI), orçamento de corrente, topologia de rede rural (`ESP-NOW` + `LoRa 915 MHz AU915`) e protocolo passo a passo de montagem e comissionamento.

---

## 1. Princípios de Projeto Eletrônico para Ambiente Avícola

Projetar hardware de baixo custo para um galpão avícola exige rigor superior ao de uma bancada didática convencional. A eletrônica de campo no Oeste do Paraná enfrenta simultaneamente cinco agressores físicos:
1. **Incompatibilidade de níveis lógicos ($5\text{ V}$ vs. $3{,}3\text{ V}$):** sensores econômicos (`MQ-135`, `MQ-137`, `HC-SR04`, `YF-S201`) operam em $5\text{ V}$, enquanto os pinos GPIO do `ESP32` admitem no máximo $3{,}6\text{ V}$ (tensão nominal $3{,}3\text{ V}$).
2. **Transientes indutivos e EMI:** o chaveamento de exaustores trifásicos ($1\text{–}1{,}5\text{ CV}$), bombas de nebulização e motores helicoidais de comedouros injeta picos de centenas de volts na rede elétrica e nos cabos de sinal, provocando travamentos ou reinícios (*watchdog reset*) do microcontrolador.
3. **Instabilidade elétrica rural:** quedas de tensão (*brownouts*) e surtos atmosféricos na rede rural (Copel) exigem proteção por fusível PTC, supressor TVS e nobreak DC no gateway.
4. **Atmosfera corrosiva e particulada:** amônia ($\text{NH}_3$), umidade acima de $90\%$ durante nebulização e poeira orgânica fina de cama de frango oxidam placas de cobre expostas e obstruem sensores MEMS.
5. **Segurança e continuidade (*Fail-Safe*):** em um aviário com $15.000$ a $30.000$ aves, uma falha no microcontrolador ou na internet jamais pode deixar exaustores desligados no verão ou aquecedores travados ligados no inverno.

Todos os esquemas abaixo seguem o mesmo mapa de pinos padronizado que será implementado no firmware do **Ciclo 07** (`firmware/avisense_oestepr/`).

---

## 2. Esquema 01 — Nó Sensor de Ambiência (`ESP32` + `BME280` + `MQ-135/137` + `BH1750` + `DS18B20` + `MH-Z19B`)

![Esquema 01 — Nó Sensor de Ambiência Avícola](../circuitos/01-no-sensor-esp32-ambiencia.svg)

> **Arquivo vetorial (zoom sem perda):** [`circuitos/01-no-sensor-esp32-ambiencia.svg`](../circuitos/01-no-sensor-esp32-ambiencia.svg)

### 2.1 Tabela de Pinagem Completa — Nó de Ambiência (Nós 1, 2 e 3)

| Pino ESP32 DevKit v1 | Função / Barramento | Periférico Conectado | Pino no Módulo | Nível Elétrico | Condicionamento / Observação Crítica |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **`VIN`** | Entrada de energia | Fonte 5 V DC (2 A) | `+5V_PROT` | $5{,}0\text{ V}$ | Após PTC `1,5 A` + TVS `SMBJ5.0A` + `470 µF` + `100 nF` |
| **`3V3`** | Saída regulada | `BME280`, `BH1750`, `DS18B20`, pull-ups | `VCC` / `VDD` | $3{,}3\text{ V}$ | Capacitor `100 nF` junto a cada módulo I2C |
| **`GND`** | Referência comum | Todos os módulos do nó | `GND` | $0\text{ V}$ | Retorno em estrela (separar retorno do aquecedor MOX do divisor ADC) |
| **`GPIO21`** | I2C `SDA` | `BME280` (`0x76`) + `BH1750` (`0x23`) | `SDA` | $3{,}3\text{ V}$ | Pull-up externo `4,7 kΩ` para `3V3` (ou `2,2 kΩ` para cabos até 1 m) |
| **`GPIO22`** | I2C `SCL` | `BME280` (`0x76`) + `BH1750` (`0x23`) | `SCL` | $3{,}3\text{ V}$ | Pull-up externo `4,7 kΩ` para `3V3`; clock 100 kHz p/ imunidade a ruído |
| **`GPIO34`** | `ADC1_CH6` (só entrada) | `MQ-135` (ou `MQ-137` upgrade $\text{NH}_3$) | `A0` (via divisor) | $0\text{–}3{,}0\text{ V}$ | **Divisor obrigatório:** $R_1 = 10\text{ k}\Omega$ / $R_2 = 15\text{ k}\Omega$ (1%) + $C_f = 100\text{ nF}$ |
| **`GPIO35`** | `ADC1_CH7` (opcional) | `MQ-135` / `MQ-137` (alarme hardware) | `D0` (via divisor) | $0\text{–}3{,}0\text{ V}$ | Opcional; **nunca usar ADC2** pois conflita com Wi-Fi/ESP-NOW |
| **`GPIO4`** | Barramento `1-Wire` | `DS18B20` Inox IP68 (cama / TGN) | `DQ` (Amarelo) | $3{,}3\text{ V}$ | Pull-up `4,7 kΩ` para `3V3`; ligação 3 fios (não usar *parasite power*) |
| **`GPIO16`** | `UART2 RX` | `MH-Z19B` ($\text{CO}_2$ NDIR 5.000 ppm) | `TX` | $3{,}3\text{ V}$ TTL | Módulo alimentado em `5V_PROT` com capacitor local `220 µF` + `100 nF` |
| **`GPIO17`** | `UART2 TX` | `MH-Z19B` ($\text{CO}_2$ NDIR 5.000 ppm) | `RX` | $3{,}3\text{ V}$ TTL | Usado no boot p/ enviar comando de desativação do ABC (`0x79 0x00`) |
| **`GPIO13`** | Entrada digital | Botão de calibração / tara local | `BTN_CAL` | $3{,}3\text{ V}$ | `INPUT_PULLUP` interno; fecha para GND |
| **`GPIO2`** | Saída digital | LED de status (onboard) | `LED_STAT` | $3{,}3\text{ V}$ | Sem carga externa pesada (*strapping pin*) |

### 2.2 Cálculos de Condicionamento de Sinal (Nó de Ambiência)

#### a) Divisor Resistivo e Filtro RC Anti-Aliasing para `MQ-135` / `MQ-137`
A saída analógica `A0` do módulo MOX varia entre $0\text{ V}$ e $V_c = 5{,}0\text{ V}$. Para enquadrar o sinal na faixa linear do `ADC1` do ESP32 (atenuação `ADC_11db`, útil até $\approx 3{,}1\text{ V}$), dimensionam-se resistores de filme metálico ($1\%$) $R_1 = 10\text{ k}\Omega$ e $R_2 = 15\text{ k}\Omega$:

$$k_{\text{div}} = \frac{R_2}{R_1 + R_2} = \frac{15}{10 + 15} = 0{,}60 \quad \Longrightarrow \quad V_{\text{ADC,máx}} = 5{,}0 \times 0{,}60 = 3{,}00\text{ V}$$

Para reconstruir a tensão real sobre o resistor de carga do sensor ($V_{RL}$) no firmware a partir da tensão medida pelo ADC ($V_{\text{ADC}}$) e obter a resistência sensível $R_s$:

$$V_{RL} = \frac{V_{\text{ADC}}}{0{,}60} \qquad \Longrightarrow \qquad R_s = R_L \cdot \left(\frac{V_c - V_{RL}}{V_{RL}}\right)$$

Em paralelo com $R_2$, adiciona-se um capacitor cerâmico $C_f = 100\text{ nF}$ (X7R/C0G), formando um filtro passa-baixas RC cuja frequência de corte é determinada pela impedância de Thévenin do divisor ($R_{\text{th}} = R_1 \parallel R_2 = 6{,}0\text{ k}\Omega$):

$$f_c = \frac{1}{2\pi \cdot R_{\text{th}} \cdot C_f} = \frac{1}{2\pi \cdot 6.000 \cdot 100 \times 10^{-9}} \approx 265\text{ Hz}$$

Como a dinâmica química de amônia em um aviário ocorre na escala de segundos a minutos ($< 0{,}1\text{ Hz}$), o corte em $265\text{ Hz}$ atenua fortemente ruídos de alta frequência de fontes chaveadas e rádio RF sem introduzir atraso mensurável.

> **Modificação crítica no módulo `MQ-135` / `MQ-137`:** módulos genéricos comerciais frequentemente trazem um resistor SMD `102` ($R_L = 1\text{ k}\Omega$) soldado na placa. Contudo, os *datasheets* da Winsen especificam $R_L \in [10\text{ k}\Omega;\,47\text{ k}\Omega]$ para que $V_{RL}$ opere na região de maior sensibilidade entre $5$ e $50\text{ ppm}$ de $\text{NH}_3$. Recomenda-se substituir o SMD de $1\text{ k}\Omega$ por um resistor de precisão de **$20\text{ k}\Omega$** (no `MQ-135`) ou **$47\text{ k}\Omega$** (no `MQ-137`) antes do *burn-in* de $48\text{ h}$.

#### b) Dimensionamento de Pull-ups `I2C` e `1-Wire`
- O barramento `I2C` (`GPIO21`/`GPIO22`) opera com coletor/dreno aberto. Os pull-ups internos do ESP32 ($\approx 45\text{ k}\Omega$) são altos demais e produzem bordas de subida arredondadas suscetíveis a ruído.
- Com módulos montados na mesma caixa IP65 (capacitância de barramento $C_{\text{bus}} < 50\text{ pF}$), resistores de **$4{,}7\text{ k}\Omega$** para $3{,}3\text{ V}$ (consumo de apenas $0{,}7\text{ mA}$ em nível baixo) garantem tempo de subida $t_r \approx 0{,}8473 \cdot R_p \cdot C_{\text{bus}} \approx 200\text{ ns}$ (folgado frente ao limite de $1.000\text{ ns}$ do *Standard Mode* a $100\text{ kHz}$).
- Caso o sensor `BME280`/`BH1750` fique em cabo blindado de $0{,}5\text{ a }1{,}0\text{ m}$, reduzir para **$2{,}2\text{ k}\Omega$** e manter o clock I2C em `100 kHz` (ou `50 kHz`) no firmware.

### 2.3 Orçamento de Corrente e Fonte de Alimentação (Nó de Ambiência)

| Componente | Tensão | Corrente Média | Corrente de Pico | Observação |
| :--- | :---: | :---: | :---: | :--- |
| **ESP32 DevKit v1** (Wi-Fi / ESP-NOW ativo) | $5\text{ V}$ (`VIN`) | $160\text{ mA}$ | $350\text{ mA}$ | Picos curtos de TX RF (~1 ms) |
| **MQ-135 ou MQ-137** (aquecedor Ni-Cr) | $5\text{ V}$ | $180\text{ mA}$ | $190\text{ mA}$ | Contínuo; exige ripple $< 50\text{ mV}$ |
| **MH-Z19B** ($\text{CO}_2$ NDIR — opcional) | $5\text{ V}$ | $60\text{ mA}$ | $150\text{ mA}$ | Pulso da lâmpada IR a cada ~2 s |
| **BME280** (Forced Mode 0,2 Hz) | $3{,}3\text{ V}$ | $< 0{,}01\text{ mA}$ | $0{,}7\text{ mA}$ | Desprezível |
| **BH1750** + **DS18B20** | $3{,}3\text{ V}$ | $1{,}6\text{ mA}$ | $2{,}0\text{ mA}$ | Conversão 1-Wire 750 ms |
| **Total do Nó Completo** | **$5{,}0\text{ V}$** | **$\approx 402\text{ mA}$** | **$\approx 693\text{ mA}$** | **Especificar fonte regulada `5 V / 2 A` (folga $> 2{,}8\times$)** |

---

## 3. Esquema 02 — Módulo de Atuadores (Relés Optoacoplados 4 Canais + MOSFET PWM + Proteção EMI)

![Esquema 02 — Módulo de Atuadores Relé Optoacoplado e MOSFET PWM](../circuitos/02-modulo-atuadores-rele-pwm.svg)

> **Arquivo vetorial (zoom sem perda):** [`circuitos/02-modulo-atuadores-rele-pwm.svg`](../circuitos/02-modulo-atuadores-rele-pwm.svg)

### 3.1 Tabela de Pinagem — Estágio de Atuação (Nó 3 / Controlador)

| Pino ESP32 | Canal / Carga Controlada | Interface de Acionamento | Estágio de Potência (Campo) | Proteção Obrigatória |
| :--- | :--- | :--- | :--- | :--- |
| **`GPIO26`** | **Canal 1 (`IN1`)** — Ventilação Mínima / Exaustor Estágio 1 | Optoacoplador `PC817` + Relé `K1` (10 A) | Contator AC (`WEG CWM18`) + Relé térmico | Snubber RC (`100 Ω 1W` + `100 nF X2 275 VAC`) + MOV `275 VAC` |
| **`GPIO27`** | **Canal 2 (`IN2`)** — Nebulização / Bomba Evaporativa | Optoacoplador `PC817` + Relé `K2` (10 A) | Contator / Solenoide 220 V | Snubber RC + Varistor MOV `275 VAC` |
| **`GPIO14`** | **Canal 3 (`IN3`)** — Iluminação LED (Fotoperíodo) | Optoacoplador `PC817` + Relé `K3` (10 A) | Driver LED 220 V (via contator se $> 3\text{ A}$) | Disjuntor curva C; evitar pico *inrush* direto no relé PCB |
| **`GPIO33`** | **Canal 4 (`IN4`)** — Aquecimento (Campânula / Fornalha) | Optoacoplador `PC817` + Relé `K4` (10 A) | Contator + **Termostato mecânico em série** | Corte físico *fail-safe* em $+38\,^\circ\text{C}$ |
| **`GPIO25`** | **Canal PWM** — Ventilação Gradual (`LEDC 25 kHz`) | $R_g = 220\,\Omega$, $R_{pd} = 10\text{ k}\Omega$ → `IRLZ44N` (bancada 12 V) | **Campo:** módulo `PWM → 0–10 V` → Inversor VFD | Diodo Flyback Schottky **`1N5822`** em antiparalelo (DC) |

### 3.2 Regra de Ouro da Isolação Galvânica (`JD-VCC`)

Módulos comerciais de 4 relés (tipo *Songle SRD-05VDC-SL-C* com optoacopladores `PC817`) frequentemente vêm com um jumper ligando `JD-VCC` a `VCC`. Se esse jumper for mantido, o optoacoplador **perde totalmente sua função de isolamento**, pois a bobina do relé passa a compartilhar a mesma fonte e o mesmo terra do ESP32.

**Procedimento obrigatório no AviSense-OestePR:**
1. **Remover fisicamente o jumper `JD-VCC / VCC`**;
2. Conectar o pino **`VCC`** da barra de entrada ao **`3V3`** do ESP32 (alimenta apenas o anodo dos LEDs internos dos `PC817` em lógica ativo-baixo);
3. **NÃO conectar o pino `GND` da barra de entrada ao `GND` do ESP32** (o retorno dos LEDs ocorre pelos próprios GPIOs em nível `LOW`);
4. Conectar uma **segunda fonte isolada de $5\text{ V} / 1\text{ A}$** nos pinos **`JD-VCC`** e **`GND`** do bloco das bobinas (cada bobina drena $\approx 70\text{ mA}$; 4 relés simultâneos = $280\text{ mA}$);
5. Adicionar resistores de pull-up de $10\text{ k}\Omega$ nos pinos `IN1`–`IN4` (e inicializar os pinos como `HIGH` antes de `pinMode(..., OUTPUT)` no `setup()`), impedindo o acionamento involuntário de cargas durante a reinicialização do ESP32.

### 3.3 Dimensionamento do Estágio MOSFET PWM (`IRLZ44N`) e Adaptação para Inversor VFD

- **Por que `IRLZ44N` e não `IRF540N` ou `IRFZ44N`?** O sufixo **`L`** indica *Logic-Level*: sua tensão de limiar $V_{GS(\text{th})}$ situa-se entre $1{,}0$ e $2{,}0\text{ V}$, entrando em condução plena já com $V_{GS} = 3{,}3\text{ V}$ do ESP32 ($R_{DS(\text{on})} \approx 28\text{–}35\text{ m}\Omega$). Um `IRFZ44N` comum exige $V_{GS} \ge 6\text{–}10\text{ V}$ e superaqueceria na região linear quando acionado diretamente em $3{,}3\text{ V}$.
- **Dissipação térmica em bancada ($12\text{ V} / 2\text{ A}$):**
  $$P_D = I_D^2 \cdot R_{DS(\text{on})} = 2^2 \times 0{,}035 = 0{,}14\text{ W}$$
  Abaixo de $0{,}2\text{ W}$, o encapsulamento TO-220 opera praticamente frio mesmo sem dissipador grande (usar pequeno dissipador de alumínio por margem de segurança).
- **Resistor de Gate ($R_g = 220\,\Omega$) e Pull-down ($R_{pd} = 10\text{ k}\Omega$):** $R_g$ limita a corrente instantânea de carga da capacitância de gate ($C_{iss} \approx 1.700\text{ pF}$) em $I_{\text{pico}} = \frac{3{,}3\text{ V}}{220\,\Omega} = 15\text{ mA}$ (dentro do limite seguro do pino do ESP32) e amortece oscilações parasitas. $R_{pd}$ mantém o MOSFET seguramente cortado enquanto o pino `GPIO25` está em alta impedância no boot.
- **Diodo Flyback (`1N5822` Schottky 3 A / 40 V):** ao interromper a corrente de um motor DC indutivo a $25\text{ kHz}$, a força contraeletromotriz $V = -L \frac{di}{dt}$ destruiria o MOSFET em microssegundos. O `1N5822` (comutação ultrarrápida, $V_f \approx 0{,}45\text{ V}$) provê caminho fechado seguro para a energia magnética armazenada no enrolamento.
- **Adaptação Industrial para Galpões Comerciais (220/380 V Trifásico):** exaustores avícolas de $50''$ ($1\text{–}1{,}5\text{ CV}$) não são acionados por MOSFET DC, mas por **Inversores de Frequência (VFD)** (ex.: WEG CFW300). O mesmo sinal `GPIO25` (`PWM 25 kHz`) alimenta um conversor isolado `PWM → 0–10 V` (filtro RC + amplificador operacional `LM358` com ganho $G = 10 / 3{,}3 \approx 3{,}03$), modulando a velocidade do exaustor de $30\%$ a $100\%$ com economia energética de até $40\%$ (Lei da Afinidade de ventiladores: $P \propto \omega^3$).

---

## 4. Esquema 03 — Nó de Manejo: Silo de Ração, Vazão de Água e Balança de Aves

![Esquema 03 — Nó de Manejo Silo Água e Balança](../circuitos/03-no-racao-agua-ultrassom-fluxo.svg)

> **Arquivo vetorial (zoom sem perda):** [`circuitos/03-no-racao-agua-ultrassom-fluxo.svg`](../circuitos/03-no-racao-agua-ultrassom-fluxo.svg)

### 4.1 Tabela de Pinagem — Nó 4 (Silo, Hidrômetro e Pesagem)

| Pino ESP32 | Periférico | Pino no Módulo | Tensão | Condicionamento / Regra de Montagem |
| :--- | :--- | :--- | :---: | :--- |
| **`GPIO5`** | `HC-SR04` / `JSN-SR04T` | `TRIG` | $3{,}3\text{ V}$ | Saída direta ($3{,}3\text{ V} > V_{IH} = 2{,}0\text{ V}$ TTL) |
| **`GPIO32`** | `HC-SR04` / `JSN-SR04T` | `ECHO` (via divisor) | $3{,}0\text{ V}$ | **Divisor rápido obrigatório:** $R_1 = 2{,}2\text{ k}\Omega$ / $R_2 = 3{,}3\text{ k}\Omega$ ($5\text{ V} \to 3{,}00\text{ V}$) |
| **`GPIO18`** | `YF-S201` (Fluxo de água) | `PULSO` (Amarelo) | $3{,}0\text{ V}$ | Pull-up `10 kΩ` p/ 5 V + Divisor `2,2 kΩ` / `3,3 kΩ` + `10 nF` → IRQ `IRAM_ATTR` |
| **`GPIO19`** | `HX711` (ADC 24 bits) | `DOUT` | $3{,}3\text{ V}$ | Alimentar `HX711` em `3V3` (ou versão dual `VCC=5V`/`VDD=3V3`) |
| **`GPIO23`** | `HX711` (ADC 24 bits) | `PD_SCK` | $3{,}3\text{ V}$ | Serial síncrono proprietário (não é I2C); taxa `10 SPS` p/ rejeição 60 Hz |
| **`GPIO4`** | `DS18B20` Inox (2 sondas) | `DQ` (1-Wire) | $3{,}3\text{ V}$ | Pull-up `4,7 kΩ` p/ `3V3`; Sonda A (ar do silo) + Sonda B (água *nipple*) |

### 4.2 Detalhes Críticos de Engenharia do Nó de Manejo

1. **Impedância dos Divisores Rápidos (`2,2 kΩ` / `3,3 kΩ`):** para pulsos digitais (`ECHO` e `YF-S201`), divisores de alta impedância (como `100 kΩ`) interagem com a capacitância parasita do cabo e da entrada GPIO ($\sim 30\text{–}100\text{ pF}$), degradando o tempo de subida e distorcendo a medição de $\Delta t$ no ultrassom. Com $R_{\text{th}} = 2{,}2\text{ k}\Omega \parallel 3{,}3\text{ k}\Omega = 1{,}32\text{ k}\Omega$, o tempo de subida mantém-se inferior a $0{,}2\,\mu\text{s}$ (erro espacial $< 0{,}04\text{ mm}$) com corrente estática de apenas $0{,}9\text{ mA}$.
2. **Filtro Anti-Ruído no `YF-S201` (`10 nF`):** na vazão máxima de $30\text{ L/min}$, a frequência de pulsos é $f_{\text{máx}} = 7{,}5 \times 30 = 225\text{ Hz}$. O capacitor de $10\text{ nF}$ sobre $R_{\text{th}} = 1{,}32\text{ k}\Omega$ cria um corte em $f_c \approx 12\text{ kHz}$, preservando perfeitamente os pulsos do sensor Hall enquanto filtra espículas de ruído induzidas por motores próximos.
3. **Blindagem da Célula de Carga (`HX711`):** o sinal diferencial da ponte de Wheatstone (`A+` / `A-`) tem amplitude típica de $1\text{–}2\text{ mV/V}$ (apenas $3{,}3\text{ a }6{,}6\text{ mV}$ no fundo de escala em $3{,}3\text{ V}$). Por isso:
   - O `HX711` deve ser instalado a **menos de $1\text{ m}$** da célula de carga;
   - Utilizar **cabo de 4 vias par trançado com malha de cobre blindada**;
   - Aterrar a malha **exclusivamente em um único ponto** no `GND` do módulo `HX711` (jamais aterrar nas duas pontas para evitar *ground loop*);
   - Configurar o pino `RATE` do `HX711` em `LOW` (**$10\text{ SPS}$**), que ativa o filtro digital interno de rejeição simultânea de $50\text{ Hz}$ e $60\text{ Hz}$ (rede elétrica brasileira).
4. **Compensação Térmica do Ultrassom no Silo:** a Sonda A (`DS18B20`) mede a temperatura do ar no topo do silo metálico, corrigindo em tempo real $v_{\text{som}}(T) = 331{,}3 + 0{,}606 \cdot T$ e eliminando o erro de $+12\text{ a }+18\text{ cm}$ sob insolação intensa no Oeste do Paraná.

---

## 5. Esquema 04 — Topologia de Rede Rural e Distribuição no Galpão (`ESP-NOW` + `LoRa 915 MHz` + `MQTT`)

![Esquema 04 — Topologia de Rede Rural LoRa e ESP-NOW](../circuitos/04-topologia-rede-rural-lora-espnow.svg)

> **Arquivo vetorial (zoom sem perda):** [`circuitos/04-topologia-rede-rural-lora-espnow.svg`](../circuitos/04-topologia-rede-rural-lora-espnow.svg)

### 5.1 Pinagem do Gateway de Borda (`ESP32` + `LoRa SX1276 915 MHz` + `MicroSD` + `RTC DS3231` + `OLED`)

Para que o Gateway da Camada 2 seja completamente replicável em laboratório ou campo, a tabela abaixo padroniza as conexões SPI e I2C sem conflito de pinos:

| Pino ESP32 | Barramento | Módulo | Pino no Módulo | Observação |
| :--- | :--- | :--- | :--- | :--- |
| **`GPIO18` / `19` / `23`** | `VSPI` (`SCK`/`MISO`/`MOSI`) | `LoRa SX1276` (915 MHz) + `MicroSD` | `SCK` / `MISO` / `MOSI` | Barramento SPI compartilhado com pinos `CS` distintos |
| **`GPIO5`** | `SPI CS1` | `LoRa SX1276 / RFM95W` | `NSS` (`CS`) | Seleção do transceptor LoRa (alimentação estrita **`3,3 V`**!) |
| **`GPIO14`** | Digital Out | `LoRa SX1276 / RFM95W` | `RST` | Reset por hardware do rádio |
| **`GPIO26`** | Digital IRQ | `LoRa SX1276 / RFM95W` | `DIO0` | Interrupção de pacote recebido (`RX_DONE`) |
| **`GPIO15`** | `SPI CS2` | Módulo `MicroSD` | `CS` | Buffer offline CSV (gravação quando link externo cai) |
| **`GPIO21` / `22`** | `I2C` (`SDA`/`SCL`) | `RTC DS3231` (`0x68`) + `OLED SSD1306` (`0x3C`) | `SDA` / `SCL` | Carimbo de data/hora real offline + painel local do granjeiro |
| **`GPIO34`** | `ADC1_CH6` | Divisor tensão bateria 12 V (`33 kΩ` / `10 kΩ`) | `V_BAT` | Monitora bateria do nobreak e detecta queda da rede Copel |
| **`GPIO27`** | Digital Out | Relé / MOSFET Sirene 12 V | `SIRENE` | Alarme acústico local independente de internet |

### 5.2 Justificativa Técnica da Arquitetura Híbrida (`ESP-NOW` + `LoRa AU915`)

| Critério | `ESP-NOW` (Intra-Galpão) | `LoRa 915 MHz` (Galpão → Sede) | Wi-Fi Direto (Comparativo) |
| :--- | :--- | :--- | :--- |
| **Frequência / Norma Brasil** | $2{,}4\text{ GHz}$ (ISM livre) | $915\text{–}928\text{ MHz}$ (`AU915`, ANATEL Res. 680/2017) | $2{,}4\text{ GHz}$ |
| **Alcance prático em granja** | $50\text{–}120\text{ m}$ (visada sob forro) | $1\text{–}5\text{ km}$ (atravessa mata ciliar e relevo) | $25\text{–}50\text{ m}$ (cai com telha metálica) |
| **Dependência de roteador** | Nenhuma (ponto-a-multiponto direto) | Nenhuma (gateway próprio na sede) | Alta (falha se roteador reiniciar) |
| **Tamanho do pacote / Latência** | Até $250\text{ B}$ / $< 5\text{ ms}$ | $20\text{–}50\text{ B}$ / $100\text{–}400\text{ ms}$ (SF9) | Ilimitado / $20\text{–}200\text{ ms}$ |
| **Uso no AviSense-OestePR** | Nós 1, 2, 3 e 4 → Gateway de Borda | Gateway do(s) Galpão(ões) → Sede da Granja | Alternativa simples em galpão único já coberto |

---

## 6. Proteção Mecânica, Aterramento e Boas Práticas de Instalação (NBR 5410)

Para garantir durabilidade mínima de múltiplos lotes (ciclos de 42–48 dias + vazio sanitário com lavagem de alta pressão e desinfecção química), todo nó implantado em aviário deve observar:

1. **Invólucro e Prensa-Cabos (IP65):**
   - Utilizar caixa hermética em ABS/policarbonato IP65 com junta de silicone;
   - Instalar **todos os prensa-cabos (`PG7`/`PG9`) na face inferior** com curva em "U" (*drip loop* / pingadeira) para impedir que condensação ou água de lavagem escorra pelo cabo para dentro da placa;
   - Revestir a placa montada (exceto conectores e orifícios de sensores!) com **verniz isolante acrílico (*conformal coating*)** contra corrosão por vapores de $\text{NH}_3$.
2. **Câmara Ventilada de Sensores:**
   - Os sensores `BME280`, `MQ-135/137` e `MH-Z19B` ficam em uma câmara inferior aberta para baixo (efeito sino), protegida por **tela fina de aço inox** (anti-besouro-da-cama/*Alphitobius diaperinus* e anti-poeira grossa) e **membrana porosa hidrofóbica ePTFE** diretamente sobre `BME280` e janela óptica do `MH-Z19B`;
   - Durante a lavagem do vazio sanitário com lavadora de alta pressão, encaixar uma **tampa plástica estanque de serviço** (ou erguer o nó até o forro pelo cabo de aço de suspensão).
3. **Proteção contra EMI no Quadro Elétrico (NBR 5410):**
   - Separar fisicamente em canaletas distintas (distância $\ge 15\text{ cm}$) os cabos de potência AC $220/380\text{ V}$ e os cabos de sinal DC $3{,}3/5\text{ V}$;
   - Instalar **DPS (Dispositivo de Proteção contra Surtos)** classe II no quadro da granja (região Oeste do PR apresenta elevada densidade de descargas atmosféricas);
   - Prever **chave seletora física `MANUAL / DESLIGADO / AUTOMÁTICO`** na porta do painel para cada estágio de exaustor e nebulização, permitindo ao produtor assumir controle imediato em qualquer anomalia.

---

## 7. Roteiro Passo a Passo de Montagem e Comissionamento (Bancada → Campo)

| Etapa | Procedimento Prático | Critério de Aprovação (Verificação Obrigatória) |
| :---: | :--- | :--- |
| **1** | **Teste da Fonte 5 V e Proteções (sem o ESP32 conectado)** | Medir com multímetro `5,00 V ± 0,10 V` no barramento `5V_PROT`; conferir polaridade de `C1` (`470 µF`) e do diodo TVS `SMBJ5.0A`. |
| **2** | **Validação dos Divisores Resistivos (sem o ESP32 conectado)** | Aplicar `5,00 V` na entrada `A0` (MQ), `ECHO` (HC-SR04) e `PULSO` (YF-S201) e confirmar **`2,95–3,05 V`** nos pinos de saída para o ESP32. |
| **3** | **Teste do Barramento I2C e 1-Wire** | Conectar ESP32, rodar scanner I2C e confirmar exatamente `0x76` (`BME280`, `chip_id == 0x60`), `0x23` (`BH1750`) e família `0x28` (`DS18B20`). |
| **4** | **Burn-in do Sensor de Gás (`MQ-135` / `MQ-137`)** | Manter o sensor energizado em ar limpo por **$\ge 48\text{ h}$** contínuas antes de registrar $R_0$ e executar a calibração do Ciclo 05. |
| **5** | **Comissionamento de Atuadores e Teste EMI** | Confirmar jumper `JD-VCC` removido; acionar os 4 relés e o PWM de $0\%$ a $100\%$ com carga indutiva real por $30\text{ min}$ monitorando o *uptime* do ESP32 (deve haver **zero resets**). |
| **6** | **Ensaio de Perda de Rede (*Fail-Safe*)** | Desligar roteador/gateway e simular $T > 33\,^\circ\text{C}$: o Nó 3 deve manter exaustores e nebulização operando de forma autônoma e o Gateway deve registrar o CSV no `MicroSD`. |
| **7** | **Instalação Física no Aviário** | Posicionar nós de ambiência a **$0{,}30\text{–}0{,}50\text{ m}$ acima da cama**, fora do jato direto dos nebulizadores, com gaiola anti-bicagem e cabo de elevação. |

---

## 8. Referências Técnicas de Engenharia Utilizadas neste Módulo

- **Espressif Systems.** *ESP32 Series Datasheet* e *ESP32 Technical Reference Manual* (pinos de *strapping*, limitações ADC1/ADC2 e controlador LEDC PWM).
- **Bosch Sensortec.** *BME280 Combined Humidity and Pressure Sensor Datasheet* (Modo *Forced*, *oversampling* e registro `chip_id = 0x60`).
- **Winsen Electronics.** *MQ-135*, *MQ-137* e *MH-Z19B Datasheets* (faixa de $R_L$, *burn-in* de 48 h, estabilidade de $V_H$ e desativação de ABC).
- **Avia Semiconductor.** *HX711 24-Bit Analog-to-Digital Converter Datasheet* (taxa de 10 SPS e rejeição 50/60 Hz).
- **ABNT NBR 5410.** *Instalações elétricas de baixa tensão* (separação de circuitos de potência e sinal, proteção contra surtos DPS e dispositivos diferenciais DR).
- **ANATEL — Resolução nº 680/2017.** Regulamento sobre Equipamentos de Radiocomunicação de Radiação Restrita (faixa ISM $915\text{–}928\text{ MHz}$ — `AU915`).
- **Trujillo (USP/FZEA, 2024)**, **Timbola (UTFPR, 2026)**, **Nunes (UFSC, 2023)** e **Ximenes & Chweszczuk (UTFPR, 2022)** — referências acadêmicas catalogadas em [`docs/01-arquitetura-e-escopo.md`](01-arquitetura-e-escopo.md).
