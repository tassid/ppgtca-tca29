# 05 — Metodologia de Calibração Instrumental, Compensação T/UR e Protocolo de Validação

> **Projeto:** AviSense-OestePR — PPGTCA / TCA29 (UTFPR — Câmpus Medianeira)  
> **Escopo:** Procedimentos metrológicos de bancada, equações de regressão linear e multivariada, compensação de variáveis interferentes ($T$/$UR$ no `MQ-135` e velocidade do som $v(T)$ no `HC-SR04`), pipeline reproduzível em Python (`calibracao/calibracao_sensores.py`) e protocolo de validação experimental em campo (**Ambiente Controlado — AC** vs. **Ambiente Não Controlado — ANC**).

> **Aviso de transparência científica:** o conjunto de dados [`calibracao/dados_bancada_exemplo.csv`](../calibracao/dados_bancada_exemplo.csv) e os resultados numéricos da Seção 4 são **dados sintéticos de bancada (exemplo)**, explicitamente rotulados (`origem_dados = SINTETICO_EXEMPLO_BANCADA`), criados para validar e demonstrar o funcionamento integral do pipeline matemático e gráfico antes da coleta experimental física em laboratório da UTFPR Medianeira.

---

## 1. Fundamentação Metrológica e Estatística (TCA29)

Em instrumentação analítica aplicada ao monitoramento agroambiental, um sensor de baixo custo raramente entrega uma leitura rastreável diretamente de fábrica. Desvios de ganho (*slope*), deslocamentos de zero (*offset*), autoaquecimento de placas, não linearidade de conversores analógico-digitais (ADC) e sensibilidade cruzada a temperatura e umidade relativa degradam tanto a tomada de decisão zootécnica quanto a validade científica dos dados coletados.

O **AviSense-OestePR** adota seis critérios estatísticos obrigatórios em toda calibração de bancada (sempre executada em **triplicata**, $n_r = 3$ leituras independentes por ponto de referência):

### 1.1 Estatística de Triplicata e Barra de Erro
Para cada nível de referência $i$, a partir das $n_r = 3$ replicatas $(x_{i,1}, x_{i,2}, x_{i,3})$, calculam-se a média amostral $\bar{x}_i$, o desvio-padrão amostral $s_i$ (incerteza padrão Tipo A) e o intervalo de confiança a $95\%$ usando a distribuição $t$ de Student com $\nu = n_r - 1 = 2$ graus de liberdade ($t_{2;\,0{,}025} = 4{,}3027$):

$$\bar{x}_i = \frac{1}{n_r}\sum_{k=1}^{n_r} x_{i,k}, \qquad s_i = \sqrt{\frac{1}{n_r - 1}\sum_{k=1}^{n_r}(x_{i,k} - \bar{x}_i)^2}, \qquad \text{IC}_{95\%} = \bar{x}_i \pm t_{2;\,0{,}025}\cdot \frac{s_i}{\sqrt{n_r}}$$

Nos gráficos de calibração vetoriais (Seção 4), cada ponto experimental representa a média da triplicata com **barra de erro $\pm 1\,s_i$**, permitindo inspecionar visualmente a repetibilidade (precisão) do transdutor em toda a faixa de trabalho.

### 1.2 Regressão Linear por Mínimos Quadrados Ordinários (MQO)
Para gerar diretamente a equação de correção embarcada no firmware do `ESP32`, ajusta-se o valor verdadeiro de referência $y$ em função da leitura média do sensor $x$:

$$\hat{y} = a \cdot x + b$$

onde o coeficiente angular $a$ corrige o erro de sensibilidade (ganho) e o intercepto $b$ elimina o erro sistemático de zero (*offset*):

$$a = \frac{\sum_{i=1}^{N}(x_i - \bar{x})(y_i - \bar{y})}{\sum_{i=1}^{N}(x_i - \bar{x})^2}, \qquad b = \bar{y} - a\bar{x}$$

A qualidade do ajuste é avaliada simultaneamente por quatro métricas complementares (nunca apenas por $R^2$ isolado):

| Métrica | Fórmula | Critério de Aceitação no AviSense-OestePR |
| :--- | :--- | :--- |
| **Coeficiente de determinação ($R^2$)** | $R^2 = 1 - \dfrac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$ | $\ge 0{,}99$ (físicos: $T$, $UR$, ultrassom, peso, vazão); $\ge 0{,}90$ (químico MOX `MQ-135` compensado) |
| **Raiz do Erro Quadrático Médio ($\text{RMSE}$)** | $\text{RMSE} = \sqrt{\dfrac{1}{N}\sum_{i=1}^{N}(y_i - \hat{y}_i)^2}$ | Mesma unidade da grandeza; penaliza desvios extremos (*outliers*) |
| **Erro Absoluto Médio ($\text{MAE}$)** | $\text{MAE} = \dfrac{1}{N}\sum_{i=1}^{N}\lvert y_i - \hat{y}_i \rvert$ | Erro médio típico esperado em operação rotineira |
| **Erro Percentual Absoluto Médio ($\text{MAPE}$)** | $\text{MAPE} = \dfrac{100}{N}\sum_{i=1}^{N}\left\lvert\dfrac{y_i - \hat{y}_i}{y_i}\right\rvert$ | $< 2\%$ para $T$/$UR$/silo/peso; $< 5\%$ para vazão; $< 10\text{–}15\%$ para `MQ-135` em campo |

