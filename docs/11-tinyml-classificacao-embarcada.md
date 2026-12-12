# 11 — TinyML Embarcado e Classificação de Conforto Ambiental (MLP 4–8–3)

> **Módulo:** Ciclo 11/15 (Fase 2 — Inteligência Embarcada na Borda)  
> **Disciplina:** TCA29 – Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental (PPGTCA / UTFPR Medianeira)  
> **Artefatos associados:** [`tinyml/treinar_modelo_tinyml.py`](../tinyml/treinar_modelo_tinyml.py) • [`tinyml/metricas_tinyml_exemplo.json`](../tinyml/metricas_tinyml_exemplo.json) • [`tinyml/graficos/matriz-confusao-tinyml.svg`](../tinyml/graficos/matriz-confusao-tinyml.svg) • [`firmware/avisense_oestepr/modelo_tinyml.h`](../firmware/avisense_oestepr/modelo_tinyml.h)

---

## 1. Motivação Técnica e Alinhamento Científico

No Ciclo 07, o firmware do **AviSense-OestePR** ([`avisense_oestepr.ino`](../firmware/avisense_oestepr/avisense_oestepr.ino)) implementou uma máquina de estados determinística baseada em *set-points* zootécnicos por semana de vida, controle por histerese, modulação PWM de exaustão e travas de segurança (*fail-safe*). Regras determinísticas por limiares fixos são indispensáveis para segurança operacional, mas avaliam cada variável de forma predominantemente isolada. Em aviários reais do Oeste do Paraná (clima *Köppen Cfa*), porém, o estresse das aves nasce frequentemente de **interações não-lineares e sinérgicas**:

1. **Acoplamento termo-higrométrico ($\Delta T \times UR$):** um excesso térmico de $+2{,}8\,^\circ\text{C}$ com umidade relativa de $50\%$ representa desconforto moderado, ao passo que o mesmo $+2{,}8\,^\circ\text{C}$ com $UR = 82\%$ bloqueia a perda de calor latente por ofegação das aves e caracteriza **estresse crítico**;
2. **Sinergia de gases e umidade em dias frios ($\text{NH}_3 + \text{CO}_2 + UR$):** durante madrugadas de inverno com cortinas fechadas, concentrações subcríticas simultâneas (ex.: $\text{NH}_3 \approx 16\text{ ppm}$, $\text{CO}_2 \approx 2.450\text{ ppm}$ e $UR \approx 78\%$) degradam rapidamente o trato respiratório mesmo antes de um único gás ultrapassar isoladamente o limite de emergência;
3. **Incerteza metrológica de sensores de baixo custo:** a presença de ruído instrumental (sobretudo no `MQ-135` compensado por $T$/$UR$) faz com que classificadores probabilísticos contínuos (com saída *Softmax* e medida de confiança) ofereçam transição mais suave do que comparadores rígidos de borda única.

Inspirado diretamente na referência principal do projeto — **Trujillo (USP/FZEA, 2024, *Avi-Sense ViewFarm*)**, que empregou um classificador neural embarcado em ESP32 alcançando **92% de acurácia** em ambiente de galinhas de postura —, este módulo desenvolve, valida e exporta um modelo **TinyML MLP 4–8–3** em C++ puro, sem bibliotecas externas pesadas (como TensorFlow Lite Micro), adaptado para **frangos de corte da 1ª à 6ª semana** e projetado para operar **100% offline na borda** ao lado da malha determinística.

> **Transparência metodológica:** todos os pesos, métricas e gráficos deste ciclo foram gerados a partir de um **dataset sintético de exemplo** (`SEED = 20260429`, $n = 3.600$), construído sobre as curvas zootécnicas do [`config_setpoints.h`](../firmware/avisense_oestepr/config_setpoints.h) com injeção de ruído instrumental realista calibrado no Ciclo 05. Os resultados comprovam a viabilidade matemática, a paridade numérica Python $\leftrightarrow$ C++ e o custo mínimo de memória/CPU no ESP32, mas **não substituem o retreinamento com dados reais de campo** previsto para a Onda 1 (Medianeira/Matelândia).

