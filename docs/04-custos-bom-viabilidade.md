# 04 — Levantamento de Custos (BOM em 3 Níveis) e Análise de Viabilidade Econômica

> **Projeto:** AviSense-OestePR — PPGTCA / TCA29 (UTFPR — Câmpus Medianeira)  
> **Escopo:** Lista de Materiais (*Bill of Materials* — BOM) realista com cotações pesquisadas no mercado brasileiro (2025/2026) em **3 níveis de implantação**, análise de **CAPEX**, **OPEX** e **TCO por ave**, comparativo técnico-econômico frente a controladores comerciais de aviários e estudo de retorno financeiro (**VPL, TIR e *Payback***) calibrado com indicadores reais da **Embrapa CIAS (Paraná)** e das cooperativas do Oeste do Paraná.

---

## 1. Metodologia de Cotação e Fronteira de Escopo

Muitos protótipos acadêmicos de IoT rural incorrem no equívoco de orçar apenas o microcontrolador e dois sensores em protoboard (ex.: *ESP32 + DHT22 ≈ R$ 60*), omitindo invólucros herméticos, fontes isoladas, proteções elétricas contra EMI/surtos e rádio de longo alcance. Quando levados ao aviário, esses sistemas falham nas primeiras semanas ou custam cinco vezes mais do que o previsto.

Para manter rigor de engenharia e transparência na disciplina TCA29, este levantamento adota quatro diretrizes:
1. **Pesquisa em fornecedores brasileiros (referência 2025/2026):** valores coletados em lojas especializadas nacionais (RoboCore, MakerHero/FilipeFlop, Usinainfo, Eletrogate, Proesi, Mamute Eletrônica, Cirilo Cabos, Loja Clamper, Equitronic) e marketplaces com estoque no Brasil (Mercado Livre e Shopee), sempre em **faixa Mínimo – Médio – Máximo** para absorver variações de frete para o Oeste do Paraná e oscilação cambial/tributária.
2. **Alinhamento 1:1 com os Ciclos 02 e 03:** cada item da BOM corresponde diretamente aos sensores catalogados em [`docs/02-catalogo-sensores.md`](02-catalogo-sensores.md) e aos circuitos desenhados em [`docs/03-circuitos-e-implementacao.md`](03-circuitos-e-implementacao.md).
3. **Separação explícita de escopo (Instrumentação vs. Potência Existente):** o orçamento cobre integralmente a **instrumentação, processamento, comunicação rural, interface de comando isolada, proteções eletrônicas e nobreak**. Não inclui exaustores trifásicos, painéis evaporativos, inversores de frequência (VFD) ou contatores de potência (`WEG CWM`), pois tais equipamentos integram a estrutura elétrica pré-existente do galpão — e seriam exigidos de forma idêntica por qualquer controlador comercial concorrente.
4. **Planilha auditável:** todos os 51 itens detalhados (preço unitário mínimo/médio/máximo, subtotais, fornecedores e especificações) estão disponíveis no arquivo estruturado [`dados/bom_custos.csv`](../dados/bom_custos.csv).

---

## 2. Resumo Consolidado da BOM nos 3 Níveis de Implantação

