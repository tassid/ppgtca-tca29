# 12 — Simulação Dinâmica de Lote Completo (42 Dias): AC vs. ANC no Oeste do Paraná

> **Módulo:** Ciclo 12/15 (Fase 2 — Modelagem Dinâmica, Ambiência e Eficiência Energético-Hídrica)  
> **Disciplina:** TCA29 – Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental (PPGTCA / UTFPR Medianeira)  
> **Artefatos associados:** [`simulacao/simular_lote_42dias.py`](../simulacao/simular_lote_42dias.py) • [`simulacao/resultados_lote_42d_exemplo.csv`](../simulacao/resultados_lote_42d_exemplo.csv) • [`simulacao/resumo_simulacao_exemplo.json`](../simulacao/resumo_simulacao_exemplo.json) • [`simulacao/graficos/comparativo-ac-vs-anc-42d.svg`](../simulacao/graficos/comparativo-ac-vs-anc-42d.svg)

---

## 1. Motivação, Objetivo e Transparência Metodológica

Nos ciclos anteriores, o projeto **AviSense-OestePR** estabeleceu o catálogo de sensores (Ciclo 02), os esquemas elétricos com modulação `PWM 25 kHz → 0–10 V` (Ciclo 03), a viabilidade econômica (Ciclo 04), a calibração/compensação $T$/$UR$ e o protocolo experimental **AC vs. ANC** (Ciclo 05), o estudo climático *Köppen Cfa* do Oeste do Paraná (Ciclo 06), o firmware de controle em malha fechada (Ciclo 07) e o classificador TinyML MLP 4–8–3 (Ciclo 11).

Antes da implantação física dos pilotos pareados na **Onda 1 (Medianeira/Matelândia)**, impõe-se uma questão central de engenharia: **qual o desempenho esperado dessa malha de controle ao longo de um lote inteiro de 42 dias ($1.008\text{ horas}$), enfrentando simultaneamente o crescimento da biomassa (de $45\text{ g}$ para $\approx 2{,}86\text{ kg/ave}$), a queda de $11{,}5\,^\circ\text{C}$ nos *set-points* zootécnicos, ondas de calor úmidas de verão e incursões da Massa Polar Atlântica no inverno?**

Inspirado no delineamento comparativo **Ambiente Controlado (AC) vs. Ambiente Não Controlado (ANC)** adotado em **Trujillo (USP/FZEA, 2024 — *Avi-Sense ViewFarm*)** e no controle de ventilação mínima por gases de **Timbola (UTFPR, 2026)** e **Campos Junior (UNESP/FCA, 2021)**, este módulo implementa e executa localmente um **simulador físico-zootécnico de parâmetros concentrados (*lumped-parameter*)** 100% em Python padrão (`stdlib` apenas, `SEED = 20260512`).

> **Aviso explícito de transparência científica:** todos os registros em [`resultados_lote_42d_exemplo.csv`](../simulacao/resultados_lote_42d_exemplo.csv) (`origem_dados = SIMULADO_EXEMPLO_42D_OESTE_PR`), as métricas em [`resumo_simulacao_exemplo.json`](../simulacao/resumo_simulacao_exemplo.json) e o gráfico [`comparativo-ac-vs-anc-42d.svg`](../simulacao/graficos/comparativo-ac-vs-anc-42d.svg) são **dados simulados de exemplo**. Eles validam o comportamento dinâmico do algoritmo, quantificam ordens de grandeza e expõem *trade-offs* termodinâmicos reais do Oeste do Paraná, mas **não substituem a coleta experimental em aviários reais**.

---

## 2. Formulação do Modelo Físico-Zootécnico (Parâmetros Concentrados)

O galpão simulado segue rigorosamente as especificações do **Nível 3** (Ciclos 03, 04 e 14): **100 m × 12 m × 3,0 m** ($A_p = 1.200\text{ m}^2$, $V_{\text{ar}} = 3.600\text{ m}^3$), alojando **$15.600\text{ aves}$** ($13\text{ aves/m}^2$, densidade padrão do modelo Paraná da Embrapa CIAS) sobre **cama reutilizada** (prática predominante na integração do Oeste PR) à pressão atmosférica local de Medianeira ($402\text{ m} \implies P_{\text{atm}} = 96{,}6\text{ kPa}$).