---

## 2. Engenharia de Atributos e Invariância à Idade do Lote

Um desafio central em frangos de corte é que a temperatura de conforto cai **$11{,}5\,^\circ\text{C}$ ao longo de 42 dias** (de $32{,}0\,^\circ\text{C}$ na 1ª semana para $20{,}5\,^\circ\text{C}$ na 6ª semana). Alimentar um MLP pequeno com a temperatura absoluta $T$ obrigaria a rede a receber a semana como 5ª entrada e a aprender 6 fronteiras térmicas distintas com poucos neurônios.

A solução adotada mantém a topologia enxuta **4–8–3** transformando a primeira entrada em **desvio térmico relativo à curva zootécnica da semana**:

$$\Delta T = T_{\text{calibrada}} - T_{\text{alvo}}(\text{semana})$$

| Índice | Atributo (`modelo_tinyml.h`) | Unidade | Origem Instrumental | Média Treino ($\mu_j$) | Desvio Treino ($\sigma_j$) | Papel Físico no Classificador |
| :---: | :--- | :---: | :--- | :---: | :---: | :--- |
| $x_0$ | `delta_t_c` ($\Delta T$) | $^\circ\text{C}$ | `BME280` calibrado $-$ `SETPOINTS_SEMANA` | $+0{,}0953$ | $2{,}5197$ | Invariância à idade (semanas 1 a 6); detecta frio e calor relativos |
| $x_1$ | `ur_pct` ($UR$) | $\%$ | `BME280` calibrado (Ciclo 05) | $63{,}4598$ | $13{,}4286$ | Acoplamento termo-higrométrico ($\Delta T \times UR$) e risco de cama úmida |
| $x_2$ | `nh3_ppm` ($\text{NH}_3$) | $\text{ppm}$ | `MQ-135` compensado por $T$/$UR$ | $12{,}0469$ | $7{,}9982$ | Toxicidade respiratória e degradação da cama de frango |
| $x_3$ | `co2_ppm` ($\text{CO}_2$) | $\text{ppm}$ | `MH-Z19B` NDIR (ou *fallback* `900 ppm`) | $1747{,}9312$ | $811{,}3417$ | Renovação de ar insuficiente em períodos frios / cortina fechada |

### Padronização Z-score sem Vazamento de Dados (*Data Leakage*)
Cada entrada bruta $x_j$ é normalizada antes da primeira camada por:

$$z_j = \frac{x_j - \mu_j}{\sigma_j}, \quad j \in \{0, 1, 2, 3\}$$

Os vetores $\boldsymbol{\mu}$ e $\boldsymbol{\sigma}$ são estimados **exclusivamente sobre as 2.880 amostras de treino** e congelados em `TINYML_MEDIA_ENTRADAS[4]` e `TINYML_STD_ENTRADAS[4]` no header C++.

### Política de *Fallback* para Nós sem Sensor NDIR de $\text{CO}_2$
No Nível 1 (Didático) e em nós secundários econômicos que operam apenas com `BME280 + MQ-135` (`AVISENSE_ENABLE_MHZ19B = 0`), a função `tinymlClassificarAmbiente(...)` recebe `co2_disponivel = false` (ou `co2_ppm < 0`) e substitui internamente $x_3$ por um valor nominal seguro de linha de base (`TINYML_CO2_FALLBACK_PPM = 900.0f`), marcando a *flag* `ResultadoTinyML::co2_estimado = true`. Dessa forma, a inferência continua operando para $T$, $UR$ e $\text{NH}_3$ sem disparar falsos alarmes de $\text{CO}_2$, embora com perda óbvia da capacidade de detectar hipóxia/acúmulo isolado de $\text{CO}_2$ (limitação registrada na Seção 8).

---

## 3. Arquitetura MLP 4–8–3 e Formulação Matemática