### 1.3 Limites de Detecção ($\text{LOD}$) e Quantificação ($\text{LOQ}$)
Para sensores químicos de gases (`MQ-135`/`MQ-137`) e balanças (`HX711`), os limites instrumentais são estimados a partir do desvio-padrão do branco ($s_{\text{branco}}$, mínimo de 10 leituras em ar limpo ou balança vazia) e da sensibilidade local $S = \left\lvert\frac{dy}{dx}\right\rvert$ (critério IUPAC):

$$\text{LOD} = \frac{3{,}3 \cdot s_{\text{branco}}}{S}, \qquad \text{LOQ} = \frac{10 \cdot s_{\text{branco}}}{S}$$

Na prática avícola, o `MQ-135` possui $\text{LOQ}$ prático próximo a $8\text{–}10\text{ ppm}$ de $\text{NH}_3$ (coerente com a faixa de $10\text{–}1.000\text{ ppm}$ do *datasheet*), enquanto o upgrade `MQ-137` reduz a zona útil para $5\text{ ppm}$.

---

## 2. Procedimentos Operacionais Padrão (POPs) de Calibração por Sensor

### 2.1 `BME280` e `DS18B20` — Temperatura e Umidade Relativa

1. **Verificação preliminar (anti-falsificação e autoaquecimento):**
   - Confirmar registrador `chip_id == 0x60` no `BME280` (descartando `BMP280` `0x58`, sem umidade) e configurar **Forced Mode** com *oversampling* $1\times$ para evitar autoaquecimento.
   - Nas sondas `DS18B20`, verificar o código de família `0x28` no endereço ROM de 64 bits e validar o ponto fixo de $0{,}0\,^\circ\text{C}$ em **banho de gelo picado saturado com água destilada** em garrafa térmica.
2. **Curva de Temperatura ($10\,^\circ\text{C}$ a $45\,^\circ\text{C}$):**
   - Posicionar o `BME280` (envolto em saco antiestático fino ou câmara seca condutiva) ou `DS18B20` junto a um **termômetro digital de referência calibrado** ($\pm 0{,}1\,^\circ\text{C}$, rastreável RBC/Inmetro) em estufa/banho termostatizado.
   - Estabilizar por $15\text{–}20\text{ min}$ em ao menos 6 patamares ($10, 18, 25, 32, 38, 44\,^\circ\text{C}$), registrando triplicatas separadas por $30\text{ s}$.
3. **Curva de Umidade Relativa — Método das Soluções Salinas Saturadas (ASTM E104):**
   - Na ausência de câmara climática de precisão, utilizam-se frascos herméticos de vidro com pasta saturada de sais puros (excesso de sal sólido + água destilada) mantidos a temperatura constante de $25{,}0 \pm 0{,}5\,^\circ\text{C}$ por $60\text{ min}$ até equilíbrio vapor-líquido:

| Sal Saturado (P.A.) | Umidade de Referência a $25\,^\circ\text{C}$ (ASTM E104) | Faixa Avícola Coberta |
| :--- | :---: | :--- |
| Cloreto de Magnésio ($\text{MgCl}_2 \cdot 6\text{H}_2\text{O}$) | **$32{,}8\%\text{ UR}$** | Ar seco (risco de poeira / inverno seco) |
| Carbonato de Potássio ($\text{K}_2\text{CO}_3$) | **$43{,}2\%\text{ UR}$** | Limite inferior de transição |
| Nitrato de Magnésio ($\text{Mg(NO}_3)_2 \cdot 6\text{H}_2\text{O}$) | **$52{,}9\%\text{ UR}$** | **Zona de conforto avícola ($50\text{–}70\%$)** |
| Cloreto de Sódio ($\text{NaCl}$) | **$75{,}3\%\text{ UR}$** | Alerta de umidade elevada / cama úmida |
| Cloreto de Potássio ($\text{KCl}$) | **$84{,}3\%\text{ UR}$** | Nebulização intensa no verão Oeste PR |
| Nitrato de Potássio ($\text{KNO}_3$) | **$93{,}6\%\text{ UR}$** | Saturação crítica (risco de condensação) |