```mermaid
flowchart LR
    CLIMA["Forçante Climática Köppen Cfa<br/>(T_ext, UR_ext, Rad. Solar — 1.008 h)"] --> BAL
    AVES["Biomassa 15.600 Aves (Gompertz)<br/>+ Cama Reutilizada<br/>(Calor Sensível/Latente, CO2, NH3)"] --> BAL
    BAL["Balanços Acoplados (dt = 5 min)<br/>Energia Térmica | Vapor (W → UR)<br/>Massa de CO2 | Massa de NH3"] --> CTRL
    CTRL{"Comparação Pareada<br/>AC vs. ANC"}
    CTRL --> AC["AC — AviSense-OestePR<br/>Set-points Sem. 1–6 | PWM/VFD<br/>Vent. Mín. NH3/CO2 | Neb. UR < 79%"]
    CTRL --> ANC["ANC — Manejo Manual<br/>Termostato ON/OFF | Sem Gases<br/>Neb. Contínua | Atraso Noturno"]
    AC --> BAL
    ANC --> BAL
```

### 2.1 Equações Governantes (Integrador Temporal com $\Delta t = 300\text{ s}$)

A cada hora do ciclo de 42 dias ($1.008\text{ h}$), o simulador executa **12 sub-passos de 5 minutos ($12.096$ iterações/lote)** para resolver quatro balanços acoplados:

1. **Crescimento corporal e carga metabólica (curva de Gompertz + relações alométricas CIGR):**
   $$m(d) = 4{,}85\,\exp\!\left(-4{,}68\,e^{-0{,}0445\,d}\right) \quad [\text{kg/ave}], \qquad \Phi_{\text{tot}}(d) = N_{\text{aves}} \cdot 10{,}62\,m(d)^{0{,}75} \quad [\text{W}]$$
   A partição entre calor sensível ($\Phi_{\text{sens}}$) e latente ($\Phi_{\text{lat}}$) desloca-se dinamicamente com a temperatura interna $T_{\text{int}}$ (à medida que $T_{\text{int}}$ sobe, as aves dissipam fração maior por ofegação evaporativa). A produção de $\text{CO}_2$ acompanha a taxa metabólica ($\approx 0{,}185\text{ L}_{\text{CO}_2}/(\text{h}\cdot\text{W})$), enquanto a emissão de $\text{NH}_3$ da cama reutilizada varia com a idade do lote, exponencialmente com $T_{\text{int}}$ e linearmente acima de $58\%\,UR$ (com penalidade de $+28\%$ quando há nebulização contínua com $UR > 80\%$, representando encharcamento superficial da cama).

2. **Balanço térmico sensível:**
   $$C_{\text{ef}}\frac{dT_{\text{int}}}{dt} = \Phi_{\text{sens}} + \Phi_{\text{solar}} + \Phi_{\text{aquec}} + UA\,(T_{\text{ext}} - T_{\text{int}}) + \dot{m}_{\text{ar}} c_p\,(T_{\text{ext}} - T_{\text{int}}) - \Phi_{\text{evap}}$$
   onde $C_{\text{ef}} = 2{,}85 \times 10^7\text{ J/K}$ representa a inércia térmica efetiva (massa de ar, cama e envoltória), $UA = 2.300\text{ W/K}$, e o resfriamento evaporativo $\Phi_{\text{evap}}$ respeita o limite psicrométrico imposto pela **temperatura de bulbo úmido** $T_{\text{bu}}$ (estimada pela formulação de Stull, 2011).

3. **Balanço psicrométrico de vapor ($W \to UR$) e de gases ($\text{CO}_2$ e $\text{NH}_3$):**
   Integrados por solução analítica de mistura exponencial por sub-passo ($f_{\text{mix}} = 1 - e^{-\dot{V}_{\text{ar}}\Delta t / V_{\text{ar}}}$), garantindo estabilidade numérica mesmo em altas taxas de renovação ($\sim 89\text{ renovações/h}$ com 8 exaustores de $50''$, vazão máxima de $320.000\text{ m}^3/\text{h}$):
   $$C_{g}(t+\Delta t) = C_g(t) + f_{\text{mix}}\!\left[\left(C_{g,\text{ext}} + \frac{\dot{V}_g}{\dot{V}_{\text{ar}}}\cdot 10^6\right) - C_g(t)\right], \quad g \in \{\text{CO}_2,\,\text{NH}_3\}$$
   A umidade relativa $UR$ é atualizada via equação de Magnus-Tetens, e o **Índice de Temperatura e Umidade (ITU)** segue exatamente a fórmula de **Thom (1959)** adotada nos Ciclos 05, 07, 08 e 11:
   $$\text{ITU} = 0{,}8\,T_{\text{int}} + \frac{UR_{\text{int}}}{100}\,(T_{\text{int}} - 14{,}4) + 46{,}4$$