```mermaid
flowchart LR
    subgraph IN["Entradas (4) + Z-score"]
        X0["x0: dT = T - T_alvo(sem)"]
        X1["x1: UR (%)"]
        X2["x2: NH3 (ppm)"]
        X3["x3: CO2 (ppm)"]
    end

    subgraph HID["Camada Oculta (8 neurônios — ReLU)"]
        H["h = ReLU(W1 · z + b1)<br/>32 pesos + 8 biases = 40 params"]
    end

    subgraph OUT["Camada de Saída (3 classes — Softmax)"]
        O0["Classe 0: Confortável"]
        O1["Classe 1: Alerta Baixo"]
        O2["Classe 2: Alerta Crítico"]
    end

    X0 & X1 & X2 & X3 --> H
    H --> O0 & O1 & O2
```

### Equações da Propagação Direta (*Forward Pass*)
1. **Camada oculta (4 $\to$ 8, ReLU):**
   $$h_i = \max\!\left(0,\; b^{(1)}_i + \sum_{j=0}^{3} W^{(1)}_{i,j}\,z_j\right), \quad i = 0, \dots, 7$$
2. **Logits de saída (8 $\to$ 3):**
   $$u_k = b^{(2)}_k + \sum_{i=0}^{7} W^{(2)}_{k,i}\,h_i, \quad k \in \{0, 1, 2\}$$
3. **Softmax numericamente estável** (evita *overflow* de `expf()` em aritmética `float32`):
   $$p_k = \frac{\exp(u_k - u_{\max})}{\sum_{m=0}^{2}\exp(u_m - u_{\max})}, \quad u_{\max} = \max_{m \in \{0,1,2\}} u_m$$
4. **Decisão e confiança:**
   $$\hat{y} = \arg\max_{k \in \{0,1,2\}} p_k, \qquad \text{confiança} = p_{\hat{y}} \in \left[\tfrac{1}{3},\,1\right]$$

### Contagem Exata de Parâmetros e Operações
- **Parâmetros treináveis:** $(4 \times 8 + 8) + (8 \times 3 + 3) = 40 + 27 = \mathbf{67}$ `float32` (**268 bytes**).
- **Constantes auxiliares:** 4 médias + 4 desvios-padrão + 6 temperaturas-alvo (`TINYML_TEMP_ALVO_SEMANA[6]`) = **14 `float32` (56 bytes)**.
- **Total em memória Flash (`.rodata`):** **$268 + 56 = \mathbf{324\text{ bytes}}$** (validado por `sizeof` em C++).
- **Operações por inferência:** $4 \times 8 + 8 \times 3 = \mathbf{56\text{ MACs}}$ (*multiply-accumulate*), 4 subtrações/divisões de normalização, 8 comparações ReLU e 3 exponenciais `expf()` ($\approx \mathbf{130\text{ FLOPs}}$).

---

## 4. Dataset Sintético de Exemplo, Ruído Instrumental e Treinamento

O script [`tinyml/treinar_modelo_tinyml.py`](../tinyml/treinar_modelo_tinyml.py) foi implementado **100% em Python padrão (`stdlib` apenas, sem PyTorch/TensorFlow/NumPy)** para garantir reprodutibilidade imediata em qualquer máquina da UTFPR ou do produtor.

### 4.1 Construção do Dataset Sintético (`n = 3.600`, `SEED = 20260429`)
- **Estratificação:** 600 amostras por semana (semanas 1 a 6), igualmente balanceadas em 200 amostras de cada classe por semana (1.200 `Confortável`, 1.200 `Alerta Baixo`, 1.200 `Alerta Crítico`).
- **Cenários físicos cobertos:** zona de termoneutralidade (incluindo amostras próximas às fronteiras), desvios térmicos moderados de calor/frio, desvios higrométricos, elevações isoladas de $\text{NH}_3$/$\text{CO}_2$, ondas de calor úmidas de verão do Oeste PR, madrugadas frias de inverno com ventilação insuficiente e **eventos sinérgicos compostos** (dois ou mais fatores em estresse simultâneo).
- **Rotulagem física seguida de ruído instrumental:** o rótulo verdadeiro $y \in \{0, 1, 2\}$ é determinado sobre o estado físico real do galpão e, **somente depois**, injeta-se ruído gaussiano representativo dos sensores calibrados no Ciclo 05 nas entradas observadas:

| Variável Observada | Desvio-Padrão do Ruído Injetado ($\sigma$) | Justificativa Metrológica (Ciclos 02 e 05) |
| :--- | :---: | :--- |
| Temperatura ($T_{\text{obs}}$) | $\pm 0{,}28\,^\circ\text{C}$ | `BME280` calibrado (RMSE $0{,}21\,^\circ\text{C}$) + microgradiente espacial local |
| Umidade Relativa ($UR_{\text{obs}}$) | $\pm 1{,}80\%$ | `BME280` calibrado via ASTM E104 (RMSE $0{,}88\%$) + histerese de membrana |
| Amônia ($\text{NH}_{3,\text{obs}}$) | $\pm 1{,}35\text{ ppm}$ | `MQ-135` compensado por $T$/$UR$ (RMSE $1{,}45\text{ ppm}$ em bancada sintética) |
| Dióxido de Carbono ($\text{CO}_{2,\text{obs}}$) | $\pm 65{,}0\text{ ppm}$ | `MH-Z19B` NDIR ($\pm 50\text{ ppm} + 3\%$ da leitura) |

### 4.2 Hiperparâmetros de Treinamento
- **Divisão:** 80% treino ($2.880$ amostras) / 20% validação ($720$ amostras), estratificada por `(semana, classe)`.
- **Inicialização:** *He/Kaiming* na camada oculta ReLU e *Xavier/Glorot* na camada de saída.
- **Otimizador:** Adam ($\beta_1 = 0{,}9$, $\beta_2 = 0{,}999$, $\varepsilon = 10^{-8}$), regularização $L_2$ ($\lambda = 10^{-4}$), *mini-batch* de 64 amostras, 200 épocas com decaimento *cosine annealing* da taxa de aprendizado ($0{,}018 \to 0{,}002$) e restauração automática do melhor *checkpoint* pela menor perda *cross-entropy* na validação (**época 65/200**).

---

## 5. Resultados Experimentais (Dataset Sintético) e Matriz de Confusão

![Matriz de Confusão e Curva de Aprendizado do TinyML MLP 4-8-3](../tinyml/graficos/matriz-confusao-tinyml.svg)

### 5.1 Desempenho Global e por Classe (Conjunto de Validação, $n = 720$)

| Métrica | Treino ($n = 2.880$) | Validação ($n = 720$) | Interpretação Técnica |
| :--- | :---: | :---: | :--- |
| **Acurácia Global** | `95,52%` | **`94,86%`** | Diferença de apenas `0,66 p.p.` indica ausência de *overfitting* |
| **Perda (*Cross-Entropy*)** | `0,1121` | **`0,1385`** | Probabilidades Softmax bem calibradas |
| **Macro Precision** | `95,55%` | **`94,89%`** | Equilíbrio consistente entre as 3 classes |
| **Macro Recall** | `95,52%` | **`94,86%`** | Alta sensibilidade sem viés de classe majoritária |
| **Macro F1-Score** | `0,9551` | **`0,9487`** | Supera o patamar de referência de 92% em ambiente controlado |
| **Erros Graves (`0 ↔ 2`)** | `0` (`0,00%`) | **`0` (`0,00%`)** | **Nenhum** evento crítico foi classificado como confortável (nem vice-versa) |