4. **Impacto Propagado no ITU:** a calibração conjunta de $T$ e $UR$ corrige diretamente o **Índice de Temperatura e Umidade** (Thom, 1959):
   $$\text{ITU} = 0{,}8 \cdot T + \frac{UR}{100}\cdot(T - 14{,}4) + 46{,}4$$

---

### 2.2 `MQ-135` / `MQ-137` — Calibração de Amônia ($\text{NH}_3$) e Compensação Multivariada $T$/$UR$

Este é o ponto metodológico mais crítico do projeto. Sem compensação de temperatura e umidade, um sensor MOX ($\text{SnO}_2$) pode apresentar erros acima de $35\text{–}100\%$ entre uma manhã fria de inverno e uma tarde úmida de verão no Oeste do Paraná.

1. **Pré-condicionamento obrigatório (*Burn-in*):**
   - Substituir o resistor SMD de $1\text{ k}\Omega$ da placa genérica por $R_L = 20{,}0\text{ k}\Omega$ ($1\%$) no `MQ-135` (ou $47\text{ k}\Omega$ no `MQ-137`), conforme especificado no Ciclo 03 (`docs/03-circuitos-e-implementacao.md`).
   - Manter o aquecedor energizado continuamente em $V_H = 5{,}00 \pm 0{,}05\text{ V}$ por **no mínimo $48\text{ horas}$** antes da primeira coleta.
2. **Reconstrução Elétrica a partir do ADC do ESP32 (Ciclo 03):**
   - Com o divisor resistivo $R_1 = 10\text{ k}\Omega$ / $R_2 = 15\text{ k}\Omega$ ($k_{\text{div}} = 0{,}60$) ligado ao `GPIO34` (`ADC1_CH6`) e filtro RC $C_f = 100\text{ nF}$, a tensão real sobre $R_L$ e a resistência sensível $R_s$ são:
   $$V_{RL} = \frac{V_{\text{ADC}}}{0{,}60}, \qquad R_s = R_L \cdot \left(\frac{V_c - V_{RL}}{V_{RL}}\right)$$
3. **Determinação da Resistência de Linha de Base ($R_0$):**
   - Em ar externo limpo (ambiente controlado próximo a $T_0 = 20\,^\circ\text{C}$ e $UR_0 = 65\%$), registrar $30$ leituras consecutivas e adotar a média de $R_s$ como $R_0$ (no conjunto de exemplo: $R_0 = 76{,}5\text{ k}\Omega$).
4. **Câmara de Calibração com Padrão de Amônia e Delineamento Fatorial $2\times 2$:**
   - Em câmara hermética de acrílico/vidro com ventoinha interna de homogeneização, acoplar o nó `AviSense` (`MQ-135` + `BME280`) ao lado de um **detector eletroquímico calibrado de referência** (ex.: célula eletroquímica de $\text{NH}_3$ $0\text{–}100\text{ ppm}$ com resolução $1\text{ ppm}$) — ou, em bancada universitária alternativa inspirada em *Avi-Sense ViewFarm* (Trujillo, USP/FZEA, 2024), gerar concentrações graduais a partir de microvolumes de solução padrão de hidróxido de amônio ($\text{NH}_4\text{OH}$) / volatilização controlada de cama/excretas avícolas confirmada por método titulométrico (captura em ácido bórico) ou tubo colorimétrico (Dräger/Kitagawa).
   - **Regra de planejamento experimental (eliminação de colinearidade):** se a calibração variar $T$ e $UR$ sempre juntas (ex.: só frio/seco e quente/úmido), os efeitos de temperatura e umidade ficam colineares na regressão. Por isso, aplica-se um **delineamento fatorial $2\times 2$** cobrindo os 4 quadrantes climáticos reais do Oeste do Paraná:
     1. **Frio / Seco** ($15\,^\circ\text{C}$ / $45\%\text{ UR}$ — tarde seca de inverno);
     2. **Frio / Úmido** ($15\,^\circ\text{C}$ / $80\%\text{ UR}$ — madrugada com neblina / ventilação mínima);
     3. **Quente / Seco** ($34\,^\circ\text{C}$ / $45\%\text{ UR}$ — primavera antes da nebulização);
     4. **Quente / Úmido** ($34\,^\circ\text{C}$ / $85\%\text{ UR}$ — verão com placa evaporativa/nebulização ligada).
