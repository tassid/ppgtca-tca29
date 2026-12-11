# 02 — Catálogo Técnico Completo de Sensores de Baixo Custo na Avicultura

> **Projeto:** AviSense-OestePR — PPGTCA / TCA29 (UTFPR — Câmpus Medianeira)  
> **Escopo:** Análise instrumental, físico-química, elétrica e zootécnica de **10 famílias de sensores de baixo custo** aplicáveis a aviários de corte e postura, com foco em exatidão, limitações reais de granja e compatibilidade com microcontroladores **ESP32**.

---

## 1. Fundamentos Instrumentais e Metrologia Aplicada (TCA29)

A escolha de um sensor para um galpão avícola — ambiente caracterizado por **poeira orgânica fina (cama de frango e descamação de penas)**, **gases corrosivos ($\text{NH}_3$ e traços de $\text{H}_2\text{S}$)**, **umidade relativa elevada durante nebulização (até $> 90\%$)** e **interferência eletromagnética (EMI)** de motores trifásicos de exaustores — exige avaliar grandezas metrológicas que vão além do preço de compra:

| Parâmetro Metrológico | Definição Prática na Instrumentação Avícola | Impacto na Tomada de Decisão |
| :--- | :--- | :--- |
| **Faixa de medição (*Range*)** | Intervalo entre o menor e o maior valor mensurável dentro das especificações do fabricante | Um sensor de $\text{CO}_2$ limitado a $2.000\text{ ppm}$ satura no inverno, quando galpões fechados atingem $3.000\text{–}4.500\text{ ppm}$ |
| **Exatidão (*Accuracy*)** | Proximidade entre o valor medido e o valor verdadeiro (padrão de referência) | Erro de $\pm 2\,^\circ\text{C}$ (ex.: `DHT11`) distorce o ITU e dispara exaustores fora de hora |
| **Precisão / Repetibilidade** | Dispersão entre leituras sucessivas sob mesmas condições (quantificada pelo desvio-padrão $s$) | Baixa repetibilidade gera chaveamento excessivo (*chattering*) de relés |
| **Resolução** | Menor incremento detectável na grandeza física (digital ou via ADC) | O `DHT11` tem resolução inteira ($1\,^\circ\text{C}$ / $1\%\text{ UR}$); o `BME280` alcança $0{,}01\,^\circ\text{C}$ |
| **Seletividade / Sensibilidade cruzada** | Capacidade de responder apenas ao analito-alvo sem sofrer interferência de outros compostos | Sensores MOX (`MQ-135`) reagem simultaneamente a $\text{NH}_3$, $\text{CO}_2$, etanol, fumaça e umidade |
| **Tempo de resposta ($t_{90}$)** | Tempo para o sinal atingir $90\%$ do valor final após um degrau na grandeza | Sensores térmicos encapsulados em inox (`DS18B20`) respondem mais lentamente no ar do que na água |
| **Deriva (*Drift*) e *Burn-in*** | Deslocamento gradual da linha de base ao longo do tempo e período inicial de estabilização | Sensores `MQ-135`/`MQ-137` exigem $\ge 48\text{ h}$ de pré-aquecimento inicial e recalibração periódica |

### 1.1 Restrições Elétricas e de Conversão A/D no ESP32

Como o **ESP32 DevKit v1** é a plataforma base do **AviSense-OestePR**, três características de hardware condicionam toda a camada de sensoriamento:
1. **Tensão lógica estrita de $3{,}3\text{ V}$:** pinos GPIO do ESP32 **não são tolerantes a $5\text{ V}$**. Todo sensor alimentado em $5\text{ V}$ com saída analógica ou digital em $5\text{ V}$ (`MQ-135`, `MQ-137`, `HC-SR04` pino `ECHO`, `YF-S201`) exige **divisor resistivo** ou **conversor de nível lógico**.
2. **Não linearidade do ADC interno (12 bits, $0\text{–}4095$):** a resolução teórica com atenuação de $11\text{ dB}$ ($\approx 0\text{–}3{,}1\text{ V}$) é $\Delta V \approx 0{,}76\text{ mV/LSB}$, porém o ADC SAR do ESP32 apresenta forte não linearidade abaixo de $0{,}15\text{ V}$ e acima de $2{,}6\text{–}3{,}1\text{ V}$, além de ruído intrínseco. Soluções obrigatórias no projeto:
   - Usar exclusivamente o bloco **ADC1** (`GPIO32`–`GPIO39`), pois o **ADC2** fica indisponível quando o Wi-Fi/ESP-NOW está ativo;
   - Aplicar **sobreamostragem** (média de 16–32 amostras + filtro mediana) ou, em projetos comerciais, utilizar um ADC externo I2C de 16 bits (`ADS1115`) para sensores analógicos críticos;
   - Preferir sensores com **ADC integrado e barramento digital** (`BME280`, `BH1750`, `SCD40`, `HX711`).
3. **Orçamento de corrente em $5\text{ V}$:** enquanto o `BME280` consome apenas $3{,}6\,\mu\text{A}$ (a $1\text{ Hz}$), cada sensor químico aquecido (`MQ-135` ou `MQ-137`) drena cerca de $150\text{–}190\text{ mA}$ contínuos no resistor de aquecimento ($\le 950\text{ mW}$), inviabilizando alimentação por bateria pequena sem chaveamento ou rede elétrica dedicada.

---

## 2. Matriz Comparativa Geral das 10 Famílias de Sensores

> **Nota sobre valores:** todas as especificações técnicas abaixo provêm dos *datasheets* oficiais dos respectivos fabricantes (Bosch Sensortec, Aosong, Analog Devices/Maxim, Winsen, Sensirion, ROHM, Avia Semiconductor). O levantamento detalhado de preços em reais (R$) com cotações brasileiras e BOM completa será entregue no **Ciclo 04** (`docs/04-custos-bom-viabilidade.md`).