| Classe Zootécnica | Suporte (Val) | Precisão | Recall | F1-Score | Análise dos Erros na Fronteira |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **0 — Confortável** | 240 | `92,62%` | `94,17%` | `0,9339` | 14 confusões com *Alerta Baixo* por ruído de borda; **0** com *Crítico* |
| **1 — Alerta Baixo** | 240 | `92,47%` | `92,08%` | `0,9228` | 18 confusões com *Confortável* e 1 com *Crítico* (faixa de transição) |
| **2 — Alerta Crítico** | 240 | **`99,58%`** | **`98,33%`** | **`0,9895`** | Apenas 4 casos na borda classificados como *Alerta Baixo*; **0** como *Confortável* |

### 5.2 Validação da Invariância à Idade do Lote (Semanas 1 a 6)

| Semana do Lote | $T_{\text{alvo}}$ ($^\circ\text{C}$) | Amostras Val ($n$) | Acertos | Acurácia Validação |
| :---: | :---: | :---: | :---: | :---: |
| **1ª Semana** (dias 1–7) | `32,0` | 120 | 115 | `95,83%` |
| **2ª Semana** (dias 8–14) | `29,0` | 120 | 114 | `95,00%` |
| **3ª Semana** (dias 15–21) | `26,5` | 120 | 113 | `94,17%` |
| **4ª Semana** (dias 22–28) | `24,0` | 120 | 115 | `95,83%` |
| **5ª Semana** (dias 29–35) | `22,0` | 120 | 113 | `94,17%` |
| **6ª Semana** (dias 36–42) | `20,5` | 120 | 113 | `94,17%` |

A amplitude total entre a melhor e a pior semana é de apenas **`1,66 p.p.`** (`94,17%` a `95,83%`), confirmando que a parametrização por $\Delta T = T - T_{\text{alvo}}(\text{semana})$ permite que um único modelo de 67 parâmetros atenda todo o ciclo produtivo de 42 dias.

### 5.3 Comparativo `float32` vs. Quantização Simétrica `int8`
O script também avaliou a quantização simétrica pós-treinamento dos 56 pesos matriciais (`W1` e `W2`) para inteiros de 8 bits (`int8`):
- **Acurácia em `float32`:** `94,86%` | **Acurácia simulada em `int8`:** `94,86%` (sem degradação mensurável no conjunto de validação).
- **Economia de memória Flash em `int8`:** apenas **`168 bytes`** ($56 \times 3$ bytes).
- **Decisão de engenharia:** como o ESP32 possui **4 MB de Flash** e **unidade de ponto flutuante (FPU) single-precision em hardware**, manter o modelo embarcado em `float32` elimina a complexidade de escalas/re-quantização e preserva paridade exata com o pipeline Python ao custo insignificante de 168 bytes extras.

---

## 6. Pegada Embarcada no ESP32 e Verificação de Paridade Python ↔ C++

O header exportado [`firmware/avisense_oestepr/modelo_tinyml.h`](../firmware/avisense_oestepr/modelo_tinyml.h) foi compilado e testado localmente em C++17 com flags estritas (`g++ -std=c++17 -O2 -Wall -Wextra -Werror`, **zero warnings**) contra os 6 casos de referência gerados em Python (`float64`):

| Recurso / Verificação | Valor Medido / Estimado | Fração do ESP32 DevKit v1 |
| :--- | :--- | :--- |
| **Flash — Pesos e Biases (`W1, b1, W2, b2`)** | **`268 bytes`** (`sizeof` medido) | `0,0064%` de 4 MB |
| **Flash — Constantes Totais (+ Z-score + `T_alvo`)** | **`324 bytes`** (`sizeof` medido) | `0,0077%` de 4 MB |
| **RAM Dinâmica (Heap `malloc`/`new`)** | **`0 bytes`** (alocação estática/stack) | `0%` (zero fragmentação) |
| **RAM Temporária (Stack durante inferência)** | **`~96 bytes`** (`x_bruto`, `x_norm`, `oculta`, `logits`, `ResultadoTinyML` = 28 B) | `0,018%` de 520 KB SRAM |
| **Latência Estimada (Xtensa LX6 @ 240 MHz + FPU)** | **`12 a 25 µs`** (56 MACs + 8 ReLU + 3 `expf`) | `< 0,0005%` do ciclo de 5 s |
| **Erro Máximo Absoluto Python (`f64`) vs. C++ (`f32`)** | **`5,0 × 10⁻⁷`** (`0.00000050`, 6/6 casos aprovados) | Paridade numérica exata |