5. **Modelo Matemático de Compensação $T$/$UR$ e Regressão Log-Log:**
   - Estima-se primeiro a superfície de resposta no espaço logarítmico por **MQO multivariado**:
   $$\ln\left(\frac{R_s}{R_0}\right) = \theta_0 + \theta_1 \ln(C_{\text{ref}}) + k_T (T - 20) + k_{UR} (UR - 65)$$
   - Os coeficientes $k_T < 0$ e $k_{UR} < 0$ definem o **fator adimensional de compensação $T$/$UR$**, que projeta qualquer leitura de campo de volta à condição padrão ($20\,^\circ\text{C}$, $65\%\text{ UR}$):
   $$k_{T/UR}(T, UR) = \exp\bigl(k_T (T - 20) + k_{UR} (UR - 65)\bigr), \qquad \left(\frac{R_s}{R_0}\right)_{\text{corr}} = \frac{R_s / R_0}{k_{T/UR}(T, UR)}$$
   - Por fim, ajusta-se a lei de potência linearizada em base 10 para obter os parâmetros embarcados $(a, b)$:
   $$\log_{10}(C_{\text{NH}_3}) = \log_{10}(a) + b \cdot \log_{10}\left(\frac{R_s}{R_0}\right)_{\text{corr}} \quad \Longleftrightarrow \quad \hat{C}_{\text{NH}_3} = a \cdot \left[\left(\frac{R_s}{R_0}\right)_{\text{corr}}\right]^{b}$$

---

### 2.3 `HC-SR04` / `JSN-SR04T` — Compensação Térmica da Velocidade do Som (Conexão TCA29)

Conforme abordado na disciplina **TCA29**, a velocidade de propagação do som no ar seco varia significativamente com a temperatura absoluta (aproximação linear padrão em $^\circ\text{C}$):

$$v_{\text{som}}(T) = 331{,}3 + 0{,}606 \cdot T \quad [\text{m/s}]$$

Medindo o tempo de voo $\Delta t$ (em $\mu\text{s}$) do pulso `ECHO` condicionado pelo divisor rápido $2{,}2\text{ k}\Omega / 3{,}3\text{ k}\Omega$:

$$d_{\text{comp}}(T) = \frac{v_{\text{som}}(T) \cdot \Delta t \cdot 10^{-6}}{2} \times 100 = \frac{(331{,}3 + 0{,}606\cdot T)\cdot \Delta t}{20.000} \quad [\text{cm}]$$

Em seguida, uma regressão linear frente a uma trena a laser calibrada ($40\text{ a }240\text{ cm}$) remove o pequeno *offset* geométrico $b$ entre a face acústica do transdutor piezoelétrico e o plano de referência do flange de fixação no silo:

$$d_{\text{cal}} = a \cdot d_{\text{comp}}(T) + b$$

Em silos metálicos galvanizados expostos ao sol de verão no Oeste do Paraná ($T_{\text{topo}} \approx 45\,^\circ\text{C}$, $v_{\text{som}} = 358{,}6\text{ m/s}$), ignorar essa compensação e assumir $343\text{ m/s}$ fixo subestima a distância em **$4{,}3\%$** ($\approx 10\text{ cm}$ em $2{,}4\text{ m}$, ou centenas de quilos de erro na estimativa de estoque de ração!).

---

### 2.4 `YF-S201` (Gravimetria), `HX711` (Massas-Padrão), `MH-Z19B` e `BH1750`

- **`YF-S201` (Calibração Gravimétrica de Vazão):** escoar água em vazão constante por $t = 60\text{ s}$ para um recipiente sobre balança digital de precisão ($\pm 1\text{ g}$). Converter a massa coletada $m$ em volume real $V = m / \rho(T)$ (a $22\,^\circ\text{C}$, $\rho = 0{,}9978\text{ kg/L}$) e calcular $Q_{\text{ref}} = V / (t/60)$ em $\text{L/min}$. Repetir em triplicata para 5 vazões ($2\text{ a }22\text{ L/min}$) e ajustar $Q = a \cdot f + b$, determinando o fator real $K_{\text{real}} = 1/a$ (em vez do valor genérico $K_{\text{nominal}} = 7{,}5\text{ Hz/(L/min)}$ do *datasheet*, que admite $\pm 10\%$ de tolerância).
- **`HX711` + Célula de Carga $5\text{ kg}$ (Balança de Aves):** operar em **`10 SPS`** (rejeição simultânea de $50/60\text{ Hz}$), executar tara com prato vazio e aplicar massas-padrão certificadas em ciclo **crescente** ($0 \to 500 \to 1.000 \to 2.000 \to 3.000 \to 4.000\text{ g}$) e **decrescente** ($4.000 \to 0\text{ g}$) em triplicata, verificando linearidade, histerese mecânica ($< 0{,}2\%$ do fundo de escala) e deriva de zero (*creep* após $10\text{ min}$ sob carga).
- **`MH-Z19B` ($\text{CO}_2$ NDIR):** enviar comando UART de desativação da correção automática de linha de base (`ABC OFF`: `FF 01 79 00 00 00 00 00 86`) e realizar calibração manual de ponto zero (`0x87`) após $20\text{ min}$ em ar externo ventilado ($400\text{ ppm}$ de $\text{CO}_2$ atmosférico) durante o vazio sanitário.
- **`BH1750` (Luminosidade):** comparar em ambiente escurecido com dimmer LED (mesma temperatura de cor das lâmpadas do aviário) em 5 níveis ($5, 10, 20, 50, 100\text{ lux}$) contra um luxímetro digital calibrado; documentar que a leitura em *lux* reflete sensibilidade fotópica humana $V(\lambda)$, devendo ser usada como controle operacional padronizado para o mesmo modelo de lâmpada LED (ressalva de visão tetracromática das aves apresentada no Ciclo 02).

