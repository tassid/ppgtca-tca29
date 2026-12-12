# 14 — Projeto de Campo: Invólucro IP65, Proteção de Sensores, Planta Baixa (100 m × 12 m) e Comissionamento

> **Projeto:** AviSense-OestePR — PPGTCA / TCA29 (UTFPR — Câmpus Medianeira)  
> **Escopo:** Engenharia mecânica, elétrica e de radiofrequência (RF) para implantação real em aviários comerciais de frango de corte no Oeste do Paraná (**100 m × 12 m**, $1.200\text{ m}^2$, $\approx 15.600$ aves a $13\text{ aves/m}^2$). Integra a planta baixa vetorial em escala ([`circuitos/05-planta-baixa-posicionamento-galpao.svg`](../circuitos/05-planta-baixa-posicionamento-galpao.svg)), especificação de invólucro **IP65** com membrana hidrofóbica **ePTFE**, segregação térmica e química dos sensores MOX/NDIR, protocolo de sobrevivência no **vazio sanitário**, proteção contra surtos atmosféricos (**DPS Classe II / ABNT NBR 5410**), queda de tensão em campo e **checklist de comissionamento** para a Onda 1 (Medianeira/Matelândia).

> **Nota de rigor científico e transparência:** os orçamentos de enlace RF (*link budget*), a análise de queda de tensão em cabos e as constantes de difusão em membrana ePTFE apresentados neste guia constituem **cálculos analíticos de engenharia de projeto** baseados nos *datasheets* dos fabricantes, nas normas ABNT/IEC vigentes e na literatura experimental de referência (especialmente Nunes et al., 2011; Oliveira, 2016; Trujillo, 2024). As verificações empíricas de `RSSI`/`SNR` em granja, resistência de aterramento e estabilidade de vedação após ciclos de lavagem integram o **checklist de comissionamento da Seção 6** para execução em campo na Onda 1.

---

## 1. Planta Baixa do Galpão Comercial (100 m × 12 m) e Posicionamento Espacial

Em um galpão avícola de ventilação túnel por pressão negativa típico do Oeste do Paraná (**100 m de comprimento × 12 m de largura**, pé-direito útil sob forro de $3{,}20\text{ m}$, cumeeira a $4{,}50\text{ m}$, orientado preferencialmente no eixo **Leste–Oeste** para reduzir a incidência solar direta sobre as laterais), o ar ingressa pelas **placas evaporativas (*cooling pads*)** na extremidade `0 m`, percorre longitudinalmente o túnel a velocidades de $1{,}5\text{ a }2{,}8\text{ m/s}$ (no verão) e é expelido pela bateria de **6 a 8 exaustores** na extremidade `100 m`.

Como demonstrado experimentalmente por Oliveira (USP/FZEA, 2016), um único ponto de medição não representa a realidade bioclimática do lote: ao longo de $100\text{ m}$, a dissipação metabólica de $15.600$ aves gera um **gradiente térmico longitudinal de $+3\,^\circ\text{C}$ a $+6\,^\circ\text{C}$** e um acúmulo progressivo de umidade e gases ($\text{NH}_3$ e $\text{CO}_2$) da entrada para a exaustão.

![Planta Baixa, Corte Longitudinal e Detalhe IP65 do Galpão 100 m x 12 m](../circuitos/05-planta-baixa-posicionamento-galpao.svg)

### 1.1 Mapa de Coordenadas dos 4 Nós Sensores, Periféricos de Manejo e Infraestrutura

A tabela abaixo concilia a distribuição longitudinal dos **4 nós sensores** adotada no simulador MQTT e no contrato JSON Schema (Ciclo 13 — [`iot/simulador_nos_mqtt.py`](../iot/simulador_nos_mqtt.py)) com o **Nível 3 do BOM** (Ciclo 04 — [`dados/bom_custos.csv`](../dados/bom_custos.csv)):