4. **Lei de afinidade elétrica em ventiladores (PWM/VFD escalonado vs. ON/OFF):**
   A bateria de 8 exaustores axiais ($8 \times 1{,}10\text{ kW} = 8{,}80\text{ kW}$ nominais) é acionada de duas formas:
   - **AC (AviSense-OestePR — PWM/VFD escalonado):** para $u \le 0{,}25$ (ventilação mínima de inverno e madrugadas), opera apenas o Banco 1 ($2\text{ exaustores} = 2{,}2\text{ kW}$) modulado por inversor, mantendo os demais 6 motores desligados (zero perda em vazio); para $u > 0{,}25$, os 8 exaustores operam em paralelo sob controle de velocidade com expoente real $2{,}75$ (incorporando perdas do inversor e motor abaixo do cubo ideal $u^3$):
     $$P_{\text{AC}}(u) = \begin{cases} 2{,}20\,[0{,}05 + 0{,}95\,(u/0{,}25)^{2{,}75}], & 0 < u \le 0{,}25 \\ 8{,}80\,[0{,}04 + 0{,}96\,u^{2{,}75}], & u > 0{,}25 \end{cases}$$
   - **ANC (Manejo convencional por estágios ON/OFF):** bancos discretos ($0\%, 25\%, 50\%, 75\%, 100\%$) a rotação nominal, com consumo linear $P_{\text{ANC}}(u) = 8{,}80 \cdot u_{\text{estágio}}$.
   - Além do comparativo direto **AC vs. ANC**, o script calcula o **contrafactual `AC mesma vazão em ON/OFF`** ($P_{\text{ON/OFF}} = 8{,}80 \cdot u_{\text{AC}}$), isolando matematicamente o ganho puro da modulação `PWM 25 kHz → 0–10 V`.

### 2.2 Parametrização Climática (*Köppen Cfa* — Oeste PR) e Diferenças AC vs. ANC

Ambos os tratamentos recebem **exatamente a mesma série climática horária externa** em cada estação (delineamento pareado idêntico ao Ciclo 05):

| Cenário Climático (*Cfa* Medianeira, 402 m) | Faixa de $T_{\text{ext}}$ Simulada | $T_{\text{ext}}$ Média / $UR_{\text{ext}}$ Média | Eventos Extremos Injetados |
| :--- | :---: | :---: | :--- |
| **Verão Oeste PR** (`verao`) | $16{,}55\,^\circ\text{C} \text{ a } 37{,}15\,^\circ\text{C}$ | $25{,}37\,^\circ\text{C}$ / $70{,}08\%$ | 2 ondas de calor (Dias 18–21 e Dias 34–38 com $UR$ elevada) |
| **Inverno Oeste PR** (`inverno`) | $3{,}10\,^\circ\text{C} \text{ a } 23{,}66\,^\circ\text{C}$ | $14{,}46\,^\circ\text{C}$ / $75{,}41\%$ | 2 incursões de Massa Polar Atlântica — mPa (Dias 4–7 na 1ª sem. e Dias 24–27 na 4ª sem.) |

| Dimensão Operacional | **AC — AviSense-OestePR** (`config_setpoints.h`) | **ANC — Manejo Convencional / Manual** |
| :--- | :--- | :--- |
| **Curva de *set-points*** | 6 semanas ($32{,}0 \to 20{,}5\,^\circ\text{C}$), atualização automática contínua | Termostato mecânico com banda morta larga ($\sim 2{,}2\,^\circ\text{C}$) e folga noturna ($+1{,}5\,^\circ\text{C}$) |
| **Ventilação mínima / gases** | Cronograma semanal + reforço proporcional por $\text{NH}_3$ (`MQ-137`) e $\text{CO}_2$ (`MH-Z19B`) | **Ausente** — cortinas fechadas no inverno para poupar lenha ($\sim 2{,}0\text{–}3{,}2\text{ renov./h}$) |
| **Exaustão** | Gradual contínua via `PWM → 0–10 V` (VFD escalonado) + reforço por ITU | Estágios discretos ON/OFF ($25/50/75/100\%$) a $100\%$ de rotação |
| **Nebulização ($600\text{ L/h}$ nom.)** | Somente semanas 3–6, **pulsada** (`20s/40s` ou `35s/25s`), **bloqueada se $UR \ge 79\%$** ou se ar externo já estiver mais frio que $T_{\text{alvo}}$ | Contínua ($100\%$) por termostato simples, **sem trava de $UR$** e sem checar $T_{\text{ext}}$ |