| Nível (Tier) | Aplicação-Alvo | Escopo Resumido | CAPEX Mínimo (R$) | **CAPEX Médio (R$)** | CAPEX Máximo (R$) |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Nível 1 — Didático TCA29** | Bancada de laboratório (UTFPR Medianeira) | 1 `ESP32` + `BME280` + `MQ-135` + `BH1750` + `DS18B20` + `HC-SR04` + MOSFET `IRLZ44N` + cooler 12 V + protoboard e fontes | 199,50 | **271,00** | 389,00 |
| **Nível 2 — Nó Avícola Piloto** | Teste de campo (1 setor / pequeno aviário) | 1 nó completo em caixa **IP65**, `BME280`, `MQ-135`, `BH1750`, `DS18B20` (3 m), `YF-S201`, relé 4ch isolado (`JD-VCC`), conversor `PWM→0–10 V`, OLED, proteção EMI/TVS/Snubber e cabos blindados | 413,50 | **575,00** | 799,00 |
| **Nível 2+ (Upgrade Gases)** *(opcional)* | Piloto de campo com gases de alta seletividade | Nível 2 substituindo `MQ-135` por `MQ-137` (`+R$ 132,00`) e adicionando `MH-Z19B` NDIR (`+R$ 195,00`) | 665,50 | **902,00** | 1.209,00 |
| **Nível 3 — Galpão Comercial 100 m** | Aviário comercial de corte ($100\text{–}125\text{ m}$, ~19.500 aves) | **4 nós distribuídos** (Entrada, Centro Crítico c/ `MQ-137` + `MH-Z19B`, Saída/Atuação c/ *fail-safe* mecânico, Silo/Água/Balança `JSN-SR04T`+`YF-S201`+`HX711`) + **Gateway de Borda** (`LoRa 915 MHz` + `MicroSD` + `RTC` + `OLED` + Sirene 120 dB) + **Receptor Sede** + **Nobreak 600 VA** + **2× DPS Classe II** + cabeamento blindado NBR 5410 | 2.374,00 | **3.198,00** | 4.317,00 |

> **Nota sobre frete e mão de obra:** comprando em lotes consolidados (2 a 3 fornecedores nacionais), o frete para Medianeira/Cascavel/Toledo (PR) acrescenta tipicamente **R$ 45 a R$ 120** (3–4% do Nível 3). Em implantação comercial via técnico eletricista local (1 a 2 diárias de instalação e passagem de eletrodutos), considerar adicional opcional de **R$ 500 a R$ 900** de mão de obra; em projeto acadêmico/cooperativo assistido, a montagem é conduzida pela própria equipe.

---

## 3. Detalhamento por Nível e Anatomia de Custos

### 3.1 Nível 1 — Bancada Didática TCA29 (**R$ 271,00** médio)

Destinado às práticas de laboratório e validação dos protocolos de calibração do **Ciclo 05**:
- **Microcontrolador e Sensores (R$ 160,00 — 59,0%):** `ESP32 DevKit v1` (R$ 45), `BME280` (R$ 35), `MQ-135` (R$ 18), `BH1750` (R$ 20), `DS18B20` 1 m (R$ 24) e `HC-SR04` (R$ 18).
- **Atuação PWM Didática (R$ 28,00 — 10,3%):** `IRLZ44N` + diodo Schottky `1N5822` (R$ 10) acionando microventilador `12 V` (R$ 18) para demonstração de modulação `LEDC 25 kHz`.
- **Prototipagem e Fontes (R$ 83,00 — 30,6%):** protoboard 830 pontos + jumpers + resistores de filme metálico 1% e capacitores (R$ 35) + fontes `5 V / 2 A` e `12 V / 1 A` (R$ 48).

### 3.2 Nível 2 — Nó Avícola Piloto de Campo (**R$ 575,00** médio)

Reproduz a arquitetura completa de um nó de campo pronto para operar em ambiente com poeira, umidade e amônia, em patamar de custo próximo ao protótipo *Avi-Sense* (USP/FZEA, 2024), porém acrescido de **isolamento galvânico `JD-VCC`**, **supressão EMI (Snubbers/MOV/TVS)**, **interface `PWM → 0–10 V`**, **sensor de fluxo `YF-S201`** e **invólucro IP65 com membrana ePTFE**:
- **Eletrônica de sensoriamento e controle:** R$ 214,00 (`ESP32`, `BME280`, `MQ-135`, `BH1750`, `DS18B20` 3 m, `YF-S201`, `OLED`).
- **Acionamento de campo (Relés 4ch + PWM/VFD):** R$ 76,00.
- **Confiabilidade rural (2 fontes isoladas, PCB/proteções, caixa IP65 + ePTFE + verniz e cabos blindados):** **R$ 285,00 (49,6% do nó)**.