| Elemento / ID Lógico | Coordenada $(x, y, z)$ | Sensores / Equipamentos | Justificativa Zootécnica e de Engenharia |
| :--- | :---: | :--- | :--- |
| **`NO-01-ENTRADA`** | $(12\text{ m},\; 6{,}0\text{ m},\; 0{,}40\text{ m})$ | `ESP32` + `BME280` (ePTFE) + `MQ-135` + `BH1750` + `DS18B20` | Mede a eficiência real de resfriamento das placas evaporativas no verão e detecta entrada de ar frio excessivo no inverno. Afastado $\ge 3\text{ m}$ da placa/nebulizador para evitar impacto direto de gotículas. |
| **`NO-02-ZONA1`** | $(33\text{ m},\; 6{,}0\text{ m},\; 0{,}40\text{ m})$ | `ESP32` + `BME280` (ePTFE) + `MQ-135` + `BH1750` + `DS18B20` | Ponto de referência térmica da **área de pinteiro** (1ª–2ª semana, quando a cortina divisória isola o terço inicial de `0–40 m` sob aquecimento). |
| **`NO-03-ZONA2`** | $(67\text{ m},\; 6{,}0\text{ m},\; 0{,}40\text{ m})$ | `ESP32` + `BME280` + **`MQ-137`** ($\text{NH}_3$) + **`MH-Z19B`** ($\text{CO}_2$ NDIR) + **`HX711`** (balança) | Ponto crítico de **acúmulo gasoso na ventilação mínima de inverno** (Timbola, UTFPR, 2026) e posição representativa para pesagem voluntária das aves na plataforma suspensa. |
| **`NO-04-EXAUSTAO`** | $(92\text{ m},\; 6{,}0\text{ m},\; 0{,}40\text{ m})$ | `ESP32` + `BME280` + `MQ-135` + `BH1750` + interface com **Quadro de Atuadores** | Monitora o **pico térmico/ITU** próximo aos exaustores e concentra a malha fechada local + *fail-safe* (Ciclo 07), mantendo controle autônomo mesmo em queda total de rede. |
| **Sensor Externo (`BME280-EXT`)** | $(-3\text{ m},\; 12{,}5\text{ m},\; 1{,}80\text{ m})$ | `BME280` em abrigo meteorológico ventilado (face Sul, à sombra) | Mede temperatura e umidade externas sem radiação direta; permite calcular **entalpia externa** e bloquear nebulização quando $UR_{\text{ext}}$ inviabiliza resfriamento evaporativo. |
| **Silo Metálico Externo** | $(-4\text{ m},\; 6{,}5\text{ m},\; 5{,}50\text{ m})$ | **`JSN-SR04T`** (ultrassom selado IP66) + **`DS18B20`** (ar interno no topo) | Mede distância até a ração com compensação térmica $v_{\text{som}}(T)$ (Ciclo 05). **Regra crítica:** respeitar a **zona morta de $25\text{ cm}$** abaixo do transdutor (instalar em flange sobreposto acima do nível máximo de enchimento) e apontar perpendicularmente ao centro, fora da trajetória direta do jato de carregamento. |
| **Entrada / Linha de Água** | $(-4\text{ m},\; 11{,}0\text{ m},\; 1{,}00\text{ m})$ | **Filtro Y** (malha fina) + **`YF-S201`** (1/2") + **`DS18B20`** (poço termométrico) | Instalado a montante dos reguladores de pressão das 4 linhas *nipple* em trecho reto ($\ge 10\times D$ antes e $\ge 5\times D$ depois para perfil de escoamento laminar). O Filtro Y previne travamento do rotor por biofilme/sedimentos (mitigação FMEA `F14`). |
| **Quadro de Atuadores e Potência** | $(103\text{ m},\; 6{,}0\text{ m},\; 1{,}50\text{ m})$ | 4× Relés `JD-VCC`, Conversor PWM$\to 0\text{–}10\text{ V}$ VFD, Termostato $38\,^\circ\text{C}$, Chaves `M/0/A`, 2× **DPS Classe II**, **Nobreak 600 VA** | Instalado em **área seca externa / sala de máquinas** adjacente aos exaustores, reduzindo comprimento de cabos de potência e isolando eletrônica de comando da lavagem interna. |
| **Gateway de Borda + Ponte LoRa** | $(50\text{ m},\; 12{,}8\text{ m},\; 1{,}60\text{ m})$ *(antena a $5{,}8\text{ m}$)* | `ESP32` + `SX1276/RFM95W` (`915 MHz AU915`) + `MicroSD` + `RTC DS3231` + `OLED` + Sirene `120 dB` | Posicionado no **centro geométrico** ($x = 50\text{ m}$) para dividir a distância máxima de `ESP-NOW` ao meio ($\le 42\text{ m}$ até `NO-01` e `NO-04`), reduzindo a perda de percurso em $\approx 6\text{ dB}$ frente à instalação em uma extremidade. |

> **Conciliação modular dos nós (Ciclos 03/04 vs. 13/14):** no BOM Nível 3 do Ciclo 04, o hardware prevê `4` nós de campo + `1` Gateway de galpão + `1` Receptor na sede. Em instalações onde o silo e a entrada de água ficam na extremidade oposta ao quadro de comando (como ilustrado na planta baixa), os sensores `JSN-SR04T` e `YF-S201` podem ser ligados por cabo blindado ao nó de extremidade mais próximo (`NO-01` ou `NO-04`, consolidando em **4 nós lógicos** como no Ciclo 13) ou acoplados a um **5º nó externo dedicado em *deep-sleep*** (+R$ 135,00 em `ESP32` + caixa IP65) sem alterar o contrato `iot/schema-telemetria.json`.

### 1.2 Altura de Instalação: Nível das Aves vs. Teto/Forro

Uma falha recorrente em montagens amadoras é fixar sensores de temperatura e amônia na altura dos olhos do tratador ($1{,}70\text{ m}$) ou sob o forro ($2{,}80\text{ m}$):
1. **Estratificação vertical de temperatura e gases:** a amônia ($\text{NH}_3$, massa molar $17{,}03\text{ g/mol}$) é emitida pela degradação microbiana da cama no piso; embora seja mais leve que o ar seco ($28{,}97\text{ g/mol}$), sua concentração é **máxima nos primeiros $0{,}20\text{–}0{,}50\text{ m}$ acima da cama** onde as aves respiram. Já o $\text{CO}_2$ ($44{,}01\text{ g/mol}$) é mais denso que o ar e tende a se estratificar na zona inferior durante a ventilação mínima de inverno.
2. **Altura operacional recomendada:** a câmara de sensores deve operar entre **$0{,}35\text{ m}$ e $0{,}50\text{ m}$ acima da cama** (ajustando gradualmente pela roldana de $0{,}30\text{ m}$ na 1ª semana para $0{,}50\text{ m}$ na 6ª semana, sempre logo acima do dorso das aves).
3. **Sistema de suspensão retrátil (cabo de aço inox + roldana no forro):** cada nó fica suspenso por cabo de aço inoxidável de $1{,}5\text{ mm}$ com trava rápida lateral, permitindo:
   - manter a câmara sensora na zona respiratória durante os 42 dias do lote, protegida por **gaiola cilíndrica perfurada de aço inox** contra bicagem (mitigação FMEA `F13`);
   - **içar o conjunto inteiro a $z \ge 2{,}60\text{ m}$** próximo ao forro em menos de 30 segundos por nó antes da retirada de cama e lavagem de alta pressão no vazio sanitário (mitigação FMEA `F05`).

---

## 2. Propagação de Radiofrequência (RF) em Aviários: `2,4 GHz` vs. `LoRa 915 MHz`

### 2.1 Evidência Empírica de Campo (Nunes et al., RBEAA/SciELO, 2011)

O estudo de **Nunes et al. (2011)** — *Avaliação da propagação de sinais de radiofrequência para tecnologia Zigbee em granja de frango de corte* (*Revista Brasileira de Engenharia Agrícola e Ambiental*, v. 15, n. 1, p. 102–107) — avaliou sinais em **$2{,}4\text{ GHz}$** (mesma faixa ISM do `ESP-NOW` e Wi-Fi) em aviário comercial real com modelo de atenuação *log-distance shadowing*. Os fatores críticos que degradam o enlace em $2{,}4\text{ GHz}$ dentro de um galpão avícola são:
- **Estrutura metálica e fechamento:** telhas galvanizadas, treliças, pilares, linhas de comedouros tubulares e **silos metálicos externos** provocam reflexão múltipla (*multipath*) e bloqueio severo ($> 15\text{–}25\text{ dB}$ através de chapa metálica);
- **Absorção dielétrica pela massa das aves e umidade:** a água corporal das aves ($15.600$ aves atingindo $\sim 43\text{ toneladas}$ de biomassa ao 42º dia) e a alta umidade relativa ($UR = 65\text{–}85\%$, agravada sob nebulização) absorvem fortemente a faixa de $2{,}4\text{ GHz}$ quando as antenas permanecem próximas ao piso ($z < 0{,}5\text{ m}$);
- **Ruído eletromagnético (EMI) na zona de exaustão:** motores trifásicos e inversores de frequência (VFD) na extremidade `90–100 m` elevam o piso de ruído de banda larga.

### 2.2 Estratégia Arquitetural em Duas Camadas RF

Para contornar essas barreiras físicas sem encarecer os nós:
1. **Camada Intra-Galpão (`ESP-NOW 2,4 GHz`, sem custo extra de rádio):**
   - **Gateway no centro ($x = 50\text{ m}$):** limita o enlace máximo a $38\text{ m}$ (`NO-01`) e $42\text{ m}$ (`NO-04`);
   - **Separação entre altura de sensor e altura de antena (ou visada livre):** a caixa do nó fica em $0{,}40\text{ m}$, mas quando a versão do `ESP32` utiliza módulo com conector IPEX/u.FL (`ESP32-WROOM-32U`) ou cabo sensor curto, recomenda-se manter a antena `2,4 GHz` com **visada livre no corredor superior ($2{,}2\text{–}2{,}6\text{ m}$)** sob o forro térmico — evitando o *shadowing* da biomassa das aves e das linhas de comedouros metálicos. Nos nós com antena PCB integrada no próprio invólucro a $0{,}40\text{ m}$, a polarização vertical e o posicionamento no eixo central ($y = 6{,}0\text{ m}$, longe dos pilares laterais) preservam a margem de enlace até $42\text{ m}$.
2. **Camada Inter-Galpão / Sede (`LoRa 915 MHz — faixa AU915`, ANATEL Res. nº 680/2017):**
   - Frequência sub-GHz ($\lambda \approx 32{,}8\text{ cm}$ contra $12{,}5\text{ cm}$ em $2{,}4\text{ GHz}$) oferece **menor perda em espaço livre ($\approx -8{,}4\text{ dB}$ na mesma distância)** e difração muito superior em torno de mata ciliar, galpões vizinhos e relevo ondulado do Oeste do Paraná (Ciclo 06);
   - A antena omnidirecional de $5\text{ dBi}$ do Gateway é montada em **mastro externo a $h = 5{,}8\text{ m}$** (pelo menos $1{,}3\text{ m}$ acima da cumeeira metálica de $4{,}5\text{ m}$), desobstruindo a 1ª Zona de Fresnel em enlaces rurais de $0{,}5\text{ a }3{,}0\text{ km}$ até a sede.

### 2.3 Orçamento de Enlace Teórico (*Link Budget* — Estimativa de Engenharia)

> **Rótulo de transparência:** os valores abaixo são **estimativas analíticas de projeto** (*log-distance* com margem de sombreamento interior $n \approx 2{,}8$ para $2{,}4\text{ GHz}$ em galpão e modelo rural para `LoRa 915 MHz`), a serem validadas via `RSSI`/`SNR` real no comissionamento (Seção 6).

| Parâmetro do Enlace | `ESP-NOW 2,4 GHz` (Nó 4 $\to$ Gateway, $d = 42\text{ m}$) | `LoRa 915 MHz AU915` (Gateway $\to$ Sede, $d = 2{,}0\text{ km}$, SF9 / BW 125 kHz) |
| :--- | :---: | :---: |
| **Potência de Transmissão ($P_{TX}$)** | $+19{,}5\text{ dBm}$ (`ESP32` padrão) | $+20{,}0\text{ dBm}$ (`SX1276/RFM95W`) |
| **Ganhos de Antena ($G_{TX} + G_{RX}$)** | $+2{,}0 + 2{,}0 = +4{,}0\text{ dBi}$ | $+5{,}0 + 5{,}0 = +10{,}0\text{ dBi}$ |
| **Perdas de Cabo / Conectores ($L_c$)** | $-1{,}5\text{ dB}$ | $-2{,}0\text{ dB}$ (*pigtail* SMA curto) |
| **Perda em Espaço Livre ($FSPL$)** | $-72{,}7\text{ dB}$ ($42\text{ m}$, $2{,}44\text{ GHz}$) | $-97{,}7\text{ dB}$ ($2{,}0\text{ km}$, $915\text{ MHz}$) |
| **Atenuação Adicional (*Shadowing* / Obstáculos)** | $-18{,}0\text{ dB}$ *(aves, estrutura, UR — conservador)* | $-25{,}0\text{ dB}$ *(árvores, relevo rural Oeste PR)* |
| **Sinal Recebido Estimado ($P_{RX}$)** | **$\approx -68{,}7\text{ dBm}$** | **$\approx -94{,}7\text{ dBm}$** |
| **Sensibilidade do Receptor ($S_{RX}$)** | $-92{,}0\text{ dBm}$ (`ESP-NOW` 1 Mbps) | $-129{,}0\text{ dBm}$ (`LoRa` SF9 / BW 125 kHz) |
| **Margem de Enlace (*Fade Margin*)** | **$\approx +23{,}3\text{ dB}$** *(robusto)* | **$\approx +34{,}3\text{ dB}$** *(alta resiliência sob chuva)* |

---

## 3. Projeto Mecânico do Invólucro IP65 e Proteção Física/Química dos Sensores

O interior de um aviário comercial é um dos ambientes mais hostis da engenharia agroindustrial: combina **poeira fina orgânica de cama** (maravalha, descamação de penas e ração), **gás amônia corrosivo** ($\text{NH}_3$ formando hidróxido de amônio em superfícies úmidas, atacando trilhas de cobre e conectores), **nebulização líquida**, **insetos** (especialmente o cascudinho/besouro-da-cama *Alphitobius diaperinus*, que se abriga em frestas aquecidas de placas eletrônicas!) e **lavagens periódicas com jato de alta pressão e desinfetantes**.

### 3.1 Normativa ABNT NBR IEC 60529: Por que IP65 **Não** Sobrevive Sozinho à Lavadora de Alta Pressão

Um equívoco frequente em especificações de campo é assumir que uma caixa "IP65" pode receber jato direto de lavadora de alta pressão:

| Grau IP (IEC 60529) | 1º Dígito (Sólidos) | 2º Dígito (Água) — Condição de Ensaio | Comportamento no Aviário |
| :---: | :--- | :--- | :--- |
| **IP54** | Poeira limitada (pode acumular) | Respingos de qualquer direção | **Insuficiente:** poeira fina entra na PCB e falha em nebulização pesada. |
| **IP65** *(adotado no AviSense)* | **6 — Totalmente estanque a poeira** | **5 — Jatos de baixa pressão:** bico $6{,}3\text{ mm}$, vazão **$12{,}5\text{ L/min}$** a $3\text{ m}$ ($\approx 0{,}3\text{ bar}$) | **Adequado para operação normal** (poeira de cama, nebulização, condensação, besouro-da-cama), **mas NÃO suporta lavadora de alta pressão ($80\text{–}150\text{ bar}$)**. |
| **IP69K** *(DIN 40050-9 / ISO 20653)* | **6 — Totalmente estanque a poeira** | **9K — Alta pressão/temperatura:** $80\text{–}100\text{ bar}$ a $80\,^\circ\text{C}$ a curta distância | Invólucro industrial caro e incompatível com aberturas de sensores de gás abertos. **Solução econômica do AviSense:** IP65 em operação + **içamento ao forro + tampa estanque** no vazio sanitário (Seção 4). |

### 3.2 Especificação Construtiva da Caixa Hermética do Nó (`200 × 150 × 100 mm`)

1. **Corpo da caixa:** ABS ou policarbonato (PC) com aditivo UV-estabilizado (ex.: linha industrial de sobrepor $200\times 150\times 100\text{ mm}$ com tampa parafusada e **anel de vedação O-ring em borracha EPDM ou neoprene**).
2. **Proibição absoluta de silicone acético / selantes com siloxanos:** conforme destacado na análise crítica (Ciclo 09, Seção 2.1), vapores voláteis de compostos organossilícicos (siloxanos liberados na cura de silicones comuns) **envenenam irreversivelmente a superfície catalítica de $\text{SnO}_2$ dos sensores `MQ-135` e `MQ-137`**, formando uma película vítrea de sílica ($\text{SiO}_2$) que derruba a sensibilidade à amônia. Toda vedação mecânica deve usar **borracha EPDM/neoprene, prensa-cabos certificados ou fita PTFE**.
3. **Proteção da eletrônica interna (*Conformal Coating*):** após a montagem e validação de bancada, toda a PCB (exceto as cabeças dos sensores, conectores e botões) recebe duas demãos de **verniz acrílico isolante (*conformal coating*)** para impedir corrosão eletroquímica das soldas por vapor de $\text{NH}_3$ e umidade condensada.

### 3.3 Membrana Hidrofóbica ePTFE no `BME280` e Segregação Térmica Interna

O `BME280` precisa trocar ar e vapor d'água com o galpão para medir $T$, $UR$ e pressão barométrica, mas não pode receber poeira orgânica nem água líquida:
- **Membrana ePTFE (*expanded polytetrafluoroethylene*):** disco adesivo ou plugue respirável com poros de **$0{,}2\text{ a }0{,}45\,\mu\text{m}$** instalado na face inferior da câmara dedicada do `BME280` (voltada para baixo, protegida por gravidade contra deposição de poeira). Os microporos hidrofóbicos permitem a difusão livre de vapor d'água e gases ($\text{O}_2$, $\text{N}_2$, pressão), enquanto bloqueiam gotículas de nebulização e partículas de cama;
- **Impacto na constante de tempo ($\tau_{63}$):** a difusão através da membrana ePTFE e da pequena câmara frontal aumenta a constante de tempo de umidade do `BME280` de $\sim 1\text{ s}$ (sensor exposto) para aproximadamente **$15\text{–}45\text{ s}$** — completamente aceitável frente à dinâmica térmica de um galpão de $1.200\text{ m}^2$ (cuja constante de tempo real é da ordem de $5\text{ a }15\text{ minutos}$);
- **Segregação térmica interna obrigatória (erro de autoaquecimento):** o elemento aquecedor de Ni-Cr do `MQ-135`/`MQ-137` dissipa $\approx 750\text{–}850\text{ mW}$ continuamente a $\sim 250\text{–}350\,^\circ\text{C}$ internos. Se montado na mesma cavidade fechada que o `BME280`, eleva a temperatura local do `BME280` em **$+1{,}5\,^\circ\text{C}$ a $+3{,}5\,^\circ\text{C}$** (o que também reduz artificialmente a $UR$ lida em $-5\text{ a }-12\text{ p.p.}$!). **Regras obrigatórias de projeto:**
  1. Divisória física interna de material isolante (ABS/EVA fechado) separando a câmara do `BME280` da câmara do `MQ-135`/`MQ-137`, com distância mínima de **$\ge 5\text{ cm}$**;
  2. Operar o `BME280` em **`Forced Mode`** (Ciclos 02 e 07), minimizando o próprio autoaquecimento do chip;
  3. Posicionar a câmara do `MQ` na lateral/base com ventilação própria de forma que a pluma convectiva quente suba para fora e nunca atravesse o `BME280`.

### 3.4 Câmara Respirável dos Sensores de Gases (`MQ-135`/`MQ-137` e `MH-Z19B`), `BH1750` e Prensa-Cabos

| Componente | Interface com o Ambiente | Proteção Mecânica / Química Aplicada |
| :--- | :--- | :--- |
| **`BME280`** | Abertura inferior ($\varnothing\,12\text{ mm}$) selada com **membrana ePTFE** | Bloqueio de água líquida e poeira; isolado termicamente do `ESP32` e do `MQ`. |
| **`MQ-135` / `MQ-137`** | Câmara inferior/lateral com **tela dupla de aço inox (malha 80–100 mesh)** + colar roscado para tampa estanque | Impede entrada de penas, maravalha e *Alphitobius diaperinus*; recebe tampa estanque na lavagem. |
| **`MH-Z19B` ($\text{CO}_2$, Nó 3)** | Câmara interna com filtro de poeira original + barreira contra condensação | Mantido acima do ponto de orvalho; **comando `ABC OFF` (`0x79 0x00`)** garantido no boot (FMEA `F07`). |
| **`BH1750` (Lux)** | **Janela óptica em acrílico cristal ou policarbonato transparente** selada com anel EPDM na face superior/lateral | Preserva leitura de iluminância sem abrir a vedação IP65; fator de transmitância ($\approx 90\text{–}92\%$) compensado por ganho simples em bancada. |
| **Entrada de cabos** | **Prensa-cabos `PG9` exclusivamente na face inferior** da caixa + ***drip loop* (laço de gotejamento de $\ge 8\text{ cm}$)** | Nenhuma água condensada escorre pelo cabo para dentro da rosca do prensa-cabo; **proibido perfurar a face superior** da caixa IP65! |
| **Proteção externa** | **Gaiola cilíndrica perfurada em aço inox** envolvendo o conjunto inferior + suporte de suspensão tensionado | Impede bicagem direta pelas aves e danos mecânicos por manejo do tratador (FMEA `F13`). |

---

## 4. Protocolo de Proteção no Vazio Sanitário (Lavagem e Desinfecção)

Entre lotes (a cada 42–45 dias), os aviários do Oeste do Paraná passam por **10 a 14 dias de vazio sanitário** envolvendo: remoção/fermentação da cama, varrição a seco, **lavagem com lavadora de alta pressão ($80\text{–}150\text{ bar}$) + detergente alcalino**, aplicação de **cal virgem / hidratada** no piso e **pulverização/termonebulização de desinfetantes químicos** (amônia quaternária, glutaraldeído, formaldeído ou peróxido de hidrogênio).

Qualquer exposição direta dos sensores `MQ-135`/`MQ-137` ou `BME280` a esses agentes resulta em **falha imediata ou envenenamento permanente** (FMEA `F05`, $\text{RPN}_0 = 240 \to \text{RPN}_1 = 36$). O protocolo abaixo é obrigatório em todo ciclo:

```mermaid
flowchart LR
    F1["FASE 1: Pré-Lavagem (Dia 43 — Saída das Aves)\n1. Desligar disjuntor dos nós (modo serviço)\n2. Encaixar tampas estanques nas câmaras MQ/BME\n3. Içar Nós 1–4 ao forro (z >= 2,60 m) pela roldana\n4. Proteger quadro externo e silo (fechar portas)"] --> F2["FASE 2: Lavagem e Desinfecção (Dias 44–50)\n• Zona de exclusão: ZERO jato direto acima de 2,2 m nos nós\n• Desinfetante / cal aplicados com sensores lacrados e içados\n• Limpeza paralela do Filtro Y / YF-S201 (a cada 3 lotes)"]
    F2 --> F3["FASE 3: Retorno e Recalibração (48 h pré-alojamento)\n1. Aguardar galpão 100% seco e ventilado\n2. Descer nós a 0,35 m e remover tampas estanques\n3. Limpar janela BH1750 / tela inox (pincel seco)\n4. Inspecionar/trocar disco ePTFE se escurecido\n5. Energizar >= 24 h (burn-in) + CAL_R0 + Zero CO2 (400 ppm)\n6. Conferir tara HX711 (2 kg), M/0/A, nobreak e sirene"]
```

### 4.1 Regras Inegociáveis do Vazio Sanitário
1. **Nunca energizar `MQ-135`/`MQ-137` com a tampa estanque fechada** (risco de superaquecimento interno na cavidade fechada e acúmulo de gases residuais).
2. **Nunca usar álcool isopropílico, solventes ou limpadores com silicone** sobre a tela do `MQ` ou sobre a membrana `ePTFE` — utilizar apenas ar comprimido seco de baixa pressão e pincel de cerdas macias na janela acrílica do `BH1750`.
3. **Aguardar ventilação completa após pulverização de desinfetantes** antes de destampar os sensores: vapores residuais de glutaraldeído e amônia quaternária deslocam permanentemente a linha de base $R_0$ dos sensores MOX.

---

## 5. Proteção Elétrica Rural, Surtos Atmosféricos (DPS), Queda de Tensão e EMI

A Mesorregião Oeste do Paraná está situada em uma das regiões de **maior densidade de descargas atmosféricas (raios) do Brasil**, com extensos ramais de distribuição rural da Copel expostos a tempestades convectivas de primavera/verão (Ciclos 06 e 09, FMEA `F01` e `F08`). O projeto elétrico de campo segue as diretrizes da **ABNT NBR 5410** (instalações elétricas de baixa tensão) e da **ABNT NBR 5419** (proteção contra descargas atmosféricas — coordenação de DPS).

### 5.1 Arquitetura de Proteção em 3 Estágios

```mermaid
flowchart LR
    R["Rede Rural Copel\n220 V AC (F + N + PE)"] --> E1["ESTÁGIO 1 — Quadro Geral / Comando\n• Disjuntor Curva C (10 A)\n• 2x DPS Classe II (275 V / 20 kA)\n• Barramento Equipotencial (BEP)\n• Nobreak 600 VA (Gateway + Nó 4)"]
    E1 --> E2["ESTÁGIO 2 — Interface de Cargas (Quadro)\n• Fonte Isolada 5 V 1 A (JD-VCC)\n• 4x Snubber RC (100 R + 100 nF X2)\n• 4x MOV 275 V nas bobinas contatores\n• Separação eletrodutos >= 15 cm\n• Termostato 38 C + Chaves M/0/A"]
    E1 --> E3["ESTÁGIO 3 — Cada Nó de Campo (IP65)\n• Fonte local estabilizada 5 V 2 A\n• Fusível PTC rearmável 1,5 A\n• Diodo TVS SMBJ5.0A (clamping 5 V)\n• Capacitores 470 uF + 100 nF\n• Malha blindada aterrada 1 ponto"]
```

### 5.2 Detalhamento de Aterramento, DPS e Segregação EMI
- **Coordenação de DPS (Classe II no quadro de comando):** instalados **2× DPS Classe II (`275 V / 20 kA`, Clamper/Embrastec — cotados no Ciclo 04)** protegendo Fase–PE e Neutro–PE, conectados ao **Barramento de Equipotencialização Principal (BEP)** com condutor de cobre verde-amarelo $\ge 4\text{ mm}^2$ o mais curto e retilíneo possível ($< 0{,}5\text{ m}$ para minimizar indutância parasita $L\cdot di/dt$ sob surto). Inspecionar anualmente a janela de sinalização (verde = íntegro; vermelho = substituir);
- **Separação física de cabos (NBR 5410 + mitigação EMI):** cabos de sinais analógicos/digitais (ex.: cabo manga blindado `4×24 AWG` para `DS18B20`, `YF-S201`, `JSN-SR04T` ou saída `0–10 V` do VFD) devem trafegar em **eletroduto PVC rígido independente**, mantendo afastamento mínimo de **$\ge 15\text{ cm}$** de cabos de força AC dos exaustores ($220/380\text{ V}$) e cruzamentos estritamente a **$90^\circ$**;
- **Aterramento de malha blindada em ponto único (*Single-Point Grounding*):** a malha metálica do cabo manga blindado deve ser ligada ao `GND`/referência **somente na extremidade do nó/quadro**, deixando a extremidade do sensor isolada (termorretrátil). Aterrar ambas as pontas cria um laço de terra (*ground loop*) que injeta ruído de $60\text{ Hz}$ e surtos diferenciais direto no `ADC1` e no barramento `1-Wire`;
- **Isolação galvânica de atuadores (`JD-VCC`):** conforme o Esquema 02 (Ciclo 03), o jumper `JD-VCC` do módulo de relés permanece **removido**, alimentando as bobinas por fonte isolada dedicada (`5 V 1 A`) e suprimindo o arco indutivo dos contatores `WEG CWM` na origem com **Snubber RC (`100 Ω 1 W` + `100 nF X2 275 V AC`) + varistor `MOV 275 V`**.

### 5.3 Engenharia de Alimentação ao Longo de 100 m: Por que **Não** Distribuir `5 V DC` por Cabo Longo

Um erro crítico de projeto de campo é tentar alimentar os 4 nós a partir de uma única fonte central de `5 V DC` com `40–50 m` de cabo:
- Considere um cabo de cobre `2×0,75 mm²` ($\rho \approx 0{,}0178\;\Omega\cdot\text{mm}^2/\text{m}$, resistência de ida e volta $R_{2\times 50\text{ m}} \approx 2{,}37\;\Omega$) conduzindo $I = 0{,}55\text{ A}$ (ESP32 em pico TX Wi-Fi/ESP-NOW + aquecedor `MQ-135`/`137` + `MH-Z19B`):
  $$\Delta V = I \cdot R = 0{,}55\text{ A} \times 2{,}37\;\Omega \approx 1{,}31\text{ V}$$
- A tensão chegaria ao nó em **$3{,}69\text{ V}$** — causando ***brownout reset* imediato do `ESP32`** e inviabilizando o aquecedor de $5{,}00\text{ V}\pm 5\%$ do `MQ-135`/`MQ-137`!
- **Solução adotada no AviSense-OestePR (alinhada ao BOM Nível 3, Ciclo 04):** distribuir **alimentação AC ($220\text{ V}$ em cabo PP $2\times 1{,}5\text{ mm}^2$ sob disjuntor dedicado `10 A` + DPS)** ou barramento **`24 V DC`** ao longo do corredor superior do forro, com **fonte estabilizada local de `5 V 2 A` (ou conversor *buck* isolado) montada junto a cada nó**, mantendo o trecho em `5 V DC` com comprimento inferior a **$0{,}5\text{ m}$** ($\Delta V < 0{,}02\text{ V}$ e *ripple* $< 50\text{ mV}_{pp}$ no aquecedor MOX).

---

## 6. Checklist Completo de Comissionamento em Granja (Onda 1 — Medianeira / Matelândia)

Antes de habilitar a malha fechada em um lote real com aves vivas, a equipe de implantação (pesquisador PPGTCA + eletricista + produtor/técnico da cooperativa) deve executar e assinar os **20 itens verificáveis** abaixo:

### 6.1 Verificações Mecânicas, IP65 e Posicionamento (Itens 01–06)

| # | Item de Verificação | Procedimento de Campo | Critério Objetivo de Aprovação |
| :-: | :--- | :--- | :--- |
| **01** | Coordenadas e alturas dos 4 nós | Medir posições ($12$, $33$, $67$, $92\text{ m}$ no eixo $y = 6\text{ m}$) e altura inicial ($0{,}35\text{ m}$ acima da cama) | Desvio posicional $\le \pm 1{,}0\text{ m}$; afastamento $\ge 3\text{ m}$ de placa evaporativa e bicos nebulizadores |
| **02** | Vedação IP65 e ausência de silicone | Inspecionar O-ring EPDM, tampas parafusadas, *conformal coating* e confirmar ausência de silicone acético | 100% das caixas com anel EPDM íntegro; zero cheiro/resíduo de silicone próximo aos sensores `MQ` |
| **03** | Segregação térmica + membrana ePTFE | Verificar divisória interna ($\ge 5\text{ cm}$ entre `MQ` e `BME280`) e integridade do disco ePTFE na base | Após 1 h ligado em bancada/campo, $\Delta T_{\text{autoaquecimento}} \le 0{,}3\,^\circ\text{C}$ vs. referência externa |
| **04** | Prensa-cabos `PG9` e *drip loop* | Conferir que todas as entradas de cabos estão na face inferior com laço de gotejamento $\ge 8\text{ cm}$ | Zero furos na face superior da caixa; cabos mecanicamente travados sem folga |
| **05** | Sistema de içamento + gaiola inox | Testar subida até o forro ($z \ge 2{,}60\text{ m}$), trava do cabo de aço, encaixe da tampa estanque e gaiola anti-bicagem | Operação completa em $< 30\text{ s}$/nó; tampa estanque vedando perfeitamente a câmara do sensor |
| **06** | Instalação do Silo e Linha de Água | Conferir zona morta $\ge 25\text{ cm}$ do `JSN-SR04T` no topo do silo e presença do **Filtro Y** antes do `YF-S201` | Leitura estável no silo vazio ($\pm 2\text{ cm}$) e fluxo sem bolhas/vazamentos na linha de água |

### 6.2 Verificações Elétricas, DPS, Queda de Tensão e EMI (Itens 07–11)

| # | Item de Verificação | Procedimento de Campo | Critério Objetivo de Aprovação |
| :-: | :--- | :--- | :--- |
| **07** | DPS Classe II e aterramento (BEP) | Verificar 2× DPS `275 V / 20 kA` (janelas verdes), cabos $\le 0{,}5\text{ m}$ ao BEP e medição de aterramento (terrômetro) | Janelas verdes OK; resistência de aterramento compatível com NBR 5410 (meta recomendada $\le 10\;\Omega$) |
| **08** | Tensão $V_H$ nos 4 nós sob carga | Medir tensão DC na placa de cada nó com `MQ` aquecido e rádio transmitindo (multímetro True-RMS) | $4{,}90\text{ V} \le V_{CC} \le 5{,}10\text{ V}$ em todos os nós (sem queda de cabo longo) |
| **09** | Isolação galvânica `JD-VCC` e Snubbers | Confirmar jumper `JD-VCC` removido, fonte isolada dedicada e Snubber RC + MOV instalados nas bobinas dos contatores | Continuidade infinita entre `GND` lógico e retorno de potência; zero *reset* do ESP32 em 20 chaveamentos seguidos de exaustores |
| **10** | Segregação de eletrodutos e blindagem | Inspecionar distância entre força AC e sinal ($\ge 15\text{ cm}$) e malha aterrada em ponto único | Zero cruzamento paralelo colado; ausência de ruído de $60\text{ Hz}$ nas leituras `ADC1` e `HX711` |
| **11** | Trava física de segurança (`M/0/A` + $38\,^\circ\text{C}$) | Comutar cada chave manual `M/0/A` e testar termostato bimetálico de $38\,^\circ\text{C}$ com soprador térmico calibrado | Modo `M` opera exaustor com ESP32 desligado; termostato corta aquecimento fisicamente em $38 \pm 2\,^\circ\text{C}$ |

### 6.3 Verificações de RF (`ESP-NOW` e `LoRa`), Rede e Persistência (Itens 12–15)

| # | Item de Verificação | Procedimento de Campo | Critério Objetivo de Aprovação |
| :-: | :--- | :--- | :--- |
| **12** | Enlace intra-galpão `ESP-NOW 2,4 GHz` | Coletar 100 pacotes consecutivos de cada um dos 4 nós no Gateway (x = 50 m) com galpão fechado | **`RSSI` $\ge -78\text{ dBm}$** em todos os nós; taxa de perda de pacotes **$< 1\%$** |
| **13** | Enlace rural `LoRa 915 MHz (AU915)` | Testar transmissão Gateway ($h = 5{,}8\text{ m}$) $\to$ Receptor na Sede (Mosquitto/Node-RED) por 15 min | **`RSSI` $\ge -115\text{ dBm}$**, **`SNR` $\ge -5\text{ dB}$**, perda $< 2\%$ e conformidade faixa `915–928 MHz` |
| **14** | Validação JSON Schema + Node-RED | Inspecionar logs no fluxo `iot/nodered-flow-avisense.json` (Ciclo 13) e banco CSV/SQLite na sede | 100% dos pacotes aprovados em `iot/schema-telemetria.json`; *timestamps* sincronizados via `RTC DS3231` |
| **15** | Resiliência offline (`MicroSD` + desconexão) | Desligar roteador/internet na sede por 10 min e verificar gravação local no Gateway e controle no Nó 4 | Zero interrupção do controle local; 100% dos registros preservados em CSV no `MicroSD` |

### 6.4 Verificações Metrológicas e *Fail-Safe* Final (Itens 16–20)

| # | Item de Verificação | Procedimento de Campo | Critério Objetivo de Aprovação |
| :-: | :--- | :--- | :--- |
| **16** | Identidade de chip e checagem $T$/$UR$ | Confirmar `chip_id == 0x60` (`BME280` original) nos 4 nós e comparar contra termo-higrômetro portátil calibrado | $|\Delta T| \le 0{,}5\,^\circ\text{C}$ e $|\Delta UR| \le 3{,}0\%\text{ UR}$ após coeficientes do Ciclo 05 |
| **17** | *Burn-in* MOX + Zero NDIR (`ABC OFF`) | Executar *burn-in* $\ge 24\text{–}48\text{ h}$, comando `CAL_R0` em ar limpo e zero manual `400 ppm` do `MH-Z19B` (galpão aberto) | `MQ` estável ($\text{NH}_3 \le 3\text{ ppm}$ em ar limpo); `MH-Z19B` lendo $400 \pm 50\text{ ppm}$ com flag `ABC = OFF` |
| **18** | Balança `HX711` e Hidrômetro `YF-S201` | Colocar massa padrão de `2,00 kg` sobre a plataforma e coletar `10,0 L` de água em recipiente aferido | Balança em $2{,}00 \pm 0{,}01\text{ kg}$; hidrômetro em $10{,}0 \pm 0{,}3\text{ L}$ ($\le \pm 3\%$) |
| **19** | Ensaio de falta de energia Copel | Desligar disjuntor da rede elétrica principal por 5 min com sistema operando | Nobreak assume sem *reboot*; alerta `LoRa` chega à sede em $< 15\text{ s}$; **sirene 120 dB** aciona conforme regra |
| **20** | Ensaio de falha de sensor (`ESTADO_FAIL_SAFE`) | Desconectar intencionalmente o cabo I2C do `BME280` do Nó 4 controlador | Após 3 leituras inválidas ($\le 15\text{ s}$), firmware entra em `ESTADO_FAIL_SAFE`: desliga aquecimento/nebulização e mantém ventilação segura |

---

## 7. Referências Técnicas e Normativas

- **ABNT — Associação Brasileira de Normas Técnicas.** *NBR 5410: Instalações elétricas de baixa tensão*. Rio de Janeiro: ABNT, 2004 (versão corrigida 2008).
- **ABNT — Associação Brasileira de Normas Técnicas.** *NBR 5419: Proteção contra descargas atmosféricas — Partes 1 a 4*. Rio de Janeiro: ABNT, 2015.
- **ABNT — Associação Brasileira de Normas Técnicas.** *NBR IEC 60529: Graus de proteção providos por invólucros (Códigos IP)*. Rio de Janeiro: ABNT, 2017.
- **ANATEL — Agência Nacional de Telecomunicações.** *Resolução nº 680, de 27 de junho de 2017* (Regulamento sobre Equipamentos de Radiocomunicação de Radiação Restrita — faixa `915–928 MHz` AU915). Brasília: ANATEL, 2017.
- **BOSCH SENSORTEC.** *BME280 Combined Humidity and Pressure Sensor — Datasheet (BST-BME280-DS002)*. Reutlingen: Bosch Sensortec GmbH, 2022.
- **NUNES, E. F.; CAPPELLI, N. L.; UMEZU, C. K.** Avaliação da propagação de sinais de radiofrequência para tecnologia Zigbee em granja de frango de corte. *Revista Brasileira de Engenharia Agrícola e Ambiental (Agriambi)*, Campina Grande, v. 15, n. 1, p. 102–107, 2011. Disponível em: [SciELO](https://www.scielo.br/j/rbeaa/a/HSW4gH9DvN4CXtfDqdtPwKv/?lang=pt).
- **OLIVEIRA, M. E.** *Desenvolvimento de sistema automatizado de monitoramento de ambientes de produção animal, utilizando uma rede de sensores sem fio*. Dissertação (Mestrado) — Faculdade de Zootecnia e Engenharia de Alimentos (FZEA/USP), Pirassununga, 2016. Disponível em: [Teses USP](https://teses.usp.br/teses/disponiveis/74/74134/tde-01062016-102252/pt-br.html).
- **SANTOS, C. R. B.; BORGES, E. P. C.** Sistema de monitoramento de baixo custo para galpões avícolas de pequeno porte utilizando IoT. *ForScience*, Formiga (IFMG), 2022. Disponível em: [ForScience/IFMG](https://forscience.ifmg.edu.br/index.php/forscience/pt_BR/article/view/1116).
- **TIMBOLA, G.** *Automação microcontrolada da ventilação mínima em uma granja de frangos de corte a partir de sensores de amônia e dióxido de carbono*. Trabalho de Conclusão de Curso (TCC) — Universidade Tecnológica Federal do Paraná (UTFPR), 2026. Disponível em: [RIUT/UTFPR](https://portaldeinformacao.utfpr.edu.br/Record/riut-1-39417/Details).
- **TRUJILLO, P. A. R.** *Avi-Sense ViewFarm: automação dos parâmetros ambientais de um aviário de galinhas de postura*. Dissertação (Mestrado) — Faculdade de Zootecnia e Engenharia de Alimentos (FZEA/USP), Pirassununga, 2024. Disponível em: [Teses USP](https://teses.usp.br/teses/disponiveis/74/74134/tde-25042025-101130/pt-br.html).