| # | Sensor / Família | Grandeza Avícola | Princípio Físico / Químico | Interface | Alimentação / Consumo Típico | Faixa de Medição | Exatidão Nominal | Papel no AviSense-OestePR |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **BME280** (Bosch) | $T$, $UR$, Pressão ($P$) | Piezorresistivo + Capacitivo MEMS | I2C (`0x76`/`0x77`) ou SPI | $1{,}71\text{–}3{,}6\text{ V}$ / $3{,}6\,\mu\text{A}$ (@ 1 Hz) | $-40\text{ a }+85\,^\circ\text{C}$; $0\text{–}100\%\text{ UR}$; $300\text{–}1100\text{ hPa}$ | $\pm 0{,}5\,^\circ\text{C}$ (@ $25\,^\circ\text{C}$); $\pm 3\%\text{ UR}$; $\pm 1{,}0\text{ hPa}$ | **Núcleo Base** (ITU e compensação de gases) |
| **2** | **DHT22 (AM2302)** vs. **DHT11** | $T$, $UR$ | Termistor NTC + Polímero capacitivo | 1 fio proprietário | $3{,}3\text{–}5{,}5\text{ V}$ / $\approx 1\text{–}2{,}5\text{ mA}$ | DHT22: $-40\text{ a }+80\,^\circ\text{C}$, $0\text{–}100\%\text{ UR}$ <br> DHT11: $0\text{ a }50\,^\circ\text{C}$, $20\text{–}80\%\text{ UR}$ | DHT22: $\pm 0{,}5\,^\circ\text{C}$, $\pm 2\%\text{ UR}$ <br> DHT11: $\pm 2{,}0\,^\circ\text{C}$, $\pm 5\%\text{ UR}$ | **Comparativo / Backup** (DHT11 descartado p/ campo) |
| **3** | **DS18B20** (Sonda Inox) | $T$ cama, água e Globo Negro | Bandgap de silício digital | 1-Wire (endereçável) | $3{,}0\text{–}5{,}5\text{ V}$ / $\approx 1\text{–}1{,}5\text{ mA}$ | $-55\text{ a }+125\,^\circ\text{C}$ | $\pm 0{,}5\,^\circ\text{C}$ ($-10\text{ a }+85\,^\circ\text{C}$) | **Expansão Térmica** (cama, água, ITGU) |
| **4** | **MQ-135** (Winsen) | $\text{NH}_3$ e gases redutores | Semicondutor MOX ($\text{SnO}_2$ aquecido) | ADC analógico + DO | $5{,}0\text{ V} \pm 0{,}1\text{ V}$ / $\le 950\text{ mW}$ ($\approx 180\text{ mA}$) | $10\text{–}1.000\text{ ppm}$ ($\text{NH}_3$, benzeno, álcool) | Qualitativo/semiquantitativo (requer calibração) | **Núcleo Base** (baixo custo + compensação $T$/$UR$) |
| **5** | **MQ-137** (Winsen) | $\text{NH}_3$ (amônia dedicada) | Semicondutor MOX dopado p/ $\text{NH}_3$ | ADC analógico + DO | $5{,}0\text{ V} \pm 0{,}1\text{ V}$ / $\le 900\text{ mW}$ ($\approx 180\text{ mA}$) | $5\text{–}500\text{ ppm}$ ($\text{NH}_3$) | Melhor seletividade relativa (requer calibração) | **Upgrade Amônia** (substituto direto do MQ-135) |
| **6** | **MH-Z19B** / **SCD40** | $\text{CO}_2$ | NDIR óptico ($4{,}26\,\mu\text{m}$) / Fotoacústico | UART/PWM (MH-Z19B) <br> I2C (SCD40) | MH-Z19B: $4{,}5\text{–}5{,}5\text{ V}$, $< 60\text{ mA}$ méd. ($150\text{ mA}$ pico) <br> SCD40: $2{,}4\text{–}5{,}5\text{ V}$, $< 0{,}4\text{ mA}$ (5 min) | MH-Z19B: $400\text{–}5.000\text{ ppm}$ <br> SCD40: $400\text{–}2.000\text{ ppm}$ (raw $40.000$) | $\pm (50\text{ ppm} + 5\%\text{ da leitura})$ | **Ventilação Mínima** (essencial no inverno PR) |
| **7** | **BH1750** vs. **LDR** | Luminosidade (lux / fotoperíodo) | Fotodiodo Si ($V(\lambda)$) vs. Fotoresistor CdS | I2C (`0x23`/`0x5C`) vs. ADC | BH1750: $2{,}4\text{–}3{,}6\text{ V}$ (módulo $3{,}3\text{–}5\text{ V}$), $\approx 120\,\mu\text{A}$ | BH1750: $1\text{–}65.535\text{ lux}$ <br> LDR: não calibrado (relativo) | BH1750: $\pm 20\%$ (resolução $1\text{ lux}$) <br> LDR: sem exatidão absoluta | **Núcleo Base** (BH1750 p/ fotoperíodo e *Dark House*) |
| **8** | **HX711 + Célula de Carga** | Peso de aves / ração | Ponte de Wheatstone (*strain gauge*) + ADC $\Sigma\Delta$ 24 bits | Serial 2 fios (`DOUT`/`SCK`) | $2{,}6\text{–}5{,}5\text{ V}$ / $\approx 1{,}5\text{ mA}$ | Depende da célula (ex.: $5\text{ kg}$ ave; $50\text{–}200\text{ kg}$ comedouro) | ADC 24 bits (sistema prático $\pm 0{,}1\text{–}0{,}5\%$ FE) | **Expansão Manejo** (balança suspensa / ração) |
| **9** | **HC-SR04** (ou **JSN-SR04T**) | Nível de silo / caixa d'água | Ultrassom $40\text{ kHz}$ (*Time-of-Flight*) | Digital `TRIG` / `ECHO` | $5{,}0\text{ V}$ / $\approx 15\text{ mA}$ | $2\text{–}400\text{ cm}$ (JSN-SR04T: $25\text{–}450\text{ cm}$) | $\pm 3\text{ mm}$ (exige compensação de $T$) | **Expansão Manejo** (nível de ração / água) |
| **10** | **YF-S201** | Vazão / consumo de água | Rotor magnético + Sensor de Efeito Hall | Pulso digital (interrupção) | $5\text{–}18\text{ V}$ / $\approx 15\text{ mA}$ | $1\text{–}30\text{ L/min}$ ($f = 7{,}5 \times Q$) | $\pm 10\%$ nominal ($\pm 2\text{–}5\%$ calibrado) | **Expansão Manejo** (consumo hídrico / vazamentos) |

---

## 3. Fichas Técnicas Detalhadas por Família de Sensor

### 3.1 BME280 (Bosch Sensortec) — Temperatura, Umidade Relativa e Pressão

- **Princípio físico:** circuito integrado MEMS que integra três transdutores no mesmo encapsulamento LGA de $2{,}5 \times 2{,}5\text{ mm}$: sensor de pressão piezorresistivo, sensor de umidade relativa capacitivo de polímero higroscópico e diodo/bandgap de silício para temperatura (usado internamente na compensação de $P$ e $UR$).
- **Especificações verificadas (datasheet Bosch):**
  - **Temperatura:** $-40\text{ a }+85\,^\circ\text{C}$; exatidão $\pm 0{,}5\,^\circ\text{C}$ a $25\,^\circ\text{C}$ ($\pm 1{,}0\,^\circ\text{C}$ típica na faixa completa).
  - **Umidade relativa:** $0\text{–}100\%\text{ UR}$; exatidão $\pm 3\%\text{ UR}$ (entre $20\%$ e $80\%\text{ UR}$ a $25\,^\circ\text{C}$); tempo de resposta $t_{63} = 1\text{ s}$.
  - **Pressão atmosférica:** $300\text{–}1.100\text{ hPa}$; exatidão absoluta $\pm 1{,}0\text{ hPa}$ ($0\text{–}65\,^\circ\text{C}$), relativa $\pm 0{,}12\text{ hPa}$.
  - **Interface e energia:** I2C (até $3{,}4\text{ MHz}$, endereços `0x76` ou `0x77` via pino `SDO`) ou SPI (até $10\text{ MHz}$). Alimentação $1{,}71\text{–}3{,}6\text{ V}$; consumo de apenas **$3{,}6\,\mu\text{A}$** (medindo $T+UR+P$ a $1\text{ Hz}$) e $0{,}1\,\mu\text{A}$ em *sleep*.