---

## 3. Resultados Consolidados da Simulação (42 Dias — Verão e Inverno)

![Comparativo Dinâmico de Lote Completo 42 Dias — AC vs. ANC](../simulacao/graficos/comparativo-ac-vs-anc-42d.svg)

### 3.1 Tabela Comparativa Global (1.008 Horas por Lote | Tarifa Rural PR = R$ 0,85/kWh)

| Indicador (Lote de 42 Dias = 1.008 h) | **Verão AC** | **Verão ANC** | **Diferença (Verão)** | **Inverno AC** | **Inverno ANC** | **Diferença (Inverno)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tempo em conforto térmico ($T_{\min}\text{–}T_{\max}$)** | **57,74%** *(582 h)* | 33,33% *(336 h)* | **+24,41 p.p.** | **97,92%** *(987 h)* | 68,55% *(691 h)* | **+29,37 p.p.** |
| **Horas fora da termoneutralidade** | **426 h** | 672 h | **−246 h (−36,6%)** | **21 h** | 317 h | **−296 h (−93,4%)** |
| **Erro médio absoluto $\lvert T_{\text{int}} - T_{\text{alvo}}\rvert$** | **2,81 °C** | 3,45 °C | **−0,64 °C** | **0,64 °C** | 1,54 °C | **−0,90 °C** |
| **Horas em ITU crítico ($\ge \text{ITU}_{\text{crit}}$)** | **253 h** *(pico 89,2)* | 345 h *(pico 89,6)* | **−92 h (−26,7%)** | **0 h** *(pico 78,5)* | 29 h *(pico 80,2)* | **−29 h (−100%)** |
| **Horas com $\text{NH}_3 \ge 20\text{ ppm}$ (pico)** | **0 h** *(14,8 ppm)* | 42 h *(38,5 ppm)* | **−42 h (−100%)** | **0 h** *(14,1 ppm)* | 175 h *(59,2 ppm)* | **−175 h (−100%)** |
| **Horas com $\text{CO}_2 \ge 3.000\text{ ppm}$ (pico)** | **0 h** *(1.765 ppm)* | 3 h *(3.187 ppm)* | **−3 h (−100%)** | **0 h** *(2.296 ppm)* | 154 h *(5.334 ppm)* | **−154 h (−100%)** |
| **Energia de ventilação (kWh)** | **3.064,8** | 3.012,7 | +52,1 kWh *(+1,7%)* | **440,1** | 578,4 | **−138,3 kWh (−23,9%)** |
| *Contrafactual: mesma vazão AC em ON/OFF* | *4.218,1 kWh* | — | **PWM poupa −27,3%** *(R$ 980,31)* | *1.099,0 kWh* | — | **PWM poupa −60,0%** *(R$ 560,06)* |
| **Energia elétrica total (vent. + bomba + aux.)** | **3.391,8 kWh** *(R$ 2.883,02)* | 3.599,4 kWh *(R$ 3.059,48)* | **−207,6 kWh (−5,8% / R$ 176,46)** | **810,1 kWh** *(R$ 688,63)* | 808,4 kWh *(R$ 687,18)* | +1,7 kWh *(+0,2% / −R$ 1,45)* |
| **Água de nebulização ($\text{m}^3$ / lote)** | **104,34 m³** | 297,90 m³ | **−193,56 m³ (−65,0%)** | **10,97 m³** | 56,35 m³ | **−45,38 m³ (−80,5%)** |
| **Demanda térmica de aquecimento (fornalha)** | 18.389 kWh$_{\text{th}}$ | 7.090 kWh$_{\text{th}}$ | +11.299 kWh$_{\text{th}}$ *(vide Seção 4.3)* | 42.399 kWh$_{\text{th}}$ | 22.176 kWh$_{\text{th}}$ | +20.223 kWh$_{\text{th}}$ *(vide Seção 4.3)* |

### 3.2 Evolução por Semana de Vida (Semanas 1 a 6)

#### Cenário Verão (*Köppen Cfa* — Ondas de Calor nas Semanas 3 e 5–6)