---

## 3. Pipeline Reproduzível em Python (`calibracao/calibracao_sensores.py`)

O script [`calibracao/calibracao_sensores.py`](../calibracao/calibracao_sensores.py) foi desenvolvido em **Python 3 puro (100% biblioteca padrão — zero dependências externas)**, garantindo execução imediata em qualquer computador dos laboratórios da UTFPR Medianeira ou do produtor/pesquisador:

```bash
python calibracao/calibracao_sensores.py
```

### Entradas e Saídas do Pipeline
| Arquivo | Papel no Pipeline |
| :--- | :--- |
| [`calibracao/dados_bancada_exemplo.csv`](../calibracao/dados_bancada_exemplo.csv) | Planilha com **58 pontos experimentais em triplicata** (174 leituras individuais) cobrindo 6 sensores/grandezas, explicitamente marcada como `SINTETICO_EXEMPLO_BANCADA` |
| [`calibracao/calibracao_sensores.py`](../calibracao/calibracao_sensores.py) | Implementa MQO simples, MQO multivariado (eliminação gaussiana com pivoteamento parcial), compensação $T$/$UR$, compensação $v_{\text{som}}(T)$, cálculo de ITU, gerador vetorial SVG nativo e validador XML |
| [`calibracao/relatorio_calibracao_exemplo.json`](../calibracao/relatorio_calibracao_exemplo.json) | Saída estruturada com todos os coeficientes ($a, b, k_T, k_{UR}, K_{\text{real}}$, fator de escala `HX711`), métricas antes/depois e equações prontas para o firmware do Ciclo 07 e Dashboard IoT do Ciclo 08 |
| `calibracao/graficos/01..04-*.svg` | 4 gráficos vetoriais SVG com barras de erro ($\pm 1\text{ DP}$), retas ajustadas, caixas estatísticas e aviso de dados sintéticos |

---

## 4. Resultados da Validação do Pipeline (Dados Sintéticos de Exemplo)

> **Lembrete:** todos os valores abaixo resultam da execução real do script `calibracao_sensores.py` sobre o arquivo sintético de demonstração `dados_bancada_exemplo.csv`, servindo para validar a matemática, o código e os gráficos antes da bancada física.

### 4.1 Tabela Consolidada — Desempenho Antes vs. Depois da Calibração

| Sensor / Grandeza | Método Aplicado | Métrica Sem Calibração / Sem Comp. | Métrica Calibrada / Compensada | $R^2$ Final | Equação Pronta para o Firmware ESP32 |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **`BME280` ($T$)** | MQO linear ($6\times 3$ leituras) | $\text{RMSE} = 0{,}877\,^\circ\text{C}$ (máx. $1{,}26\,^\circ\text{C}$) | $\text{RMSE} = \mathbf{0{,}193\,^\circ\text{C}}$ (máx. $0{,}36\,^\circ\text{C}$) | `0,99972` | `T_cal = 0.98748 * T_bme - 0.4837` |
| **`BME280` ($UR$)** | MQO linear — ASTM E104 ($6\times 3$) | $\text{RMSE} = 3{,}38\%\text{ UR}$ (máx. $4{,}18\%$) | $\text{RMSE} = \mathbf{0{,}35\%\text{ UR}}$ (máx. $0{,}59\%$) | `0,99975` | `UR_cal = 1.03755 * UR_bme + 0.9953` |
| **ITU (Verão $32\,^\circ\text{C} / 75{,}3\%$)** | Propagação $T_{\text{cal}}$ e $UR_{\text{cal}}$ | $\text{Erro ITU} = +0{,}58$ ($85{,}83$ vs. $85{,}25$) | $\text{Erro ITU} = \mathbf{-0{,}13}$ ($85{,}12$ vs. $85{,}25$) | — | `ITU = 0.8*T_cal + (UR_cal/100)*(T_cal-14.4) + 46.4` |
| **`MQ-135` ($\text{NH}_3$)** | Fatorial $2\times 2$ + MQO multiv. $T$/$UR$ + Log-Log ($20\times 3$) | $\text{RMSE} = 10{,}08\text{ ppm}$ ($\text{MAPE}=36{,}3\%$, $R^2=0{,}629$) | $\text{RMSE} = \mathbf{1{,}97\text{ ppm}}$ ($\text{MAPE}=5{,}25\%$) | **`0,98588`** *(ppm)* / `0,99429` *(log)* | `k_tur = exp(-0.01409*(T-20) - 0.00684*(UR-65))` <br> `NH3 = 43.025 * pow((Rs/R0)/k_tur, -2.4296)` |
| **`HC-SR04` (Silo)** | $v_{\text{som}}(T) = 331{,}3 + 0{,}606T$ + MQO *offset* ($15\times 3$) | $\text{RMSE} = 3{,}71\text{ cm}$ (máx. **$9{,}98\text{ cm}$** a $45\,^\circ\text{C}$) | $\text{RMSE} = \mathbf{0{,}41\text{ cm}}$ (máx. **$0{,}95\text{ cm}$**) | `0,99997` | `v = 331.3 + 0.606*T` <br> `d_cm = 1.00049 * (v*dt_us/20000.0) - 0.7691` |
| **`YF-S201` (Água)** | Gravimetria ($K_{\text{nom}}=7{,}5 \to K_{\text{real}}=6{,}98$) ($5\times 3$) | $\text{RMSE} = 1{,}02\text{ L/min}$ ($\text{MAPE}=8{,}42\%$) | $\text{RMSE} = \mathbf{0{,}17\text{ L/min}}$ (máx. $0{,}21\text{ L/min}$) | `0,99945` | `Q_lmin = 0.14321 * freq_Hz + 0.1449` (`419,0 pulsos/L`) |
| **`HX711` (Aves $5\text{ kg}$)** | Massas-padrão $0\text{–}4.000\text{ g}$ em `10 SPS` ($6\times 3$) | Contagem bruta não escalada | $\text{RMSE} = \mathbf{2{,}11\text{ g}}$ (máx. $4{,}50\text{ g}$, $0{,}09\%$ FE) | `0,999998` | `massa_g = (counts - 638.9) / 428.449` |

