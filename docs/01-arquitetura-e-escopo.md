# 01 — Arquitetura, Escopo e Referencial Catalogado (AviSense-OestePR)

## 1. Alinhamento com o PPGTCA e a Disciplina TCA29

O **Programa de Pós-Graduação em Tecnologias Computacionais para o Agronegócio (PPGTCA)** da **UTFPR — Câmpus Medianeira** tem caráter interdisciplinar, unindo computação aplicada, sistemas embarcados, análise de dados e demandas reais da produção agrícola e agroindustrial.

Na disciplina **TCA29 – Métodos Analíticos Instrumentais e Sensores Aplicados ao Monitoramento Agroambiental**, o foco não é apenas "conectar um sensor a uma placa", mas compreender:
- O **princípio físico/químico** de medição de cada transdutor;
- Os limites de **resolução do conversor analógico-digital (ADC)**, ruído, linearidade e barramentos digitais (**I2C**, **1-Wire**, **UART**);
- A **curva de calibração** frente a um método ou instrumento de referência (regressão linear, coeficiente de determinação $R^2$, barra de erro e repetibilidade);
- A **compensação de variáveis interferentes** (por exemplo, corrigir leituras sensíveis à temperatura e umidade relativa);
- O fechamento do sistema em **malha fechada** e **monitoramento remoto (IoT)** com custo compatível à realidade do produtor rural.

---

## 2. O Problema Real na Avicultura de Corte e Postura

A produção avícola moderna opera em alta densidade de alojamento e ciclos curtos (cerca de 42 dias no frango de corte), tornando as aves extremamente vulneráveis a desvios microclimáticos:

| Variável Crítica | Impacto Zootécnico / Econômico | Faixa Típica de Interesse |
| :--- | :--- | :--- |
| **Temperatura do ar ($T$)** | Estresse calórico reduz consumo de ração e causa mortalidade; frio na 1ª semana eleva gasto energético e refugagem | $32\,^\circ\text{C}$ (1ª sem.) até $20\text{–}24\,^\circ\text{C}$ (6ª sem.) |
| **Umidade relativa ($UR$)** | Baixa UR gera poeira e problemas respiratórios; alta UR impede dissipação de calor e umedece a cama | $50\%\text{–}70\%$ |
| **Índice de Temperatura e Umidade (ITU)** | Indicador combinado de estresse térmico que orienta ventilação e nebulização | Conforto abaixo de ~74–78 (varia por idade) |
| **Amônia ($\text{NH}_3$)** | Gás tóxico gerado pela cama de frango; lesiona trato respiratório, córnea e piora conversão alimentar | Ideal $< 10\text{ ppm}$; alerta $\ge 20\text{ ppm}$; crítico $\ge 25\text{ ppm}$ |
| **Dióxido de carbono ($\text{CO}_2$)** | Acumula-se em dias frios quando o galpão é fechado; exige ventilação mínima | Ideal $< 2.500\text{ ppm}$; alerta $\ge 3.000\text{ ppm}$ |
| **Luminosidade (lux / fotoperíodo)** | Regula ritmo circadiano, consumo de ração e bem-estar | $5\text{–}25\text{ lux}$ conforme fase do lote |
| **Consumo de água e nível de ração** | Queda abrupta de consumo é o primeiro sinal precoce de doença ou falha mecânica nos comedouros/bebedouros | Monitoramento contínuo diário |

Controladores comerciais fechados para aviários (*Dark House* ou túnel climatizado) frequentemente custam dezenas de milhares de reais e possuem manutenção proprietária, dificultando a adoção por **pequenos e médios avicultores** ou a instrumentação de múltiplos pontos internos para mapear microambientes.

---

## 3. Arquitetura Técnica de Referência (5 Camadas)

O projeto **AviSense-OestePR** adota uma arquitetura modular de baixo custo, projetada para operar tanto em bancada didática (1 nó) quanto em galpões comerciais (múltiplos nós sem fio):