### 3.3 Nível 3 — Galpão Comercial 100 m (**R$ 3.198,00** médio)

Segue integralmente a topologia do **Esquema 04** ([`circuitos/04-topologia-rede-rural-lora-espnow.svg`](../circuitos/04-topologia-rede-rural-lora-espnow.svg)), cobrindo o gradiente longitudinal completo do aviário (Entrada → Centro → Saída), o manejo (Silo/Água/Peso), a telemetria rural `LoRa 915 MHz` e a resiliência elétrica:

| Bloco Funcional do Nível 3 | Custo Médio (R$) | Participação (%) | Principais Itens |
| :--- | :---: | :---: | :--- |
| **1. Infraestrutura NBR 5410 & Contingência** | 746,00 | **23,3%** | Nobreak 600 VA (R$ 420), 2× DPS Classe II (R$ 76), cabo manga blindado 40 m + eletrodutos/fixação (R$ 250) |
| **2. Invólucros IP65, Fontes e Proteções EMI (4 Nós)** | 645,00 | **20,2%** | 4× caixas IP65 + PG9 + ePTFE + verniz (R$ 320), 4× kits PCB/PTC/TVS/Snubber (R$ 180), 5 fontes 5 V (R$ 145) |
| **3. Gateway de Borda + Ponte LoRa Sede** | 623,00 | **19,5%** | 2× ESP32 (R$ 90), 2× `LoRa SX1276 915 MHz` + antenas 5 dBi (R$ 210), MicroSD+RTC+OLED (R$ 98), Sirene 120 dB (R$ 50), Fonte DIN `MDR-20-5` + caixa (R$ 175) |
| **4. Nó 2 — Centro Crítico (Gases Seletivos)** | 478,00 | **14,9%** | ESP32 (R$ 45), kit `BME280`+`BH1750`+`DS18B20` (R$ 88), **`MQ-137`** $\text{NH}_3$ (R$ 150), **`MH-Z19B`** $\text{CO}_2$ NDIR (R$ 195) |
| **5. Nós 1 e 3 — Ambiência Entrada/Saída** | 302,00 | **9,4%** | 2× ESP32 (R$ 90), 2× `BME280` (R$ 76), 2× `MQ-135` (R$ 36), 2× `BH1750` (R$ 40), 2× `DS18B20` 3 m (R$ 60) |
| **6. Nó 4 — Silo, Hidrômetro e Balança** | 242,00 | **7,6%** | ESP32 (R$ 45), **`JSN-SR04T`** IP66 (R$ 72), `YF-S201` (R$ 35), `HX711` + célula 20 kg (R$ 42), 2× `DS18B20` (R$ 48) |
| **7. Estágio de Atuação & *Fail-Safe* (Nó 3)** | 162,00 | **5,1%** | Relé 4ch optoacoplado (R$ 32), conversor `PWM→0–10 V` (R$ 35), termostato bimetálico 38 °C + chaves `M/0/A` (R$ 95) |
| **TOTAL CAPEX NÍVEL 3 (MÉDIO)** | **3.198,00** | **100,0%** | **Faixa de mercado: R$ 2.374,00 (mín.) a R$ 4.317,00 (máx.)** |

```mermaid
xychart-beta
    title "Composição do CAPEX — AviSense-OestePR Nível 3 (Total: R$ 3.198,00)"
    x-axis ["Infra NBR5410", "IP65/EMI/Fontes", "Gateway LoRa", "Nó 2 (Gases)", "Nós 1 e 3", "Nó 4 (Manejo)", "Atuação/FailSafe"]
    y-axis "Custo Médio (R$)" 0 --> 800
    bar [746, 645, 623, 478, 302, 242, 162]
```