| Semana | $T_{\text{alvo}}$ ($^\circ\text{C}$) | Conforto $T$ AC vs. ANC | ITU Crítico AC vs. ANC | Pico $\text{NH}_3$ AC vs. ANC (ppm) | Vent. AC (PWM) vs. AC (ON/OFF) vs. ANC (kWh) | Água Neb. AC vs. ANC ($\text{m}^3$) |
| :-: | :-: | :---: | :---: | :---: | :---: | :---: |
| **1ª** | 32,0 | **99,4%** vs. 76,2% | 0 h vs. 0 h | 12,9 vs. 13,0 | **33,6** vs. 81,3 vs. 21,3 | 0,00 vs. 0,00 |
| **2ª** | 29,0 | **93,5%** vs. 57,7% | 0 h vs. 0 h | 12,3 vs. 17,5 | **125,5** vs. 256,5 vs. 146,3 | 0,00 vs. 0,00 |
| **3ª** | 26,5 | **79,2%** vs. 43,5% | **8 h** vs. 44 h | **14,8** vs. 35,1 | **301,7** vs. 589,4 vs. 229,0 | **15,15** vs. 34,75 |
| **4ª** | 24,0 | **54,8%** vs. 19,0% | **35 h** vs. 77 h | **5,7** vs. 38,5 | **470,0** vs. 787,9 vs. 457,1 | **25,66** vs. 69,60 |
| **5ª** | 22,0 | **17,9%** vs. 3,6% | **106 h** vs. 115 h | **2,8** vs. 5,9 | **1.026,5** vs. 1.227,9 vs. 1.013,3 | **31,95** vs. 92,75 |
| **6ª** | 20,5 | **1,8%** vs. 0,0% | **104 h** vs. 109 h | **2,5** vs. 6,2 | **1.107,6** vs. 1.275,1 vs. 1.145,8 | **31,57** vs. 100,80 |

#### Cenário Inverno (*Köppen Cfa* — Incursões da Massa Polar Atlântica nas Semanas 1 e 4)

| Semana | $T_{\text{alvo}}$ ($^\circ\text{C}$) | Conforto $T$ AC vs. ANC | Pico $\text{NH}_3$ AC vs. ANC (ppm) | Pico $\text{CO}_2$ AC vs. ANC (ppm) | Vent. AC (PWM) vs. AC (ON/OFF) vs. ANC (kWh) | Água Neb. AC vs. ANC ($\text{m}^3$) |
| :-: | :-: | :---: | :---: | :---: | :---: | :---: |
| **1ª** | 32,0 | **99,4%** vs. 82,1% | **13,0** vs. 19,3 | **1.047** vs. 1.438 | **22,4** vs. 57,9 vs. 2,6 | 0,00 vs. 0,00 |
| **2ª** | 29,0 | **99,4%** vs. 77,4% | **13,0** vs. 22,9 | **1.616** vs. 2.447 | **31,2** vs. 76,9 vs. 4,4 | 0,00 vs. 0,00 |
| **3ª** | 26,5 | **96,4%** vs. 78,0% | **14,1** vs. 38,0 | **2.028** vs. 3.778 | **44,6** vs. 110,7 vs. 31,0 | **0,00** vs. 0,05 |
| **4ª** | 24,0 | **99,4%** vs. 83,3% | **12,4** vs. 58,3 | **2.296** vs. 5.203 | **62,5** vs. 145,5 vs. 69,3 | **0,00** vs. 4,00 |
| **5ª** | 22,0 | **99,4%** vs. 45,8% | **9,3** vs. 59,2 | **1.993** vs. 5.334 | **130,4** vs. 340,3 vs. 226,2 | **7,57** vs. 25,85 |
| **6ª** | 20,5 | **93,5%** vs. 44,6% | **8,1** vs. 20,0 | **2.121** vs. 3.561 | **149,0** vs. 367,7 vs. 244,9 | **3,40** vs. 26,45 |

### 3.3 Validação Estatística Pareada Diária ($n = 42$ Pares de Dias — Protocolo Ciclo 05)

Aplicando o teste $t$ de Student pareado bilateral sobre os 42 dias de cada lote (conforme delineado na Seção 5.2 de [`docs/05-metodologia-calibracao-validacao.md`](05-metodologia-calibracao-validacao.md)):