---

### 4.2 Gráficos Vetoriais Gerados Automaticamente pelo Script

#### a) Curvas de Calibração do `BME280` (Temperatura e Umidade Relativa)
![Curvas de Calibração BME280](../calibracao/graficos/01-calibracao-bme280-temp-ur.svg)

> **Leitura técnica:** mesmo um sensor digital de boa qualidade como o `BME280` pode apresentar deslocamento sistemático positivo de temperatura (autoaquecimento/encapsulamento) e subestimação de umidade relativa. A calibração linear reduz o RMSE térmico em **$78\%$** ($0{,}877 \to 0{,}193\,^\circ\text{C}$) e o higrométrico em **$90\%$** ($3{,}38 \to 0{,}35\%\text{ UR}$), mantendo o erro no ITU abaixo de $0{,}15$ ponto em condição crítica de verão.

#### b) Calibração do `MQ-135` ($\text{NH}_3$) — Impacto da Compensação $T$/$UR$
![Calibração MQ-135 com Compensação T/UR](../calibracao/graficos/02-calibracao-mq135-compensacao-tur.svg)

> **Leitura técnica:** no painel esquerdo (espaço log-log), observa-se claramente como os pontos brutos (círculos vazados) dispersam-se em quatro faixas paralelas conforme o quadrante climático ($15\,^\circ\text{C}$ vs. $34\,^\circ\text{C}$, $45\%$ vs. $85\%\text{ UR}$). Após aplicar a compensação multivariada ($k_T = -0{,}01409\,^\circ\text{C}^{-1}$, $k_{UR} = -0{,}00684\,\%\text{UR}^{-1}$), todos os regimes colapsam sobre uma única reta ($R^2_{\log} = 0{,}9943$). No painel direito, o erro máximo despenca de **$25{,}45\text{ ppm}$** para **$4{,}86\text{ ppm}$** (e RMSE de $10{,}08$ para $1{,}97\text{ ppm}$), viabilizando o disparo confiável da ventilação mínima na faixa de alerta de $20\text{ ppm}$.

#### c) Calibração do `HC-SR04` — Compensação Térmica da Velocidade do Som no Silo
![Calibração HC-SR04 com Compensação Térmica](../calibracao/graficos/03-calibracao-hcsr04-compensacao-termica.svg)

> **Leitura técnica:** o painel esquerdo evidencia o erro crescente com a distância quando se usa $343\text{ m/s}$ fixo: a $45\,^\circ\text{C}$ (topo de silo metálico ao sol no verão do Oeste do PR), o erro chega a **$-9{,}98\text{ cm}$** em $240\text{ cm}$. A compensação física por $v_{\text{som}}(T)$ acoplada à remoção do *offset* de montagem ($-0{,}77\text{ cm}$) reduz o erro máximo em **$90{,}4\%$** (para $0{,}95\text{ cm}$), mantendo MAPE de apenas $0{,}30\%$.