> **Achado de engenharia de custos:** **63,0% do investimento total do Nível 3** (R$ 2.014,00) concentra-se em **confiabilidade de campo** (infraestrutura NBR 5410, nobreak, DPS, caixas IP65, proteção EMI e comunicação rural LoRa), enquanto sensores e microcontroladores representam **37,0%** (R$ 1.184,00). Essa proporção evidencia por que soluções "ultra-baratas" sem engenharia de proteção falham rapidamente no ambiente corrosivo da avicultura industrial.

---

## 4. Custos Operacionais (OPEX) e Custo Total de Propriedade (TCO)

Um projeto de mestrado em instrumentação deve contabilizar a **deriva e a vida útil finita dos transdutores químicos**, evitando a ilusão de custo recorrente zero:

| Item de OPEX Anual (Nível 3) | Base de Cálculo | Custo Anual (R$) |
| :--- | :--- | :---: |
| **Energia elétrica (24/7)** | 4 nós (~8 W) + Gateway/sede (~7 W) + perdas nobreak (~10 W) = **$25\text{ W}$** → $219\text{ kWh/ano} \times R\$\,0{,}85/\text{kWh}$ (tarifa rural PR estimada) | **186,15** |
| **Reposição preventiva de sensores MOX** | Troca bienal (a cada 2 anos) de $2\times$ `MQ-135` (R$ 36) + $1\times$ `MQ-137` (R$ 150) por fadiga/envenenamento por $\text{NH}_3$ = $\frac{186}{2}$ | **93,00** |
| **Bateria selada do Nobreak (12 V / 7 Ah)** | Substituição preventiva a cada 3 anos ($\frac{R\$\,120}{3}$) | **40,00** |
| **Consumíveis de calibração e vedação** | Membranas ePTFE de reposição, sílica-gel, soluções salinas de referência UR, verniz/prensa-cabos | **120,00** |
| **Software / Nuvem IoT** | Stack aberta (MQTT local / ThingSpeak gratuito / GitHub Pages) | **0,00** |
| **TOTAL OPEX ANUAL (NÍVEL 3)** | **Custo de manutenção e operação para 6,28 lotes/ano** | **439,15 / ano** |

### Custo Total de Propriedade (TCO) por Ave Produzida
Adotando o galpão padrão paranaense da **Embrapa CIAS** ($19.500$ aves alojadas/lote $\times 6{,}28$ lotes/ano $= 122.460$ aves/ano; em 3 anos $= 367.380$ aves alojadas):
- **CAPEX diluído em 3 anos:** $\frac{R\$\,3.198,00}{367.380} = R\$\,0{,}0087/\text{ave}$
- **OPEX por ave:** $\frac{R\$\,439,15}{122.460} = R\$\,0{,}0036/\text{ave}$
- **TCO total (3 anos):** $\frac{R\$\,3.198,00 + 3 \times R\$\,439,15}{367.380} = \frac{R\$\,4.515,45}{367.380} \approx \mathbf{R\$\,0{,}0123/\text{ave}}$ (**1,23 centavo por frango produzido** — menos de $0{,}09\%$ do custo de produção de uma ave de $2{,}9\text{ kg}$).

---

## 5. Comparativo Técnico-Econômico com Controladores Comerciais no Brasil

Com base na pesquisa de mercado brasileiro (2025/2026), os controladores comerciais de aviários dividem-se em três faixas principais. A tabela abaixo compara escopo, conectividade e custo (considerando apenas o conjunto de controle/sensoriamento, sem painel de contatores de motores):