### Casos de Referência Validados em C++ e Python

| Caso | Sem | $T$ ($^\circ\text{C}$) | $\Delta T$ ($^\circ\text{C}$) | $UR$ (%) | $\text{NH}_3$ (ppm) | $\text{CO}_2$ (ppm) | Classe Predita | Confiança Softmax |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| 1 | 4ª | `24,1` | `+0,1` | `62,0` | `6,5` | `1.050` | `CONFORTAVEL` | `99,98%` |
| 2 | 1ª | `32,2` | `+0,2` | `60,0` | `5,0` | `1.100` | `CONFORTAVEL` | `99,96%` |
| 3 | 5ª | `24,8` | `+2,8` | `61,0` | `8,5` | `1.200` | `ALERTA_BAIXO` | `98,71%` |
| 4 | 3ª | `26,4` | `-0,1` | `64,0` | `16,5` | `1.450` | `ALERTA_BAIXO` | `89,15%` |
| 5 | 6ª | `25,6` | `+5,1` | `82,0` | `14,0` | `1.600` | `ALERTA_CRITICO` | `100,00%` |
| 6 | 2ª | `25,0` | `-4,0` | `81,0` | `24,5` | `3.350` | `ALERTA_CRITICO` | `100,00%` |

---

## 7. Integração Segura com o Controle em Malha Fechada (Histerese + PWM + *Fail-Safe*)

No firmware [`avisense_oestepr.ino`](../firmware/avisense_oestepr/avisense_oestepr.ino), o gancho de compilação condicional já foi reservado no Ciclo 07 (`#define AVISENSE_ENABLE_TINYML 0` em [`config_setpoints.h`](../firmware/avisense_oestepr/config_setpoints.h)). A arquitetura de decisão adota o princípio de **governança híbrida com precedência determinística de segurança**:

1. **Camada 0 (Segurança Física — Prioridade Máxima):** Termostato mecânico de corte em $38\,^\circ\text{C}$, trava de software em $36\,^\circ\text{C}$, bloqueio de nebulização acima de $80\%\,UR$ e `ESTADO_FAIL_SAFE` em falha de sensor. O modelo TinyML **nunca** pode desabilitar essas proteções.
2. **Camada 1 (Malha Determinística):** Controle por histerese, ventilação mínima temporizada e rampa PWM (30%–100%) com proteção anti-curto-ciclo de 15 s nos relés.
3. **Camada 2 (Supervisor TinyML MLP 4–8–3):** Executa a cada ciclo de 5 s quando `g_sensores.temp_ur_ok == true`. Para filtrar transientes, exige **3 classificações consecutivas (15 s)** com `confianca >= 0.80f` antes de atuar como reforço preventivo:
   - Se a malha determinística ainda estiver em `ALERTA_NORMAL`, mas o TinyML sustentar `TINYML_ALERTA_CRITICO` (ex.: efeito sinérgico $\text{NH}_3 + \text{CO}_2 + UR$), eleva o alerta telemétrico para `ALERTA_ATENCAO`/`ALERTA_CRITICO` e garante patamar mínimo preventivo de exaustão PWM (`>= 65%`, respeitando o bloqueio de conflito com aquecimento).
   - Se o TinyML indicar `TINYML_ALERTA_BAIXO` sustentado, registra aviso preditivo na telemetria JSON/MQTT para o painel do produtor sem forçar chaveamento brusco de relés.

### Exemplo de Integração no Firmware (`AVISENSE_ENABLE_TINYML = 1`)