### Camada 1 — Sensoriamento e Condicionamento de Sinal
- **Ambiência térmica e pressão:** `BME280` (I2C, $3{,}3\text{ V}$) — substitui o `DHT11` por maior exatidão, estabilidade e barramento digital padrão.
- **Qualidade do ar (gases):** `MQ-135` (amônia/gases) com **divisor resistivo** ($5\text{ V} \to 3{,}3\text{ V}$) para proteção do ADC do ESP32 e **compensação de $T$/$UR$**, além da opção de `MQ-137` (mais seletivo a $\text{NH}_3$) e `MH-Z19B` (NDIR específico para $\text{CO}_2$).
- **Luminosidade:** `BH1750` (I2C, saída direta em lux) ou `LDR` com divisor de tensão (para contraste didático com TCA29).
- **Manejo auxiliar (módulo expansível):** `HC-SR04` com compensação térmica para nível de silo de ração, `YF-S201` para vazão de água e `HX711` + célula de carga para balança/amostragem.

### Camada 2 — Processamento Embarcado e Controle em Malha Fechada
- **Microcontrolador:** `ESP32 DevKit v1` (dual-core, Wi-Fi/Bluetooth/ESP-NOW nativos, PWM por hardware e custo reduzido).
- **Pré-processamento embarcado:** descarte de leituras espúrias, média móvel, conversão física com coeficientes de calibração e compensação térmica.
- **Estratégia de controle:** tabela de *set-points* por semana de vida da ave + controle por **histerese** (evitando chaveamento excessivo de relés) + controle gradual **PWM** para ventilação + suporte a classificação embarcada leve (**TinyML** inspirada no *Avi-Sense ViewFarm*).

### Camada 3 — Atuação e Segurança (Fail-Safe)
- Módulo relé optoacoplado (ex.: 4 canais, bobina $5\text{ V}$, acionamento isolado) para **ventilação mínima**, **nebulização**, **aquecimento** e **iluminação**.
- Estágio de potência com **MOSFET** / inversor controlado por PWM para modulação gradual de exaustores/ventiladores.
- **Modo fail-safe:** em caso de falha de leitura de sensor ou perda de rede, o nó local mantém a rotina de controle autônoma com limites de segurança.

### Camada 4 — Comunicação Rural e IoT
- **Dentro do galpão:** `ESP-NOW` (baixa latência, sem roteador, pacotes curtos) entre nós distribuídos ao longo do comprimento do aviário (ex.: entrada de ar, centro, exaustão).
- **Galpão → Sede / Nuvem:** Wi-Fi local (MQTT/HTTP) ou enlace `LoRa 915 MHz` (quando o aviário fica a centenas de metros/quilômetros da sede sem Wi-Fi).

### Camada 5 — Telemetria, Dashboard IoT e Análise Analítica
- **Dashboard Web (`docs/index.html`):** visualização de KPIs, ITU calculado, séries temporais, estado dos atuadores, alertas críticos e abas técnicas de circuitos/calibração.
- **Camada analítica (Python):** rotinas reproduzíveis para ajuste de curvas de calibração, cálculo de $R^2$, erro relativo e avaliação experimental (Ambiente Controlado vs. Não Controlado).

---

## 4. Requisitos do Sistema

| Tipo | Código | Requisito | Critério de Verificação |
| :--- | :---: | :--- | :--- |
| Funcional | RF01 | Medir $T$, $UR$, $\text{NH}_3$, $\text{CO}_2$, luminosidade e calcular ITU | Leitura contínua a cada 5–10 s |
| Funcional | RF02 | Acionar ventilação mínima, exaustão PWM, nebulização e luz automaticamente | Regras por semana do lote + histerese |
| Funcional | RF03 | Publicar telemetria JSON para dashboard IoT e gerar alertas críticos | Visualização em tempo real e histórico 24h |
| Analítico | RA01 | Aplicar curvas de calibração com regressão linear e compensação T/UR | $R^2 \ge 0{,}90$ nos ensaios de bancada |
| Não funcional | RNF01 | Baixo custo por nó sensor (acessível a pequenos/médios produtores) | Meta abaixo de R$ 250–350 por nó sensor básico |
| Não funcional | RNF02 | Operação autônoma offline (*fail-safe*) se a internet cair | Controle local mantido no ESP32 |

---

## 5. Catálogo Consolidado das 11 Referências Científicas Base

Todas as 11 obras abaixo foram verificadas em repositórios oficiais e periódicos acadêmicos brasileiros:

1. **Referência Principal — [Avi-Sense ViewFarm: automação dos parâmetros ambientais de um aviário de galinhas de postura](https://teses.usp.br/teses/disponiveis/74/74134/tde-25042025-101130/pt-br.html)** (Dissertação, USP/FZEA, 2024 — Pablo Alfredo Rituay Trujillo): BME280 + MQ-135 calibrado com fezes de aves, ESP32 + ESP-NOW + Raspberry Pi 4, TinyML (92% acurácia), relé/PWM, Node-RED e ThingSpeak, com validação AC vs. ANC.
2. **[Monitoramento e controle da amônia no ambiente de alojamento de frangos de corte utilizando o Aerem NH3 Controller](https://repositorio.unesp.br/entities/publication/9e4ac2a6-234d-4344-8481-e5da4101d650)** (Dissertação, UNESP/FCA, 2021 — Jayme de Campos Junior): monitoramento e controle embarcado de amônia em frangos de corte.
3. **[Desenvolvimento de infraestrutura IoT para monitoramento das condições ambientais na avicultura](https://repositorio.unesp.br/entities/publication/8385654a-8a9b-4ad1-bc85-018d14ee6dd4)** (Dissertação, UNESP, 2025 — Geovane Yuji Aparecido Sakata): arquitetura IoT voltada a pequenos e médios produtores com restrição de conectividade.
4. **[Desenvolvimento de sistema automatizado de monitoramento de ambientes de produção animal, utilizando uma rede de sensores sem fio](https://teses.usp.br/teses/disponiveis/74/74134/tde-01062016-102252/pt-br.html)** (Dissertação, USP/FZEA, 2016 — Marcelo Eduardo de Oliveira): rede de sensores sem fio (ZigBee) para mapear microambientes em aviários.
5. **[Automação microcontrolada da ventilação mínima em uma granja de frangos de corte a partir de sensores de amônia e dióxido de carbono](https://portaldeinformacao.utfpr.edu.br/Record/riut-1-39417/Details)** (TCC, UTFPR, 2026 — Guilherme Timbola): controle automático de ventilação mínima por sensores de $\text{NH}_3$ e $\text{CO}_2$.
6. **[Projeto de automação de baixo custo para um aviário baseado em internet das coisas](https://portaldeinformacao.utfpr.edu.br/Record/riut-1-37113/Details)** (TCC, UTFPR, 2025 — Marcio Mateus Zafalon Herreira): ESP32, DHT11, luz e gases com regras por fase do lote.
7. **[Desenvolvimento de uma arquitetura IOT para sensoriamento de aviários](https://repositorio.utfpr.edu.br/items/2a37e958-ff80-49fb-a115-1b811181036a)** (TCC, UTFPR, 2022 — Eduardo Lino Ximenes e Matheus Biaggio Chweszczuk): ESP32 para temperatura, umidade e luminosidade com nuvem e app móvel.
8. **[Sistema de monitoramento de baixo custo para galpões avícolas de pequeno porte utilizando IoT](https://forscience.ifmg.edu.br/index.php/forscience/pt_BR/article/view/1116)** (Artigo, ForScience/IFMG, 2022 — Carlos Renato Borges dos Santos e Eleyde Pereira Carvalho Borges): enlace LoRa de longo alcance + display local + internet para pequenos galpões.
9. **[Avaliação da propagação de sinais de radiofrequência para tecnologia Zigbee em granja de frango de corte](https://www.scielo.br/j/rbeaa/a/HSW4gH9DvN4CXtfDqdtPwKv/?lang=pt)** (Artigo, Agriambi/SciELO, 2011 — Eduardo F. Nunes, Nelson L. Cappelli e Claudio K. Umezu): validação de propagação RF em galpão avícola comercial real.
10. **[Automação de baixo custo da iluminação artificial para aves de corte](https://downloads.editoracientifica.com.br/articles/220207607.pdf)** (Artigo/Capítulo, Open Science Research II / UFMT, 2022 — Pedro Hurtado de Mendoza Borges et al.): automação de fotoperíodo com Arduino e sensor de luminosidade.
11. **[Sistema de monitoração alimentar de animais em IoT](https://repositorio.ufsc.br/bitstream/handle/123456789/248659/TCC.pdf?sequence=1&isAllowed=y)** (TCC, UFSC, 2023 — Gean Carlos Nunes): monitoramento IoT do manejo alimentar de aves voltado a pequenos produtores.