| Variável Diária ($n = 42$ dias) | Estação | Média AC | Média ANC | Diferença (AC − ANC) | Estatística $t$ | $p$-valor bilateral |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Horas/dia em conforto térmico** | Verão | **13,86 h/d** | 8,00 h/d | **+5,86 h/d** | $+10{,}41$ | $< 10^{-11}$ *(altamente signif.)* |
| **Horas/dia em conforto térmico** | Inverno | **23,50 h/d** | 16,45 h/d | **+7,05 h/d** | $+10{,}41$ | $< 10^{-11}$ *(altamente signif.)* |
| **Pico diário de $\text{NH}_3$ (ppm)** | Verão | **6,94 ppm** | 15,04 ppm | **−8,10 ppm** | $-5{,}02$ | $1{,}07 \times 10^{-5}$ |
| **Pico diário de $\text{NH}_3$ (ppm)** | Inverno | **10,61 ppm** | 27,10 ppm | **−16,49 ppm** | $-8{,}88$ | $4{,}29 \times 10^{-11}$ |
| **Pico diário de $\text{CO}_2$ (ppm)** | Inverno | **1.661 ppm** | 2.979 ppm | **−1.318 ppm** | $-10{,}43$ | $< 10^{-11}$ |
| **Energia de vent. PWM vs. ON/OFF (mesma vazão AC)** | Verão | **72,97 kWh/d** | 100,43 kWh/d* | **−27,46 kWh/d** | $-11{,}35$ | $< 10^{-11}$ |
| **Energia de vent. PWM vs. ON/OFF (mesma vazão AC)** | Inverno | **10,48 kWh/d** | 26,17 kWh/d* | **−15,69 kWh/d** | $-9{,}15$ | $1{,}88 \times 10^{-11}$ |
| **Energia de vent. AC vs. ANC (kWh/d)** | Inverno | **10,48 kWh/d** | 13,77 kWh/d | **−3,29 kWh/d** | $-2{,}76$ | $0{,}0086$ |
| **Energia de vent. AC vs. ANC (kWh/d)** | Verão | 72,97 kWh/d | 71,73 kWh/d | $+1{,}24\text{ kWh/d}$ | $+1{,}05$ | $0{,}3007$ *(n.s.)* |

*\*Na comparação PWM vs. ON/OFF de mesma vazão, a coluna "Média ANC" corresponde ao contrafactual do próprio perfil de vazão AC acionado por estágios ON/OFF sem inversor VFD.*

---

## 4. Discussão Técnica, Achados de Engenharia e *Trade-offs* Reais

### 4.1 Por que o Inverno Evidencia o Maior Valor dos Sensores de Gases (`MQ-137` + `MH-Z19B`)
Os resultados da simulação de inverno reproduzem fielmente a patologia mais documentada na avicultura do Sul do Brasil (e investigada em **Timbola, UTFPR 2026** e **Campos Junior, UNESP 2021**):
- No **ANC**, para reter calor nas semanas 2 a 5 sob temperaturas externas de $3\text{–}15\,^\circ\text{C}$, o galpão permanece fechado, elevando $\text{NH}_3$ por **175 horas acima de $20\text{ ppm}$** (pico de **$59{,}2\text{ ppm}$** nas semanas 4–5) e $\text{CO}_2$ por **154 horas acima de $3.000\text{ ppm}$** (pico de **$5.334\text{ ppm}$**). Essa exposição prolongada lesiona os cílios traqueais, favorece *Escherichia coli*, ascite e piora a conversão alimentar.
- No **AC**, a **ventilação mínima por demanda de gases** elimina **100% dos episódios críticos** ($0\text{ h}$ acima de $20\text{ ppm}$ de $\text{NH}_3$ e $0\text{ h}$ acima de $3.000\text{ ppm}$ de $\text{CO}_2$), mantendo **$97{,}92\%$** do lote dentro da termoneutralidade com apenas **$440{,}1\text{ kWh}$** de ventilação elétrica (**−23,9%** frente ao ANC!).