| Critério | **AviSense-OestePR Nível 3** *(Projeto Aberto)* | **Nacional Básico** *(ex.: Anacontrol X300 / Ageon)* | **Nacional Avançado Touch** *(ex.: Inobram / Anacontrol 10k)* | **Global Top-Tier *Dark House*** *(ex.: Big Dutchman ViperTouch / Plasson Platinum)* |
| :--- | :---: | :---: | :---: | :---: |
| **Faixa de Preço no Brasil (R$)** | **2.374 – 4.317** *(Médio: 3.198)* | 1.500 – 3.000 | 4.500 – 8.500 | 15.000 – 40.000+ *(sob consulta)* |
| **Economia do AviSense (CAPEX médio)** | *Referência* | −42% mais caro que básico | **−51% mais barato** *(vs. R$ 6.500)* | **−87% mais barato** *(vs. R$ 25.000)* |
| **Múltiplos pontos T / UR (gradiente)** | ✓ *(3 nós + 4× DS18B20)* | — *(1–2 sondas T)* | ✓ | ✓ |
| **Monitoramento de Gases ($\text{NH}_3$ + $\text{CO}_2$)** | ✓ *(`MQ-137` + `MH-Z19B`)* | — | — *(opcional caro)* | ✓ *(módulos adicionais)* |
| **Nível de Silo, Água e Balança** | ✓ *(Nó 4 integrado)* | — | — *(opcional)* | ✓ *(módulos adicionais)* |
| **Telemetria Rural LoRa + Dashboard Aberto** | ✓ *(sem mensalidade)* | — | — *(nuvem proprietária/paga)* | ✓ *(assinatura / licenciamento)* |
| **Código Aberto e Customização Acadêmica** | ✓ | — | — | — |
| **Certificação Industrial & Assistência 24h** | — *(protótipo de pesquisa)* | ✓ | ✓ | ✓ |
| **Homologação Direta por Integradoras** | — *(requer validação piloto)* | ✓ | ✓ | ✓ |

> **Leitura crítica (honestidade científica):** o **AviSense-OestePR** não pretende substituir de imediato um controlador *ViperTouch* ou *Inobram* em um galpão *Dark House* recém-financiado sob contrato rígido de assistência 24 h. Seu nicho de altíssimo impacto no Oeste do Paraná é duplo:
> 1. **Modernização (*retrofit*) de galpões convencionais e túneis mais antigos** (onde o produtor hoje só possui termostatos simples e não consegue investir R$ 15–30 mil em automação fechada);
> 2. **Camada complementar de auditoria e telemetria multiponto (gases, silo, água e balança)** operando em paralelo a controladores comerciais existentes que medem apenas temperatura.

---

## 6. Análise de Viabilidade Econômica e *Payback* (Modelo Paraná — Embrapa CIAS)

### 6.1 Parâmetros Reais de Referência (Avicultura de Corte — Paraná, 2026)

Os cálculos abaixo fundamentam-se nos coeficientes zootécnicos e econômicos oficiais publicados pela **Central de Inteligência de Aves e Suínos (CIAS / Embrapa)** para o Paraná (atualização de outubro/2026) e nos balanços de remuneração de cooperativas do Oeste do Paraná (**Copacol, C.Vale e Lar**):

| Parâmetro | Valor de Referência | Fonte Verificada |
| :--- | :---: | :--- |
| **Galpão padrão climatizado (PR)** | $1.500\text{ m}^2$ / **$19.500$ aves alojadas** ($13\text{ aves/m}^2$) | Embrapa CIAS (modelo PR) |
| **Duração do ciclo e giro anual** | $43\text{ dias}$ / **$6{,}28$ lotes por ano** | Embrapa CIAS (modelo PR) |
| **Peso médio de abate** | **$2{,}90\text{ kg/ave}$** | Embrapa CIAS (modelo PR) |
| **Mortalidade técnica de referência** | **$5{,}5\%$** ($18.428$ aves entregues/lote) | Embrapa CIAS (modelo PR) |
| **Conversão Alimentar (CA) padrão** | **$1{,}70\text{ kg ração / kg frango vivo}$** | Embrapa CIAS (modelo PR) |
| **Custo de produção do frango vivo (PR)** | **$R\$\,5{,}04/\text{kg}$** *(ração = $65{,}95\%$; pintinho = $16{,}93\%$)* | Embrapa CIAS — ICPFrango (out/2026) |
| **Custo implícito da ração** | $\frac{5{,}04 \times 0{,}6595}{1{,}70} \approx \mathbf{R\$\,1{,}955/\text{kg}}$ | Derivado da matriz Embrapa (out/2026) |
| **Valor de produção de 1 lote completo** | $18.428 \times 2{,}90 \times 5{,}04 \approx \mathbf{R\$\,269.344/\text{lote}}$ | Derivado da matriz Embrapa (out/2026) |
| **Remuneração do produtor integrado (Oeste PR)** | **$R\$\,1{,}65/\text{ave}$** *(base conservadora; excelência Copacol: $R\$\,2{,}08\text{–}2{,}54/\text{ave}$)* | Balanços Copacol / DERAL (2025/2026) |