- **Aplicação no aviário:** é o sensor primário de ambiência do **AviSense-OestePR**. Fornece $T$ e $UR$ para o cálculo contínuo do **ITU** (Índice de Temperatura e Umidade), controla ventilação/nebulização e alimenta a equação de compensação térmica/higrométrica do `MQ-135` e da velocidade do som no `HC-SR04`. Adicionalmente, a medição de pressão atmosférica em dois pontos (interno vs. externo) pode auxiliar no diagnóstico qualitativo de **pressão estática** em galpões de ventilação negativa (embora pressões estáticas típicas de $15\text{–}35\text{ Pa}$ exijam sensores diferenciais dedicados como `SDP810` para alta exatidão).
- **Cuidados de implementação no ESP32:**
  - Operar em **Forced Mode** (uma medição sob demanda a cada $5\text{–}10\text{ s}$, retornando a *sleep*) com *oversampling* $1\times$ para eliminar autoaquecimento de $+0{,}5\text{ a }+1{,}5\,^\circ\text{C}$ observado em *Normal Mode* contínuo.
  - Atenção ao comprar módulos no mercado brasileiro: o **BMP280** (muito parecido fisicamente e mais barato) **não possui sensor de umidade** — conferir o formato do encapsulamento metálico (o BME280 é quadrado; o BMP280 é retangular) e o registrador `chip_id` (`0x60` para BME280 vs. `0x58` para BMP280).