### 4.2 O Limite Termodinâmico do Verão Úmido *Köppen Cfa* (Semanas 5 e 6)
Um resultado de grande honestidade científica aparece nas **semanas 5 e 6 do Verão**: mesmo no **AC**, o tempo dentro da faixa estrita de temperatura de bulbo seco ($19{,}0\text{–}23{,}0\,^\circ\text{C}$ na 6ª semana) cai para **$1{,}8\%$** (com $253\text{ h}$ totais em ITU crítico, ainda **−92 h** menor que o ANC).
- **Causa física real:** na 6ª semana no Oeste do Paraná (média externa de $25{,}4\,^\circ\text{C}$ e ondas de calor até $37{,}15\,^\circ\text{C}$ com $UR$ média de $70\%$), a **temperatura de bulbo úmido externa** permanece acima de $22\text{–}26\,^\circ\text{C}$ na maior parte do dia — o que impede fisicamente que qualquer resfriamento evaporativo atinja $20{,}5\,^\circ\text{C}$ sem refrigeração mecânica por compressor (inviável em aviários).
- **Como galpões reais compensam esse limite:** utilizando **alta velocidade do ar ($2{,}5\text{–}3{,}0\text{ m/s}$ em túnel)** para gerar **resfriamento convectivo (*wind-chill*)** de $4\text{–}6\,^\circ\text{C}$ na sensação térmica percebida pelas aves — efeito que o termômetro de bulbo seco e o ITU clássico de Thom (1959) não capturam integralmente (limitação documentada na Seção 5).
- Ainda assim, o AC entrega **+24,41 p.p.** de conforto térmico no verão, **−65,0% de água de nebulização** ($104{,}3\text{ m}^3$ vs. $297{,}9\text{ m}^3$ — evitando o encharcamento de cama que disparou $\text{NH}_3$ para $38{,}5\text{ ppm}$ nas semanas 3–4 do ANC!) e **−5,8% de energia elétrica total** ($3.391{,}8$ vs. $3.599{,}4\text{ kWh}$).

### 4.3 *Trade-off* Realista: Ventilação Mínima vs. Consumo Térmico de Aquecimento (Lenha/Biomassa)
A tabela global expõe um **trade-off termodinâmico autêntico** frequentemente omitido em trabalhos simplistas:
- No inverno, o AC apresenta demanda térmica de aquecimento superior ao ANC ($42.399\text{ kWh}_{\text{th}}$ vs. $22.176\text{ kWh}_{\text{th}}$) — e nas madrugadas da 1ª–2ª semana do verão ($18.389$ vs. $7.090\text{ kWh}_{\text{th}}$) — por dois motivos legítimos: **(1)** o AC realmente mantém $T_{\text{int}} \ge T_{\min}$ em $99{,}4\%$ da 1ª–2ª semana (enquanto o ANC deixa os pintinhos passarem frio noturno com mínimas de $24{,}99\,^\circ\text{C}$ na 2ª semana!) e **(2)** renovar ar frio para remover $\text{NH}_3$ e $\text{CO}_2$ exige aquecer o ar externo admitido.
- **Implicação de projeto:** em campo no Oeste PR, esse custo adicional de lenha/pellets é amplamente compensado pela redução de mortalidade precoce, refugagem e doenças respiratórias, e pode ser ainda mais otimizado acoplando o **trocador de calor ar-ar** ou ajustando o algoritmo de **ventilação mínima pulsada fina** com base na biomassa real pesada pelo `HX711`.

### 4.4 Impacto Econômico da Lei de Afinidade (PWM/VFD) Conectado ao Ciclo 04
Projetando os resultados simulados para o giro anual de referência da **Embrapa CIAS PR** ($6{,}28\text{ lotes/ano} \approx 3{,}14\text{ lotes de perfil Verão} + 3{,}14\text{ lotes de perfil Inverno}$):
- **Economia elétrica direta AC vs. ANC:** **$R\$\,549{,}53/\text{ano}$** ($3{,}14 \times R\$\,176{,}46 - 3{,}14 \times R\$\,1{,}45$) — valor que, isoladamente, **já cobre 125% do OPEX anual completo** do AviSense-OestePR Nível 3 (`R$ 439,15/ano`, Ciclo 04), antes mesmo de contabilizar qualquer ganho de mortalidade, IEP ou conversão alimentar!
- **Economia pura do conversor `PWM 25 kHz → 0–10 V` (VFD escalonado vs. mesma vazão em ON/OFF):** **−27,3% no verão** ($1.153{,}3\text{ kWh}$ / $R\$\,980{,}31$/lote) e **−60,0% no inverno** ($658{,}9\text{ kWh}$ / $R\$\,560{,}06$/lote), totalizando **$R\$\,4.836{,}76/\text{ano}$** em energia elétrica poupada frente a um controlador automático sem inversor de frequência. Isso justifica com folga a adoção do módulo `PWM → 0–10 V` (R$ 35 na BOM do Ciclo 04) em galpões já equipados com VFD ou em *retrofits* futuros.
- **Economia hídrica:** **$193{,}6\text{ m}^3/\text{lote}$ no verão** e **$45{,}4\text{ m}^3/\text{lote}$ no inverno** ($\approx \mathbf{750\text{ m}^3/\text{ano}}$ poupados), reduzindo bombeamento de poço artesiano e preservando a qualidade física da cama (menor incidência de pododermatite — fator chave de bonificação nas cooperativas do Oeste PR).