### 6.2 Simulação de Sensibilidade Financeira (CAPEX Nível 3 = R$ 3.198,00 | OPEX = R$ 439,15/ano)

> **Aviso metodológico (transparência):** os ganhos zootécnicos abaixo (`−0,40` a `−0,70 p.p.` na mortalidade e `−0,02` na conversão alimentar) constituem **cenários simulados de sensibilidade** baseados na literatura de ambiência avícola (estresse térmico e qualidade do ar), pois não foram medidos em lote experimental real neste projeto. Considerou-se horizonte conservador de **3 anos** e **Taxa Mínima de Atratividade (TMA) de 12% a.a.**

| Cenário Simulado | Premissas de Ganho por Lote | Ganho Bruto / Lote (R$) | Fluxo Líquido Anual (R$)* | **Payback Simples** | **Payback Descontado (12%)** | **VPL — 3 Anos (R$)** | **TIR (% a.a.)** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **C1 — Conservador** *(Visão Produtor Integrado)* | Redução mortalidade `0,40 p.p.` (`78` aves × R$ 1,65) + bônus IEP `+R$ 0,02/ave` | 497,26 | **2.683,64** | **14,3 meses** *(7,5 lotes)* | **16,5 meses** | **+3.247,66** | **65,4%** |
| **C2 — Moderado** *(Visão Produtor Integrado)* | Redução mortalidade `0,70 p.p.` (`137` aves × R$ 1,65) + bônus IEP `+R$ 0,04/ave` | 962,35 | **5.604,38** | **6,8 meses** *(3,6 lotes)* | **7,7 meses** | **+10.262,77** | **165,9%** |
| **C3 — Cadeia Integrada** *(Visão Cooperativa)* | Redução mortalidade `0,50 p.p.` (`98` aves × R$ 10,50 custo acumulado) + melhoria CA `0,02` (`1.069 kg` ração × R$ 1,955/kg) | 3.113,54 | **19.113,88** | **2,0 meses** *(1,1 lote)* | **2,2 meses** | **+42.710,32** | **595,9%** |

*\*Fluxo Líquido Anual = $(\text{Ganho Bruto/Lote} \times 6{,}28) - \text{OPEX Anual (R\$ 439,15)}$.*

#### Cenário C4 — Proteção contra Evento Agudo (Onda de Calor ou Queda de Energia Rural)
No verão do Oeste do Paraná (clima Köppen *Cfa*, frequentes tardes de $35\text{–}39\,^\circ\text{C}$ com umidade elevada), uma falha não detectada em exaustor, bomba de nebulização ou queda de energia da rede rural em aves de $35\text{–}42$ dias pode provocar mortalidade aguda de $3\%$ a $10\%$ do lote em menos de 40 minutos:
- Evitar uma perda súbita moderada de apenas **$3\%$ do lote ($585$ aves)** representa:
  - **Para o produtor integrado:** economia imediata de **$R\$\,965,25$** (**30,2% do CAPEX** recuperado em uma única tarde, além de evitar a queda de faixa na tabela de IEP);
  - **Para a cooperativa / integradora:** economia imediata de **$R\$\,6.727,50$** (considerando R$ 11,50/ave de custo acumulado na 6ª semana), equivalente a **$2{,}10\times$ o custo total de implantação do sistema** em um único evento!