- **Limitações críticas em granja:** o orifício microscópico do encapsulamento MEMS obstrui facilmente com poeira de cama de frango e gotículas de nebulização, e a exposição prolongada a vapores ácidos/alcalinos ($\text{NH}_3$) provoca deriva no polímero capacitivo. **Mitigação obrigatória:** alojar o sensor em invólucro ventilado com **membrana porosa hidrofóbica de PTFE (ePTFE)** (grau de proteção contra pó e água mantendo permeabilidade a vapor d'água) e evitar posicionamento no jato direto dos bicos nebulizadores.
- **Referências acadêmicas:** adotado como sensor principal na dissertação de referência **Avi-Sense ViewFarm** ([Trujillo, USP/FZEA, 2024](https://teses.usp.br/teses/disponiveis/74/74134/tde-25042025-101130/pt-br.html)).

---

### 3.2 DHT22 (AM2302) vs. DHT11 (Aosong) — Análise Comparativa Crítica

- **Princípio físico:** combinam um **termistor NTC** (coeficiente negativo de temperatura) para medição térmica e um elemento **capacitivo/resistivo de polímero higroscópico** para umidade, lidos por um pequeno microcontrolador interno de 8 bits que envia os dados em um protocolo serial unidirecional proprietário.
- **Especificações verificadas (datasheets Aosong):**
  - **DHT22 / AM2302:** $T \in [-40; +80\,^\circ\text{C}]$ ($\pm 0{,}5\,^\circ\text{C}$, resolução $0{,}1\,^\circ\text{C}$); $UR \in [0; 100\%]$ ($\pm 2{,}0\%\text{ UR}$, resolução $0{,}1\%\text{ UR}$); taxa máxima $0{,}5\text{ Hz}$ (1 leitura a cada $2\text{ s}$); alimentação $3{,}3\text{–}5{,}5\text{ V}$.
  - **DHT11:** $T \in [0; 50\,^\circ\text{C}]$ ($\pm 2{,}0\,^\circ\text{C}$, resolução $1\,^\circ\text{C}$); $UR \in [20; 80\%]$ ($\pm 5{,}0\%\text{ UR}$, resolução $1\%\text{ UR}$); taxa máxima $1\text{ Hz}$.
- **Análise crítica na avicultura (por que descartar o DHT11):**
  - No inverno do Oeste do Paraná, galpões no intervalo sanitário ou áreas externas facilmente caem abaixo de $5\,^\circ\text{C}$, e durante nebulização no verão a umidade ultrapassa $85\text{–}95\%\text{ UR}$ — fora da faixa especificada do `DHT11`.
  - Uma incerteza de $\pm 2\,^\circ\text{C}$ e $\pm 5\%\text{ UR}$ gera um erro propagado de **$\pm 3\text{ a }4$ pontos no ITU**, suficiente para confundir condição de conforto com estresse severo.
  - O `DHT22` (especialmente na versão encapsulada `AM2302`) é viável como **sensor didático ou redundante secundário**, mas perde para o `BME280` em velocidade, estabilidade de barramento e imunidade a interrupções.
- **Cuidados de implementação no ESP32:** o protocolo single-wire proprietário depende de pulsos de $26\text{–}70\,\mu\text{s}$; sob **FreeRTOS** com Wi-Fi/ESP-NOW ativo, interrupções de rede frequentemente geram erros de *checksum* (`NaN`). Requer resistor pull-up de $4{,}7\text{–}10\text{ k}\Omega$ e validação de *checksum* + descarte de leituras `NaN` no firmware.
- **Limitações críticas em granja:** o `DHT22` sofre **histerese severa e saturação ("travamento em 99,9% UR")** após exposição prolongada a condensação ou nebulização direta, podendo exigir horas de secagem ou recondicionamento térmico para recuperar a calibração.
- **Referências acadêmicas:** `DHT11` foi usado em protótipo acadêmico de baixo custo ([Herreira, UTFPR, 2025](https://portaldeinformacao.utfpr.edu.br/Record/riut-1-37113/Details)), enquanto sensores DHT/digitais foram avaliados em arquiteturas IoT de pequenos galpões ([Ximenes & Chweszczuk, UTFPR, 2022](https://repositorio.utfpr.edu.br/items/2a37e958-ff80-49fb-a115-1b811181036a); [Santos & Borges, IFMG, 2022](https://forscience.ifmg.edu.br/index.php/forscience/pt_BR/article/view/1116)).

---

### 3.3 DS18B20 (Analog Devices / Maxim, Sonda Inox IP68) — Cama, Água e Globo Negro

- **Princípio físico:** utiliza dois osciladores internos dependentes da temperatura baseados em junções *bandgap* de silício, convertendo diretamente em palavra digital de 9 a 12 bits no próprio chip, sem necessidade de ADC externo.
- **Especificações verificadas (datasheet Maxim/Analog Devices):**
  - **Faixa:** $-55\text{ a }+125\,^\circ\text{C}$.
  - **Exatidão:** $\pm 0{,}5\,^\circ\text{C}$ de $-10\text{ a }+85\,^\circ\text{C}$.
  - **Resolução programável:** 9, 10, 11 ou **12 bits ($0{,}0625\,^\circ\text{C}$)**, com tempo de conversão de $750\text{ ms}$ em 12 bits.
  - **Interface e energia:** barramento **Dallas 1-Wire** com endereço ROM único de 64 bits gravado de fábrica — permite conectar **dezenas de sondas em paralelo em um único pino GPIO** usando um resistor pull-up de $4{,}7\text{ k}\Omega$ (recomenda-se alimentação dedicada $3{,}3\text{ V}$ em 3 fios em vez de *parasite power* para cabos longos).
- **Aplicações estratégicas no aviário:**
  1. **Temperatura da cama de frango:** a cama úmida sofre fermentação microbiana exotérmica, atingindo $35\text{–}45\,^\circ\text{C}$ e acelerando drasticamente a volatilização de amônia ($\text{NH}_4^+ \to \text{NH}_3$) além de causar dermatite de coxim plantar (*pododermatite*).
  2. **Temperatura da água na linha de bebedouros *nipple*:** em dias quentes no Oeste do PR, tubos suspensos perto do telhado aquecem a água acima de $28\text{–}30\,^\circ\text{C}$; aves reduzem drasticamente o consumo de água quente, agravando o estresse calórico. A sonda inox acoplada em um "T" hidráulico dispara automaticamente o *flushing* (descarga de renovação da linha).
  3. **Termômetro de Globo Negro (TGN) de baixo custo:** inserindo uma sonda `DS18B20` no centro de uma esfera oca de cobre ou plástico pintada de preto fosco (ex.: bola de tênis de mesa de $40\text{ mm}$ ou globo de $150\text{ mm}$ calibrado frente ao padrão), estima-se a carga térmica radiante do telhado para cálculo do **ITGU** (Índice de Temperatura de Globo Negro e Umidade), amplamente empregado na zootecnia brasileira.
- **Limitações críticas em granja:**
  - **Infiltração no selante do cabo:** sondas genéricas baratas falham se imersas continuamente em água sob pressão ou cama ácida; deve-se proteger a transição cabo-tubo inox com termo-retrátil adesivo.
  - **Atenção a chips falsificados (clones):** sondas muito baratas frequentemente contêm clones com erro de $\pm 1\text{–}2\,^\circ\text{C}$ e falha em modo parasita; exige-se verificação de código de família (`0x28`) e ensaio em banho de gelo ($0\,^\circ\text{C}$) + água morna controlada no Ciclo 05.
- **Referências acadêmicas:** amplamente utilizado em redes de sensoriamento térmico distribuído e mapeamento de microambientes animais ([Oliveira, USP/FZEA, 2016](https://teses.usp.br/teses/disponiveis/74/74134/tde-01062016-102252/pt-br.html); [Sakata, UNESP, 2025](https://repositorio.unesp.br/entities/publication/8385654a-8a9b-4ad1-bc85-018d14ee6dd4)).

---

### 3.4 MQ-135 (Winsen) — Amônia ($\text{NH}_3$) e Qualidade Geral do Ar (MOX)

- **Princípio físico-químico:** sensor semicondutor de óxido metálico (**MOX** — *Metal Oxide Semiconductor*) cuja camada sensível é dióxido de estanho ($\text{SnO}_2$) depositado sobre substrato cerâmico aquecido internamente por uma bobina de Ni-Cr ($R_H \approx 30\,\Omega$). Em ar limpo, moléculas de oxigênio ($\text{O}_2$) adsorvem-se na superfície do $\text{SnO}_2$ capturando elétrons da banda de condução e formando uma barreira de potencial que eleva a resistência elétrica ($R_s$ alta). Na presença de gases redutores como amônia ($\text{NH}_3$), ocorre reação redox superficial que devolve elétrons à banda de condução, **reduzindo $R_s$** conforme lei de potência empírica:

$$\frac{R_s}{R_0} = \alpha \cdot C^{-\beta} \quad \Longrightarrow \quad C_{\text{ppm}} = a \cdot \left(\frac{R_s}{R_0}\right)^{b}$$

onde $R_s = R_L \cdot \left(\frac{V_c - V_{RL}}{V_{RL}}\right)$, $R_0$ é a resistência do sensor calibrado em ar limpo sob condição padrão ($20\,^\circ\text{C}$, $65\%\text{ UR}$), $R_L$ é o resistor de carga do divisor e $a, b$ são coeficientes ajustados por regressão na curva de calibração (ver Ciclo 05).

- **Especificações verificadas (datasheet Winsen MQ-135):**
  - **Gases-alvo:** $\text{NH}_3$, sulfetos, série benzênica, álcool, fumaça e sensibilidade indireta a $\text{CO}_2$.
  - **Faixa de detecção:** $10\text{–}1.000\text{ ppm}$ ($\text{NH}_3$, benzeno, álcool).
  - **Alimentação do aquecedor ($V_H$) e circuito ($V_c$):** $5{,}0\text{ V} \pm 0{,}1\text{ V}$; potência do aquecedor $P_H \le 950\text{ mW}$ ($\approx 160\text{–}190\text{ mA}$ contínuos).
  - **Pré-aquecimento (*burn-in*):** **$> 48\text{ horas}$** contínuas antes da primeira calibração (e $5\text{–}15\text{ min}$ a cada religamento para equilíbrio térmico).
  - **Resistor de carga ($R_L$):** ajustável (módulos prontos costumam vir com $R_L = 1\text{ k}\Omega$ SMD, porém o datasheet recomenda $R_L = 10\text{–}47\text{ k}\Omega$ para maximizar a sensibilidade na faixa de $10\text{–}50\text{ ppm}$ de $\text{NH}_3$ — ponto crítico de engenharia frequentemente ignorado em tutoriais!).
- **Aplicação no aviário:** detecção de elevação de amônia proveniente da decomposição microbiana do ácido úrico na cama de frango, disparando **ventilação mínima** acima de $15\text{–}20\text{ ppm}$ (limite crítico de bem-estar animal e NR-15 para trabalhadores: $20\text{–}25\text{ ppm}$).
- **Cuidados de implementação no ESP32:**
  - **Divisor de tensão obrigatório** na saída analógica `A0` (ex.: $R_1 = 10\text{ k}\Omega$ / $R_2 = 15\text{ k}\Omega$ ou $10\text{ k}\Omega$ / $20\text{ k}\Omega$) para manter $V_{\text{ADC}} \le 3{,}1\text{ V}$.
  - Alimentar $V_H$ em barramento $5\text{ V}$ regulado e estável ($\pm 2\%$): variações de $0{,}2\text{ V}$ na tensão do aquecedor deslocam $R_s$ tanto quanto dezenas de ppm de gás!
  - Aplicar **compensação matemática de $T$ e $UR$** usando o `BME280` acoplado ao mesmo nó, pois a umidade altera diretamente a adsorção superficial de $\text{OH}^-$ no $\text{SnO}_2$.
- **Limitações críticas em granja:**
  1. **Sensibilidade cruzada severa:** o `MQ-135` não distingue $\text{NH}_3$ de $\text{CO}_2$, desinfetantes à base de álcool/formol usados no vazio sanitário, fumaça de fornalhas a lenha/pellet (comuns no Oeste do PR no inverno!) ou $\text{H}_2\text{S}$.
  2. **Envenenamento e deriva:** vapores de silicone, alta condensação e poeira impregnada na tela metálica anti-chama causam deriva progressiva de $R_0$, exigindo recalibração entre lotes (a cada 42–50 dias).
  3. **Inadequação para alimentação por bateria:** consumo próximo de $1\text{ W}$ exige fonte cabeada $5\text{ V}$ ou painel solar superdimensionado.
- **Referências acadêmicas:** sensor de gás central no **Avi-Sense ViewFarm** ([Trujillo, USP/FZEA, 2024](https://teses.usp.br/teses/disponiveis/74/74134/tde-25042025-101130/pt-br.html)), que realizou calibração experimental específica com fezes de aves e modelos de ajuste para contornar a não linearidade do `MQ-135`, e citado em sistemas de baixo custo de TCCs da UTFPR ([Herreira, UTFPR, 2025](https://portaldeinformacao.utfpr.edu.br/Record/riut-1-37113/Details)).

---

### 3.5 MQ-137 (Winsen) — Amônia ($\text{NH}_3$) de Maior Seletividade Relativa

- **Princípio físico-químico:** mesma família MOX ($\text{SnO}_2$) do `MQ-135`, porém com formulação catalítica e temperatura de operação otimizadas pelo fabricante especificamente para **amônia ($\text{NH}_3$)** e aminas orgânicas (trimetilamina, colamina), atenuando a resposta cruzada ao $\text{CO}_2$ e ao etanol em relação ao `MQ-135`.
- **Especificações verificadas (datasheet Winsen MQ-137):**
  - **Faixa de detecção:** **$5\text{–}500\text{ ppm}$ de $\text{NH}_3$** (limite inferior $2\times$ melhor que o `MQ-135`, cobrindo exatamente a zona de alerta precoce de $5\text{–}25\text{ ppm}$ em aviários!).
  - **Aquecedor:** $V_H = 5{,}0\text{ V} \pm 0{,}1\text{ V}$, $P_H \le 900\text{ mW}$, $R_H = 29\,\Omega \pm 3\,\Omega$.
  - **Pré-aquecimento inicial:** $> 48\text{ horas}$.
  - **Resistor de carga ($R_L$):** ajustável (tipicamente $47\text{ k}\Omega$ nos ensaios de datasheet para baixas concentrações de $\text{NH}_3$).
- **Comparação estratégica ($\text{NH}_3$): MQ-135 vs. MQ-137 vs. Eletroquímico (ex.: ME3-NH3 / ZE03-NH3):**
  - **`MQ-135`:** menor custo e facilidade extrema de compra no Brasil; ideal para **bancada didática TCA29** e protótipo inicial com compensação $T$/$UR$.
  - **`MQ-137`:** melhor relação custo-benefício para **piloto em galpão**, pois detecta a partir de $5\text{ ppm}$ com menor interferência de $\text{CO}_2$ respiratório das aves.
  - **Sensor eletroquímico industrial (ex.: Winsen ZE03-NH3 / Alphasense NH3-B1):** resposta linear real ($0\text{–}100\text{ ppm}$), baixíssimo consumo ($\mu\text{W}$), alta seletividade e exatidão, porém custo $10\times$ a $30\times$ superior ao `MQ-137` e vida útil química de $2\text{ anos}$ — recomendado apenas como **instrumento de referência** para calibração cruzada dos nós de baixo custo ou em projetos comerciais de alto orçamento.
- **Limitações críticas:** compartilha com o `MQ-135` o alto consumo do aquecedor, a dependência de $T$/$UR$, a necessidade de divisor resistivo para o ESP32 e a deriva a longo prazo.
- **Referências acadêmicas:** aplicado ao monitoramento dedicado de $\text{NH}_3$ em frangos de corte em estudos de controle específico de amônia ([Campos Junior, UNESP/FCA, 2021](https://repositorio.unesp.br/entities/publication/9e4ac2a6-234d-4344-8481-e5da4101d650); [Timbola, UTFPR, 2026](https://portaldeinformacao.utfpr.edu.br/Record/riut-1-39417/Details)).

---

### 3.6 MH-Z19B (Winsen, NDIR) vs. SCD40 (Sensirion, Fotoacústico) — Dióxido de Carbono ($\text{CO}_2$)

- **Princípio físico:**
  - **MH-Z19B (NDIR — *Non-Dispersive Infrared*):** emite radiação infravermelha através de uma câmara óptica banhada a ouro; moléculas de $\text{CO}_2$ absorvem fortemente em $\lambda = 4{,}26\,\mu\text{m}$ conforme a **Lei de Beer-Lambert** ($I = I_0 e^{-\varepsilon l c}$). Um filtro óptico estreito isola esse comprimento de onda, conferindo **altíssima seletividade ao $\text{CO}_2$** (praticamente imune a $\text{NH}_3$, álcool e fumaça).
  - **SCD40 (PASens® Fotoacústico):** modula um emissor IR em $4{,}26\,\mu\text{m}$ dentro de uma microcâmara; a absorção periódica pelo $\text{CO}_2$ gera variações de pressão acústica captadas por um microfone MEMS interno, já compensadas em tempo real por um sensor `SHT4x` ($T$/$UR$) integrado no mesmo chip de $10{,}1 \times 10{,}1\text{ mm}$.
- **Especificações verificadas (datasheets Winsen e Sensirion):**
  - **MH-Z19B:** faixa selecionável **$400\text{–}2.000\text{ ppm}$ ou $400\text{–}5.000\text{ ppm}$** (obrigatório selecionar o modelo/comando de **$5.000\text{ ppm}$** para avicultura); exatidão $\pm(50\text{ ppm} + 5\%\text{ da leitura})$; alimentação $4{,}5\text{–}5{,}5\text{ V}$ (média $< 60\text{ mA}$, pico $150\text{ mA}$); interface UART TTL $3{,}3\text{ V}$ (compatível direto com `UART2` do ESP32) e PWM; tempo de aquecimento $\approx 3\text{ min}$.
  - **SCD40:** faixa especificada $400\text{–}2.000\text{ ppm}$ (saída bruta até $40.000\text{ ppm}$; o modelo irmão **SCD41** estende a exatidão especificada até **$5.000\text{ ppm}$**); exatidão $\pm(50\text{ ppm} + 5\%\text{ da leitura})$; alimentação $2{,}4\text{–}5{,}5\text{ V}$; modo *low-power* $< 0{,}4\text{ mA}$ médio (1 leitura a cada $5\text{ min}$), pico $\approx 115\text{–}175\text{ mA}$; interface **I2C** (`0x62`).
- **Aplicação no aviário:** no inverno do Oeste do Paraná (temperaturas externas entre $2\,^\circ\text{C}$ e $12\,^\circ\text{C}$), os produtores fecham cortinas e reduzem ventilação para economizar lenha/pellets de aquecimento na 1ª e 2ª semanas. O $\text{CO}_2$ proveniente da respiração das aves e dos aquecedores acumula-se rapidamente acima de $3.000\text{ ppm}$, causando letargia, menor ganho de peso e ascite (síndrome da hipertensão pulmonar). O sensor NDIR/fotoacústico comanda a **ventilação mínima por demanda**, renovando o ar apenas o necessário sem desperdiçar energia térmica.
- **Armadilha crítica de campo (ABC — *Automatic Baseline Correction*):**
  - Tanto o `MH-Z19B` quanto o `SCD40` vêm de fábrica com **ABC ativada**, um algoritmo que assume que o ambiente atingirá $400\text{ ppm}$ (ar externo limpo) pelo menos uma vez a cada $24\text{ h}$ (ou 7 dias no SCD40) e desloca o zero automaticamente.
  - **Em um aviário ocupado 24 h/dia durante 42 dias, o $\text{CO}_2$ interno nunca desce a $400\text{ ppm}$!** Se o ABC ficar ligado, o sensor passará a subestimar o $\text{CO}_2$ em $500\text{–}1.500\text{ ppm}$. **Regra obrigatória no AviSense-OestePR:** enviar o comando de **desativação do ABC** no boot do firmware e realizar calibração de zero manual ($400\text{ ppm}$) ao ar livre apenas durante o **vazio sanitário** entre lotes.
- **Limitações críticas:** poeira penetrando na câmara óptica do `MH-Z19B` atenua o feixe IR simulando falso aumento de $\text{CO}_2$ (usar filtro microporoso ePTFE sobre a membrana); picos de $150\text{ mA}$ no pulso IR exigem capacitor eletrolítico de $100\text{–}470\,\mu\text{F}$ junto ao pino `VCC` para não causar *brownout* no ESP32.
- **Referências acadêmicas:** controle de ventilação mínima por $\text{CO}_2$ e $\text{NH}_3$ em frangos de corte ([Timbola, UTFPR, 2026](https://portaldeinformacao.utfpr.edu.br/Record/riut-1-39417/Details)).

---

### 3.7 BH1750 / GY-302 (ROHM) vs. LDR (GL5528) — Luminosidade e Fotoperíodo

- **Princípio físico:**
  - **BH1750:** fotodiodo de silício com filtro óptico integrado cuja resposta espectral aproxima-se da curva fotópica do olho humano ($V(\lambda)$, pico em $560\text{ nm}$), acoplado a um amplificador operacional e ADC interno de 16 bits que entrega o valor diretamente em **lux** via I2C.
  - **LDR (Sulfeto de Cádmio — CdS):** resistor fotocondutor cuja resistência cai de forma fortemente não linear (lei de potência $\log R \propto -\gamma \log E$) com a iluminância; varia de $\sim 1\text{ M}\Omega$ no escuro a poucos $\text{k}\Omega$ sob luz forte.
- **Especificações verificadas (datasheet ROHM BH1750FVI):**
  - **Faixa:** $1\text{ a }65.535\text{ lux}$ (extensível alterando o registrador de tempo de medição `MTreg`).
  - **Resolução:** $1\text{ lux}$ no modo H-Resolution (tempo de integração $120\text{ ms}$) ou **$0{,}5\text{ lux}$** no modo H-Resolution 2 — excelente para o regime de baixa iluminância de galpões *Dark House* ($5\text{–}25\text{ lux}$).
  - **Exatidão / variação:** $\pm 20\%$ (pouco sensível a luz infravermelha espúria).
  - **Interface e energia:** I2C (`0x23` com `ADDR` em GND ou `0x5C` em VCC); CI opera em $2{,}4\text{–}3{,}6\text{ V}$ (módulo `GY-302` aceita $3{,}3\text{–}5\text{ V}$ com regulador interno), consumo $\approx 120\,\mu\text{A}$ ativo e $0{,}01\,\mu\text{A}$ em *power down*.
- **Aplicação no aviário e nota zootécnica:** controla o **programa de luz (fotoperíodo)** e verifica falhas de lâmpadas LED ou entrada indesejada de luz solar pelas cortinas em galpões *Dark House* (onde $20\text{–}25\text{ lux}$ na 1ª semana estimulam pintinhos a localizar água/ração e $5\text{–}10\text{ lux}$ nas semanas finais acalmam as aves e melhoram a conversão alimentar).
  - **Ressalva biológica importante (nível mestrado):** as aves possuem **visão tetracromática** (quatro tipos de cones, com sensibilidade adicional no **UV-A** $\approx 360\text{–}415\text{ nm}$ e maior percepção no azul/vermelho do que humanos). Portanto, leituras em *lux* (calibradas para o olho humano) servem para controle operacional e comparação relativa com a mesma família de lâmpadas LED, mas não capturam a componente UV nem equivalem rigorosamente a *gallilux* (unidade fotométrica ponderada para aves).
- **Por que preferir BH1750 sobre LDR:** o `LDR` apresenta grande dispersão entre unidades ($\pm 30\text{–}50\%$), memória óptica/histerese lenta, deriva térmica, ausência de saída em lux sem luxímetro padrão e contém cádmio (restrição RoHS). No **AviSense-OestePR**, o `BH1750` é o padrão de campo e o `LDR` fica restrito a demonstrações comparativas de linearização na bancada didática de TCA29.
- **Limitações críticas em granja:** acúmulo de poeira sobre a janela óptica reduz a leitura aparente em $20\text{–}50\%$ ao longo do lote; exige posicionamento com cúpula lisa transparente voltada para o teto/difusor e limpeza semanal na inspeção de manejo.
- **Referências acadêmicas:** automação de fotoperíodo e iluminação artificial em aviários ([Borges et al., UFMT, 2022](https://downloads.editoracientifica.com.br/articles/220207607.pdf); [Ximenes & Chweszczuk, UTFPR, 2022](https://repositorio.utfpr.edu.br/items/2a37e958-ff80-49fb-a115-1b811181036a); [Herreira, UTFPR, 2025](https://portaldeinformacao.utfpr.edu.br/Record/riut-1-37113/Details)).

---

### 3.8 HX711 (Avia Semiconductor) + Célula de Carga (*Strain Gauge*) — Pesagem de Aves e Ração

- **Princípio físico:** uma **célula de carga** de alumínio ou aço inox possui extensômetros resistivos (*strain gauges*) colados em uma viga que sofre deformação elástica proporcional à força aplicada, arranjados em **ponte de Wheatstone completa**. Como o sinal diferencial de saída é da ordem de milivolts (ex.: $1\text{–}2\text{ mV/V}$ na carga máxima, isto é, apenas $5\text{–}10\text{ mV}$ em $5\text{ V}$), o módulo **HX711** fornece um **amplificador de ganho programável (PGA)** de baixo ruído acoplado a um **ADC Sigma-Delta ($\Sigma\Delta$) de 24 bits**.
- **Especificações verificadas (datasheet Avia HX711):**
  - **Alimentação:** $2{,}6\text{–}5{,}5\text{ V}$ (usar $3{,}3\text{ V}$ compatível com ESP32 ou versão com pinos `VCC`/`VDD` separados para excitação analógica limpa em $5\text{ V}$ e lógica em $3{,}3\text{ V}$).
  - **Canais diferenciais e ganho:** Canal A com ganho **128×** ($\pm 20\text{ mV}$ fundo de escala) ou **64×** ($\pm 40\text{ mV}$); Canal B com ganho fixo **32×** ($\pm 80\text{ mV}$).
  - **Taxa de amostragem:** selecionável em **$10\text{ SPS}$** (padrão — menor ruído e rejeição simultânea de $50/60\text{ Hz}$!) ou **$80\text{ SPS}$** (para filtragem dinâmica de aves em movimento).
  - **Interface:** serial síncrona de 2 fios proprietária (`DOUT` e `PD_SCK`, **não é I2C**).
- **Aplicações no aviário:**
  1. **Balança automática suspensa de frangos** (célula de $5\text{ kg}$ ou $10\text{ kg}$ tipo barra): instalada a $10\text{–}15\text{ cm}$ da cama; aves sobem voluntariamente na plataforma. Um algoritmo de detecção de platô (variância baixa por $2\text{–}3\text{ s}$ dentro da janela de massa esperada para a idade do lote) registra automaticamente dezenas de pesagens diárias sem estressar o plantel, gerando a curva de **Ganho de Peso Diário (GPD)** e **uniformidade do lote**.
  2. **Monitoramento gravimétrico de comedouros / micro-silos** (células de $20\text{–}200\text{ kg}$): permite calcular a **Conversão Alimentar (CA)** em tempo real quando cruzado com o peso médio das aves.
- **Limitações críticas em granja:**
  - **Ruído EMI nos fios de mV:** o cabo entre a célula de carga e o `HX711` carrega sinais de microvolts; deve ser **curto ($< 1\text{ m}$), par trançado com malha blindada aterrada em um único ponto** e afastado de cabos de potência de exaustores/alimentadores helicoidais.
  - **Fluência (*creep*) e deriva térmica de zero:** em pesagem contínua (ex.: silo carregado 24 h), a deformação lenta do adesivo do *strain gauge* exige rotina de tara automática periódica (na balança de aves, tara quando vazia) e compensação de temperatura.
  - **Corrosão e proteção mecânica:** usar célula vedada com silicone (IP65/IP66) e batente mecânico de sobrecarga para evitar empenamento caso um operador apoie peso sobre o prato.
- **Referências acadêmicas:** monitoramento IoT de manejo alimentar/pesagem para pequenos produtores avícolas ([Nunes, UFSC, 2023](https://repositorio.ufsc.br/bitstream/handle/123456789/248659/TCC.pdf?sequence=1&isAllowed=y)).

---

### 3.9 HC-SR04 (e Variante Estanque JSN-SR04T) — Nível de Silo de Ração e Água

- **Princípio físico:** emite um trem de 8 pulsos ultrassônicos em **$40\text{ kHz}$** pelo transdutor piezoelétrico transmissor (`TRIG`) e mede o **tempo de voo (*Time-of-Flight*, $\Delta t$)** até o retorno do eco refletido pela superfície da ração ou água (`ECHO`). A distância $d$ depende diretamente da velocidade do som no ar, que varia com a temperatura ambiente $T$ (em $^\circ\text{C}$):

$$v_{\text{som}}(T) \approx 331{,}3 + 0{,}606 \cdot T \quad [\text{m/s}] \qquad \Longrightarrow \qquad d = \frac{v_{\text{som}}(T) \cdot \Delta t}{2}$$

> **Conexão direta com TCA29:** ignorar a compensação térmica (assumindo $v = 343\text{ m/s}$ fixo a $20\,^\circ\text{C}$) introduz um erro de aproximadamente **$+3{,}5\%$ a $+4{,}5\%$** em silos metálicos expostos ao sol do Oeste do Paraná, cujo ar interno facilmente supera $45\text{–}50\,^\circ\text{C}$ no verão (erro de $12\text{–}18\text{ cm}$ em um silo de $4\text{ m}$!). A integração com o `BME280`/`DS18B20` elimina esse erro sistemático.

- **Especificações verificadas (datasheet HC-SR04):**
  - **Faixa:** $2\text{ a }400\text{ cm}$ (na prática, em superfícies granulares absorventes como ração farelada, alcance confiável até $200\text{–}250\text{ cm}$).
  - **Exatidão:** $\pm 3\text{ mm}$ em alvo plano rígido.
  - **Ângulo efetivo do feixe:** $\le 15^\circ$.
  - **Alimentação e interface:** $5{,}0\text{ V}$ DC ($\approx 15\text{ mA}$); pinos digitais `TRIG` (aceita $3{,}3\text{ V}$ do ESP32) e `ECHO` (**saída em $5\text{ V}$ — exige divisor resistivo obrigatório** para $3{,}3\text{ V}$).
- **Variante recomendada para campo real (`JSN-SR04T` / `A02YYUW`):** o `HC-SR04` aberto possui transdutores de alumínio perfurados que corroem e entopem rapidamente dentro de silos de ração ou reservatórios úmidos. Para implantação em granja, recomenda-se substituir o cabeçote pelo **JSN-SR04T** (transdutor único estanque IP66 estilo sensor de estacionamento, distância mínima de zona morta $20\text{–}25\text{ cm}$, alcance até $450\text{ cm}$) mantendo praticamente o mesmo código e interface.
- **Limitações críticas em granja:**
  - **Ângulo de repouso da ração:** durante o enchimento pneumático forma-se um **cone positivo** e durante o consumo forma-se um **funil central**; a estimativa de volume/massa em kg exige modelagem geométrica do silo (cilindro + tronco de cone) e filtro de mediana para rejeitar ecos falsos da nuvem de poeira durante o abastecimento.
  - **Condensação na face do transdutor** e **ecos laterais** na parede metálica corrugada do silo se o cone de $15^\circ$ interceptar a lateral.
- **Referências acadêmicas:** aplicável à gestão automatizada de estoque alimentar em aviários IoT ([Nunes, UFSC, 2023](https://repositorio.ufsc.br/bitstream/handle/123456789/248659/TCC.pdf?sequence=1&isAllowed=y)) e à compensação instrumental de sensores ultrassônicos trabalhada na disciplina **TCA29**.

---

### 3.10 YF-S201 (Efeito Hall) — Monitoramento de Vazão e Consumo de Água

- **Princípio físico:** o fluxo de água atravessa um corpo plástico com conexão roscada $1/2''$ BSP e faz girar um pequeno rotor de pás contendo um ímã permanente. Externamente à câmara molhada (isolamento total sem vedação dinâmica), um **sensor de Efeito Hall** detecta a passagem do campo magnético a cada revolução, gerando uma onda quadrada cuja frequência $f$ é proporcional à vazão volumétrica $Q$:

$$f\,[\text{Hz}] = K \cdot Q\,[\text{L/min}] \qquad (K_{\text{nominal}} = 7{,}5 \;\Rightarrow\; \approx 450\text{ pulsos/L})$$

- **Especificações verificadas (datasheet YF-S201):**
  - **Alimentação:** $5\text{ a }18\text{ V}$ DC ($\approx 15\text{ mA}$).
  - **Faixa de vazão:** $1\text{ a }30\text{ L/min}$; pressão máxima $\le 1{,}75\text{–}2{,}0\text{ MPa}$.
  - **Exatidão nominal:** $\pm 10\%$ de fábrica, reduzível para **$\pm 2\text{–}5\%$** após determinação gravimétrica do fator $K$ real em bancada (Ciclo 05).
  - **Interface:** pulso digital TTL (saída em nível próximo a $V_{CC}$ — exige divisor resistivo se alimentado em $5\text{ V}$ para o GPIO do ESP32, lido via **interrupção externa `IRAM_ATTR`** com contador `volatile`).
- **Aplicação no aviário:** na avicultura moderna, o **consumo diário de água** é um dos indicadores zootécnicos mais sensíveis (relação típica **água : ração $\approx 1{,}8\text{–}2{,}0 : 1$** em conforto térmico, elevando-se sob calor).
  - **Queda súbita ($> 10\text{–}15\%$ em relação à curva esperada):** sinal precoce de enfermidade sanitária, água excessivamente quente ou falha na reguladora de pressão;
  - **Pico anômalo contínuo no período escuro:** alerta imediato de **vazamento em bebedouro *nipple*** ou tubulação rompida (evitando encharcamento da cama e explosão de $\text{NH}_3$!).
- **Limitações críticas em granja:**
  - **Zona morta em baixíssima vazão ($< 1\text{ L/min}$):** na 1ª semana de vida, um galpão pequeno pode consumir menos de $1\text{ L/min}$ em uma linha isolada, não vencendo o atrito estático do rotor. **Solução:** instalar o `YF-S201` na **linha adutora principal** que alimenta todas as linhas de *nipple* do galpão (somando a vazão total), ou empregar o modelo de microvazão `YF-S401` ($0{,}3\text{–}6\text{ L/min}$) em bancadas/linhas individuais.
  - **Biofilme, medicamentos e cálcio:** vitaminas, ácidos orgânicos e vacinas via água de bebida criam biofilme que trava a turbina; é obrigatório instalar **filtro tela tipo Y** a montante e um *bypass* com registros para manutenção sem cortar a água das aves.
- **Referências acadêmicas:** integra o bloco de manejo de recursos hídricos e alimentares em sistemas IoT avícolas ([Nunes, UFSC, 2023](https://repositorio.ufsc.br/bitstream/handle/123456789/248659/TCC.pdf?sequence=1&isAllowed=y); [Sakata, UNESP, 2025](https://repositorio.unesp.br/entities/publication/8385654a-8a9b-4ad1-bc85-018d14ee6dd4)).

---

## 4. Posicionamento Espacial e Altura de Instalação no Aviário

Um erro frequente em protótipos acadêmicos é instalar sensores a $2{,}0\text{ m}$ de altura por conveniência humana. Contudo, em um galpão avícola existe forte **estratificação vertical e longitudinal**:
- O calor radiante concentra-se próximo ao forro/telhado;
- A amônia ($\text{NH}_3$, densidade menor que o ar) é gerada na cama ($0\text{ m}$) e apresenta maiores concentrações na zona respiratória das aves ($0{,}25\text{–}0{,}50\text{ m}$) em ventilação mínima;
- Em galpões tipo túnel ($100\text{–}150\text{ m}$), há um **gradiente térmico longitudinal de $3\text{ a }6\,^\circ\text{C}$** entre a placa evaporativa (entrada de ar) e os exaustores (saída de ar).

```mermaid
flowchart LR
    EXT["Sensor Externo (BME280 + Placa Evap.)"] --> N1["Nó 1 — Terço Inicial (20 m) | BME280 + MQ-135/137 + BH1750 + DS18B20 cama"]
    N1 --> N2["Nó 2 — Centro do Galpão (50 m) | BME280 + MH-Z19B CO2 + MQ-137 + HX711 Balança"]
    N2 --> N3["Nó 3 — Terço Final / Exaustão (85 m) | BME280 + MQ-135/137 + BH1750 + Controle Relé/PWM"]
    AUX["Nó 4 — Silo e Hidrômetro | JSN-SR04T / HC-SR04 + YF-S201 + DS18B20 água"] --> GW["Gateway ESP32 / LoRa (Sala de Controle)"]
    N1 -. "ESP-NOW" .-> GW
    N2 -. "ESP-NOW" .-> GW
    N3 -. "ESP-NOW" .-> GW
```

**Regras de instalação física adotadas no AviSense-OestePR:**
1. **Altura dos sensores de ambiência ($T$, $UR$, $\text{NH}_3$, $\text{CO}_2$, lux):** **$0{,}30\text{–}0{,}50\text{ m}$ acima da cama** (nível do dorso/cabeça das aves), suspensos por cabo de aço ajustável (sobe durante a retirada de aves e limpeza do vazio sanitário) dentro de **gaiola protetora perfurada** para impedir bicagem pelas aves.
2. **Proteção contra poeira e jatos:** filtro de membrana hidrofóbica ePTFE sobre `BME280` e `MH-Z19B`; inclinação do invólucro de $15^\circ$ para escoamento de condensado; distância mínima de $1{,}5\text{ m}$ de bicos nebulizadores e campânulas/fornalhas.
3. **Referência externa:** 1 sensor `BME280` em abrigo meteorológico ventilado fora do galpão (sombra) para comparar entalpia externa vs. interna e decidir se a abertura de ventilação traz alívio térmico ou apenas ar mais quente/úmido.

---

## 5. Matriz de Adequação por Perfil de Aviário / Implantação

| Sensor / Família | Bancada Didática TCA29 | Galpão Convencional (Pequeno Porte) | Galpão Túnel Climatizado | Galpão *Dark House* Integrado |
| :--- | :---: | :---: | :---: | :---: |
| **BME280** ($T$, $UR$, $P$) | ✓ | ✓ | ✓ | ✓ |
| **DHT22** (backup / comparativo) | ✓ | ✓ | — | — |
| **DHT11** (somente contraste didático) | ✓ | — | — | — |
| **DS18B20 Inox** (cama, água, TGN) | ✓ | ✓ | ✓ | ✓ |
| **MQ-135** ($\text{NH}_3$ / qualidade do ar) | ✓ | ✓ | ✓ | — |
| **MQ-137** ($\text{NH}_3$ mais seletivo) | — | ✓ | ✓ | ✓ |
| **MH-Z19B / SCD41** ($\text{CO}_2$ até 5.000 ppm) | — | — | ✓ | ✓ |
| **BH1750** (luminosidade em lux) | ✓ | ✓ | ✓ | ✓ |
| **LDR** (somente demonstração ADC) | ✓ | — | — | — |
| **HX711 + Célula de Carga** (peso) | ✓ | — | ✓ | ✓ |
| **HC-SR04** (bancada) / **JSN-SR04T** (silo) | ✓ | ✓ | ✓ | ✓ |
| **YF-S201** (vazão de água) | ✓ | ✓ | ✓ | ✓ |

---

## 6. Síntese de Seleção para o AviSense-OestePR e Vínculo com a Literatura

Para equilibrar **rigor analítico (TCA29)**, **baixo custo para produtores do Oeste do Paraná** e **viabilidade de montagem real**, os sensores catalogados ficam organizados em três pacotes modulares que serão detalhados nos circuitos (Ciclo 03), custos (Ciclo 04), calibração (Ciclo 05) e firmware (Ciclo 07):

1. **Núcleo Base de Ambiência (obrigatório em todos os nós):**
   - `BME280` ($T$, $UR$, $P$) + `MQ-135` (ou `MQ-137` no upgrade $\text{NH}_3$) + `BH1750` (lux) → conectados ao `ESP32`.
   - *Base bibliográfica:* [Trujillo (USP, 2024)](https://teses.usp.br/teses/disponiveis/74/74134/tde-25042025-101130/pt-br.html), [Ximenes & Chweszczuk (UTFPR, 2022)](https://repositorio.utfpr.edu.br/items/2a37e958-ff80-49fb-a115-1b811181036a), [Borges et al. (UFMT, 2022)](https://downloads.editoracientifica.com.br/articles/220207607.pdf) e [Santos & Borges (IFMG, 2022)](https://forscience.ifmg.edu.br/index.php/forscience/pt_BR/article/view/1116).
2. **Módulo de Expansão Manejo (nó auxiliar de silo, água e pesagem):**
   - `HC-SR04` / `JSN-SR04T` (silo) + `YF-S201` (água) + `HX711` + célula de carga (balança/ração) + `DS18B20` inox (água/cama/TGN).
   - *Base bibliográfica:* [Nunes (UFSC, 2023)](https://repositorio.ufsc.br/bitstream/handle/123456789/248659/TCC.pdf?sequence=1&isAllowed=y) e [Oliveira (USP, 2016)](https://teses.usp.br/teses/disponiveis/74/74134/tde-01062016-102252/pt-br.html).
3. **Módulo de Ventilação Mínima Inverno / Comercial:**
   - Adição de `MH-Z19B` (versão $5.000\text{ ppm}$, ABC desativado) + `MQ-137` para controle conjunto de $\text{CO}_2$ e $\text{NH}_3$ durante o fechamento térmico do inverno no Oeste do Paraná.
   - *Base bibliográfica:* [Timbola (UTFPR, 2026)](https://portaldeinformacao.utfpr.edu.br/Record/riut-1-39417/Details), [Campos Junior (UNESP, 2021)](https://repositorio.unesp.br/entities/publication/9e4ac2a6-234d-4344-8481-e5da4101d650) e [Sakata (UNESP, 2025)](https://repositorio.unesp.br/entities/publication/8385654a-8a9b-4ad1-bc85-018d14ee6dd4).