---

## 5. Limitações do Modelo e Próximos Passos para Validação Física

1. **Modelo de parâmetros concentrados (*0D / well-mixed*):** assume temperatura, umidade e gases homogêneos em todo o volume de $3.600\text{ m}^3$, desprezando o **gradiente longitudinal de $3\text{–}6\,^\circ\text{C}$** e o acúmulo preferencial de $\text{NH}_3$ no terço final de exaustão (motivo exato pelo qual o Nível 3 utiliza 3 nós distribuídos ao longo dos 100 m, detalhados na planta baixa do Ciclo 14).
2. **Ausência de índice *wind-chill* (velocidade do ar) no ITU:** o ITU de Thom (1959) considera apenas $T$ e $UR$; na 5ª–6ª semana de verão, índices como o **ITGU** (Globo Negro — viável via `DS18B20` em globo preto) ou o **Índice de Entalpia / Temperatura Efetiva com Velocidade do Ar** refletem melhor o conforto térmico real em ventilação túnel.
3. **Ausência de modelo zootécnico acoplado de mortalidade/CA:** o simulador não prevê diretamente mortalidade ou conversão alimentar (o que exigiria curvas epidemiológicas calibradas em campo), restringindo-se a variáveis físico-ambientais e energéticas auditáveis.
4. **Série climática sintética:** embora calibrada às normais *Cfa* de Medianeira (IDR-Paraná/INMET), recomenda-se em trabalhos futuros alimentar `simular_lote_42dias.py` com séries horárias reais de estações INMET/SIMEPAR (ex.: Foz do Iguaçu, Cascavel, Marechal Cândido Rondon e Palotina).
5. **Reprodutibilidade:** qualquer aluno ou pesquisador pode reexecutar integralmente a simulação e regenerar CSV, JSON e gráfico SVG sem bibliotecas externas:
   ```bash
   python simulacao/simular_lote_42dias.py
   ```

---

## 6. Referências Utilizadas neste Módulo

1. **Trujillo, P. A. R. (2024).** *Avi-Sense ViewFarm: automação dos parâmetros ambientais de um aviário de galinhas de postura.* Dissertação (Mestrado), USP/FZEA — delineamento comparativo AC vs. ANC.
2. **Timbola, G. (2026).** *Automação microcontrolada da ventilação mínima em uma granja de frangos de corte a partir de sensores de amônia e dióxido de carbono.* TCC, UTFPR — controle de ventilação mínima por demanda de $\text{NH}_3$/$\text{CO}_2$.
3. **Campos Junior, J. (2021).** *Monitoramento e controle da amônia no ambiente de alojamento de frangos de corte utilizando o Aerem NH3 Controller.* Dissertação (Mestrado), UNESP/FCA — dinâmica e controle de $\text{NH}_3$ em frangos de corte.
4. **Thom, E. C. (1959).** *The Discomfort Index.* Weatherwise, 12(2), 57–61 — formulação do ITU.
5. **Stull, R. (2011).** *Wet-Bulb Temperature from Relative Humidity and Air Temperature.* Journal of Applied Meteorology and Climatology, 50(11), 2267–2269 — aproximação psicrométrica de bulbo úmido.
6. **CIGR — Pedersen, S.; Sällvik, K. (2002).** *4th Report of Working Group on Climatization of Animal Houses: Heat and Moisture Production at Animal and House Levels* — relações alométricas de calor metabólico e $\text{CO}_2$.
7. **Embrapa Suínos e Aves (CIAS) & Manuais Cobb 500 / Ross 308.** Parâmetros zootécnicos do frango de corte no Paraná ($13\text{ aves/m}^2$, ciclo 42–43 dias, $6{,}28\text{ lotes/ano}$ e curvas de conforto térmico).
8. **Referências Cruzadas Internas:** [`firmware/avisense_oestepr/config_setpoints.h`](../firmware/avisense_oestepr/config_setpoints.h), [`docs/04-custos-bom-viabilidade.md`](04-custos-bom-viabilidade.md), [`docs/05-metodologia-calibracao-validacao.md`](05-metodologia-calibracao-validacao.md) e [`docs/06-regioes-oeste-parana.md`](06-regioes-oeste-parana.md).