#### d) Calibração do Nó de Manejo — Vazão de Água (`YF-S201`) e Balança (`HX711`)
![Calibração YF-S201 e HX711](../calibracao/graficos/04-calibracao-manejo-yfs201-hx711.svg)

> **Leitura técnica:** no painel esquerdo, a linha vermelha tracejada mostra o erro sistemático de $-8{,}4\%$ ao adotar $K_{\text{nominal}} = 7{,}5$ do *datasheet* em um rotor cujo $K_{\text{real}}$ gravimétrico é $6{,}98\text{ Hz/(L/min)}$ ($419{,}0\text{ pulsos/L}$). No painel direito, o conjunto `HX711` + célula $5\text{ kg}$ a `10 SPS` apresenta linearidade excepcional ($R^2 = 0{,}999998$, RMSE $2{,}11\text{ g}$, erro máximo $0{,}09\%$ do fundo de escala), mais do que suficiente para curvas diárias de Ganho de Peso Diário (GPD) em frangos de corte (cuja massa varia de $45\text{ g}$ no alojamento a $\sim 2.900\text{ g}$ no abate).

---

## 5. Protocolo de Validação Experimental em Campo (AC vs. ANC)

A calibração de bancada garante que o sensor mede corretamente em ambiente limpo; já a **validação em campo** verifica se a malha fechada (sensoriamento + compensação + controle automático) efetivamente melhora o microclima e os índices produtivos em condições reais de granja. Seguindo a metodologia validada em **Avi-Sense ViewFarm** ([Trujillo, USP/FZEA, 2024](https://teses.usp.br/teses/disponiveis/74/74134/tde-25042025-101130/pt-br.html)) e no mapeamento espacial de [Oliveira (USP/FZEA, 2016)](https://teses.usp.br/teses/disponiveis/74/74134/tde-01062016-102252/pt-br.html), define-se o protocolo pareado **AC vs. ANC**:

### 5.1 Delineamento Experimental
- **Unidades experimentais:** dois galpões vizinhos de mesma tipologia construtiva, mesma linhagem genética (ex.: Cobb 500 ou Ross 308), mesma densidade de alojamento ($\text{aves/m}^2$) e mesma data de alojamento em uma granja integrada no Oeste do Paraná — ou, em estudo piloto reduzido, duas câmaras/boxes equivalentes ou lotes consecutivos sob mesma estação climática:
  - **Tratamento AC (Ambiente Controlado):** equipado com 3 nós internos `AviSense-OestePR` (terço inicial $20\text{ m}$, centro $50\text{ m}$ e terço final $85\text{ m}$), 1 nó externo de referência climática e controle automático em malha fechada (ventilação mínima por $\text{NH}_3$/$\text{CO}_2$, exaustão gradual PWM e nebulização por ITU);
  - **Tratamento ANC (Ambiente Não Controlado / Manejo Convencional):** equipado apenas com os nós sensores em **modo passivo de registro (*datalogger*)**, mantendo o manejo manual tradicional do produtor (termostato simples / acionamento empírico de cortinas e ventiladores).
- **Período de avaliação:** ciclo completo de **42 dias** (1ª a 6ª semana), com amostragem a cada $10\text{ s}$ e agregação horária no banco/CSV, acompanhada de auditoria semanal com instrumentos portáteis de referência (termo-higrômetro calibrado + detector eletroquímico de $\text{NH}_3$ + luxímetro) para quantificar a **deriva real em granja** ao longo das 6 semanas.

### 5.2 Indicadores de Desempenho e Análise Estatística

| Dimensão | Variável de Resposta | Meta de Validação (AC vs. ANC) | Teste Estatístico Recomendado |
| :--- | :--- | :--- | :--- |
| **Conforto Térmico** | % de horas do lote dentro da faixa de conforto de $T$ e $\text{ITU}$ por semana | Aumento $\ge 15\text{–}25\text{ p.p.}$ no tempo em conforto | Teste $t$ pareado (ou Wilcoxon se não normal) por dia de lote |
| **Estabilidade Espacial** | Gradiente longitudinal $\lvert T_{\text{exaustão}} - T_{\text{entrada}}\rvert$ e amplitude diária $\Delta T_{24\text{h}}$ | Redução da variância térmica (teste $F$ / Levene) | ANOVA de medidas repetidas (Tratamento $\times$ Semana) |
| **Qualidade do Ar** | Horas acumuladas com $\text{NH}_3 \ge 20\text{ ppm}$ e $\text{CO}_2 \ge 3.000\text{ ppm}$ | Redução $\ge 50\%$ dos episódios críticos (especialmente na 1ª–3ª semana de inverno) | Teste de Mann-Whitney / Wilcoxon pareado |
| **Desempenho Zootécnico** | Mortalidade acumulada (%), Ganho de Peso Diário (GPD), Conversão Alimentar (CA) e Índice de Eficiência Produtiva (IEP) | Menor mortalidade em ondas de calor e melhoria de CA ($\ge 0{,}02\text{–}0{,}04$) | Comparação de médias por lote/box ($\alpha = 0{,}05$) |
| **Estabilidade Metrológica** | Deriva semanal ($\Delta T$, $\Delta UR$, $\Delta R_0/R_0$) frente ao padrão portátil | Deriva de $T < 0{,}5\,^\circ\text{C}$, $UR < 3\%$, $\text{NH}_3 < 15\%$ ao fim de 42 dias | Regressão temporal da deriva vs. idade do lote |

> **Verificação de pressupostos:** aplicar teste de normalidade **Shapiro-Wilk** ($\alpha = 0{,}05$) e homogeneidade de variâncias (**Levene**) sobre os resíduos antes de escolher entre testes paramétricos ($t$ pareado / ANOVA) e não paramétricos (Wilcoxon / Kruskal-Wallis).

---

## 6. Rotina de Recalibração e Verificação entre Lotes (Vazio Sanitário)

No modelo de integração avícola do Oeste do Paraná, cada lote dura cerca de $42\text{–}45$ dias seguido por um **vazio sanitário de $10\text{–}14$ dias**. O plano de manutenção metrológica aproveita exatamente essa janela:

| Periodicidade | Sensor | Procedimento de Campo / Bancada | Critério de Aprovação / Ação Corretiva |
| :--- | :--- | :--- | :--- |
| **A cada lote** *(45–60 dias, no vazio sanitário)* | `MQ-135` / `MQ-137` | Limpeza externa suave da tela metálica (ar seco, sem solventes!) + **recalibração de $R_0$** em ar limpo externo por $30\text{ min}$ + checagem de 1 ponto contra referência | Se $R_0$ derivar $> 25\%$ do valor inicial ou resposta ficar lenta, substituir a cápsula sensor ($\approx \text{R\$ } 15\text{–}35$) |
| **A cada lote** *(vazio sanitário)* | `MH-Z19B` ($\text{CO}_2$) | Com o galpão aberto e ventilado (sem aves), executar **calibração manual de zero ($400\text{ ppm}$)** e confirmar `ABC = OFF` | Desvio em ar externo $\le \pm 50\text{ ppm}$ |
| **A cada lote** *(vazio sanitário)* | `BME280` e `BH1750` | Troca/limpeza da membrana hidrofóbica ePTFE e limpeza da cúpula óptica; checagem de 1 ponto contra termo-higrômetro portátil | Erro $\le \pm 0{,}5\,^\circ\text{C}$ e $\le \pm 3\%\text{ UR}$; se fora, refazer curva ASTM E104 |
| **A cada 3 lotes** *(~6 meses)* | `YF-S201` | Desmontar o filtro Y a montante, limpar biofilme do rotor e checar 1 ponto gravimétrico ($10\text{ L}$ cronometrados) | Desvio $\le \pm 3\%$ do $K_{\text{real}}$; recalibrar ou trocar rotor |
| **A cada lote** *(antes do alojamento)* | `HX711` + Balança e `HC-SR04` | Tara a zero da balança + conferência com massa conhecida de $2{,}00\text{ kg}$; conferência da distância do silo vazio/cheio com trena | Balança $\le \pm 10\text{ g}$; silo $\le \pm 2\text{ cm}$ |

---

## 7. Referências Metodológicas Utilizadas neste Módulo

1. **Trujillo, P. A. R. (2024).** *Avi-Sense ViewFarm: automação dos parâmetros ambientais de um aviário de galinhas de postura.* Dissertação (Mestrado), USP/FZEA — calibração do `MQ-135` com excretas avícolas e delineamento experimental AC vs. ANC.
2. **ASTM E104-02 / E104-20.** *Standard Practice for Maintaining Constant Relative Humidity by Means of Aqueous Solutions* — valores de referência higrométrica de sais saturados a $25\,^\circ\text{C}$.
3. **Thom, E. C. (1959).** *The Discomfort Index.* Weatherwise, 12(2), 57–61 — formulação clássica do Índice de Temperatura e Umidade (ITU) aplicada à bioclimatologia animal.
4. **Winsen Electronics.** *Datasheets oficiais MQ-135 (v1.4), MQ-137 e MH-Z19B* — curvas características de sensibilidade $R_s/R_0$, dependência térmica/higrométrica, resistor de carga $R_L$ e comando `ABC OFF`.
5. **Bosch Sensortec.** *BME280 Combined Humidity and Pressure Sensor Datasheet* — recomendações de *Forced Mode* e controle de autoaquecimento.
6. **UTFPR — Câmpus Medianeira (PPGTCA / TCA29).** *Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental* — fundamentos de regressão linear, $R^2$, barra de erro em triplicata, compensação térmica da velocidade do som no `HC-SR04` e análise crítica de limitações instrumentais.