> **Conclusão econômica:** mesmo na perspectiva mais conservadora possível (apenas o repasse do produtor integrado no Cenário C1, já descontado o OPEX completo de energia e reposição de sensores), o projeto apresenta **VPL fortemente positivo (+R$ 3.247,66 em 3 anos)**, **TIR de 65,4% a.a.** e ***payback* próximo a 1 ano (~7,5 lotes)**. Sob a ótica de uma cooperativa do Oeste do Paraná (que arca com o custo da ração e dos pintinhos), o investimento de **R$ 3.198,00 por galpão** se paga em **pouco mais de 1 lote (~2 meses)**, justificando programas cooperativos de financiamento ou comodato de instrumentação IoT para seus integrados.

---

## 7. Guia Prático de Aquisição no Brasil e Prevenção de Armadilhas

Na compra dos componentes da BOM em lojas nacionais e marketplaces, cinco verificações evitam retrabalho e erros metrológicos graves:

| Componente | Armadilha Comum no Mercado Brasileiro | Como Verificar / Mitigar antes da Montagem |
| :--- | :--- | :--- |
| **`BME280` (GY-BME280)** | Vendedores anunciam **`BMP280`** (sem umidade!) como se fosse `BME280` por R$ 12–18. | Conferir encapsulamento metálico **quadrado** (o `BMP280` é retangular) e testar via I2C que `chip_id == 0x60` (`BMP280` retorna `0x58`). |
| **`MQ-135` / `MQ-137`** | Placas genéricas vêm com resistor SMD **`102` ($1\text{ k}\Omega$)**, achatando a sensibilidade entre 5 e 50 ppm de $\text{NH}_3$. | Comprar pacote de resistores filme metálico 1% (`20 kΩ` / `47 kΩ`) e substituir $R_L$ antes do *burn-in* de 48 h. |
| **`LoRa SX1276 / RFM95`** | Comprar módulos na faixa europeia **`433 MHz` ou `868 MHz`** em vez de **`915 MHz` (`AU915`)**. | Exigir descrição explícita **`915 MHz`** (faixa legal ISM Brasil — ANATEL Res. 680/2017) e nunca ligar o transmissor sem a antena SMA rosqueada (queima o PA). |
| **Módulo Relé 4 Canais** | Placas sem pino `JD-VCC` removível ou com relés falsificados de baixa isolação. | Exigir foto da placa mostrando o **jumper `JD-VCC / VCC`** e os 4 optoacopladores **`PC817`**. |
| **Fontes `5 V` Chaveadas** | Fontes "carregador de celular" genéricas com *ripple* $> 200\text{ mV}$ causam ruído no ADC do `MQ-135` e resets do `ESP32`. | Usar fontes de qualidade comprovada (e **Mean Well `MDR-20-5`** no Gateway DIN) + filtragem local (`470 µF` + `100 nF`) conforme Ciclo 03. |

---

## 8. Fontes Consultadas neste Módulo

- **Embrapa Suínos e Aves (CIAS).** *Custos de Produção de Frango de Corte (ICPFrango) — Estado de Referência: Paraná*, coeficientes técnicos do sistema integrado climatizado e atualizações de 2026 (outubro/2026: R$ 5,04/kg, ração 65,95%, pintinho 16,93%).
- **DERAL / SEAB-PR & Cooperativas do Oeste do Paraná (Copacol, C.Vale, Lar).** Relatórios de conjuntura avícola e resultados de remuneração por ave/sobras aos produtores integrados (2025/2026).
- **Fornecedores Nacionais Pesquisados (2025/2026):** RoboCore, MakerHero (FilipeFlop), Usinainfo, Eletrogate, Proesi, Mamute Eletrônica, SmartKits, Casa da Robótica, Cirilo Cabos, Loja Clamper, Equitronic, Intelbras e Mercado Livre/Shopee Brasil.
- **Mercado de Controladores Avícolas no Brasil:** levantamentos públicos de faixas de referência (Anacontrol X300 / 10k Touch, Ageon, Inobram, Big Dutchman Brasil e Plasson Brasil).