```cpp
// Em config_setpoints.h:
// #define AVISENSE_ENABLE_TINYML 1

#if AVISENSE_ENABLE_TINYML
#include "modelo_tinyml.h"

static uint8_t g_tinyml_critico_consec = 0;

void supervisionarComTinyML(
  const LeituraSensores& s,
  uint8_t semana_lote,
  EstadoAtuadores* desejado,
  DiagnosticoControle* diag
) {
  if (!s.temp_ur_ok || diag->fail_safe_ativo) {
    g_tinyml_critico_consec = 0;
    return;
  }

  ResultadoTinyML ml = tinymlClassificarAmbiente(
    s.temp_c, s.ur_pct, s.nh3_ppm, s.co2_ppm, semana_lote, s.co2_ok
  );

  if (ml.classe == TINYML_ALERTA_CRITICO && ml.confianca >= 0.80f) {
    if (g_tinyml_critico_consec < 255) g_tinyml_critico_consec++;
  } else {
    g_tinyml_critico_consec = 0;
  }

  // Atua como reforco preventivo apos 3 ciclos consecutivos (15 s)
  if (g_tinyml_critico_consec >= 3) {
    if (diag->nivel_alerta < ALERTA_ATENCAO) {
      diag->nivel_alerta = ALERTA_ATENCAO;
      diag->motivo = "TINYML_SINERGIA_RISCO";
    }
    if (desejado->exaustor_pwm_pct < 65 && !desejado->aquecimento) {
      desejado->exaustor_pwm_pct = 65;
      desejado->vent_minima = true;
    }
  }
}
#endif
```

---

## 8. Limitações Críticas e Protocolo de Validação em Campo (Onda 1)

1. **Deriva de domínio (*Domain Shift*):** o modelo atual aprendeu a fronteira de um gerador físico sintético. Em aviários reais do Oeste PR, a distribuição conjunta de $(T, UR, \text{NH}_3, \text{CO}_2)$ depende do tipo de cama (maravalha nova vs. reutilizada em 4–6 lotes), densidade de alojamento ($\text{aves/m}^2$) e vedação de cortinas.
2. **Sensibilidade à deriva do `MQ-135`:** como `nh3_ppm` possui peso elevado nas fronteiras de alerta, um `MQ-135` sem recalibração de $R_0$ no vazio sanitário (plano de manutenção do Ciclo 09) deslocará o Z-score da entrada $x_2$ e poderá induzir falsos alertas críticos.
3. **Ausência de `MH-Z19B` em nós econômicos:** quando `co2_estimado == true` (*fallback* em 900 ppm), o classificador fica cego para hipercapnia ($\text{CO}_2 > 3.000\text{ ppm}$). Em galpões comerciais (Nível 3), recomenda-se manter pelo menos 1 ou 2 sensores NDIR nos nós centrais (Zonas 1 e 2).
4. **Roteiro de retreinamento na Onda 1 (Medianeira/Matelândia):**
   - Coletar 1 lote completo (42 dias, janela de 5 min $\approx 12.096$ amostras/nó) com registro paralelo de técnico zootecnista / sensores de referência;
   - Rotular os períodos por comportamento térmico das aves (aglomeração por frio, ofegação/prostração por calor) e índices de qualidade do ar;
   - Reexecutar o pipeline `treinar_modelo_tinyml.py` com validação cruzada por lote (evitando autocorrelação temporal entre treino e teste) e regenerar `modelo_tinyml.h` via atualização OTA assinada.

---

## 9. Reprodução Local em 1 Comando

```bash
python tinyml/treinar_modelo_tinyml.py
```

O comando executa integralmente com Python 3 padrão (sem `pip install`), recalcula o modelo MLP 4–8–3 com `SEED = 20260429` e regenera `tinyml/metricas_tinyml_exemplo.json`, `tinyml/graficos/matriz-confusao-tinyml.svg` (com validação XML embutida) e `firmware/avisense_oestepr/modelo_tinyml.h`.
