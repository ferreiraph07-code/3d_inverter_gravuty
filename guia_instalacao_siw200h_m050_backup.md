# Guia de Instalação e Comissionamento — WEG SIW200H M050 W00 (Modo Backup)

> [!IMPORTANT]
> **Escopo desta instalação:** Sistema **Modo Backup com 1 bateria WEG de alta tensão (HV)** alimentando exclusivamente cargas essenciais em **220 V** pela saída **EPS**. Por opção de projeto, esta montagem **não utiliza transformador (TRAFO 220V/127V)** e **não utiliza multimedidor (Smart Meter CHNT DDSU666), TC ou cabo RS485**.

Este guia acompanha exatamente a mesma sequência dos **10 passos** da animação 3D narrada ([weg_siw200h_m050_backup_animado_3d.html](file:///home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bbb6279d-622a-48e6-bcbb-99de1ba91707/weg_siw200h_m050_backup_animado_3d.html)).

---

## 1. Arquitetura Limpa do Sistema (Sem Trafo e Sem Smart Meter/TC)

```mermaid
flowchart TB
    PV["Arranjos FV (PV1 / PV2)<br/>12 AWG · Voc &lt; 600 V"] -->|"Conectores MC4 Azuis (B, C)"| INV["WEG SIW200H M050 W00<br/>5 kW · 434×418×185 mm · IP65"]
    BAT["Bateria WEG HV (1 unid.)<br/>2× Plugues H2 em LINK IN/OUT"] <-->|"BAT+/- 8 AWG (D) · BMS (K)"| INV
    REDE["Rede Pública 220 V / 60 Hz"] -->|"Disjuntor REDE 63 A<br/>8–10 mm²"| INV
    INV -->|"Saída EPS 220 V (I)<br/>6,0 mm² · UPS &lt; 20 ms"| EPS["Disjuntor EPS 220 V<br/>Cargas Essenciais 220 V"]
    INV -.->|"PE M5 (2,0 N·m)"| TERRA["Aterramento PE"]
    BAT -.->|"PE M5 (2,0 N·m)"| TERRA
```

---

## 2. Tabela Consolidada de Cabos, Disjuntores e Torques

Valores extraídos diretamente do Manual Oficial **SIW200H (M030–060) W00 R1** (Seções 5.3 e 6.1–6.4, **Tabela 6.2 — com uso da função EPS**) e do Guia de Instalação e Configuração Modo Híbrido R1.

| Circuito / Fixação | Bitola / Elemento | Decapagem / Corte | Proteção / Torque | Observação |
| :--- | :--- | :--- | :--- | :--- |
| **Suporte de parede** | 5× parafusos expansão **M6** | Furo broca **8 mm**, prof. **≥ 50 mm** | **9,0 N·m** | 3 furos superiores, 2 inferiores |
| **Trava do inversor no suporte** | Parafuso lateral **M5** | — | **2,0 N·m** | Travar após encaixar nas 2 ranhuras |
| **Aterramento PE (Inversor e Bateria)** | Cabo PE com terminal crimpado | — | Parafuso **M5 — 2,0 N·m** | Terminal `N` (dir. inversor) + terra bateria |
| **Strings FV (`PV1` / `PV2`)** | Cabo solar **12 AWG** | **6 mm** descascados | Máx. **600 Voc**, **16 A / MPPT** | **Nunca** aterrar polo `+` ou `-` do FV |
| **Bateria (`BAT+` / `BAT-`)** | Cabo **8 AWG** | **6 mm** descascados | **40 A máx.** (80–480 V LFP) | Conectores azuis `D` → `DC+` / `DC-` |
| **Comunicação BMS** | Cabo BMS/CAN dedicado | Plugue RJ45 à prova d'água | Clique de travamento | Porta `K` (`BMS`) → `PCS COM` bateria |
| **Entrada/Saída CA — `REDE`** | Cabo **8,0 – 10,0 mm²** *(Tab. 6.2)* | Corte **52,5 mm** (PE **55 mm**) · decape **12 mm** | Disjuntor **63 A** · **2,0 ± 0,2 N·m** | Sem Smart Meter e sem TC |
| **Saída Backup — `EPS 220V`** | Cabo **6,0 mm²** *(Tab. 6.2)* | Corte **52,5 mm** (PE **55 mm**) · decape **12 mm** | Terminal **0,8 ± 0,1 N·m** / Luva **2,5 ± 0,5 N·m** | Exclusivo para cargas **220 V** |

> [!WARNING]
> **Por que não ligar cargas 127 V aqui?** A saída `EPS` do SIW200H M050 W00 opera **exclusivamente em 220 V**. Caso surja necessidade futura de cargas 127 V, será obrigatório adicionar um transformador 220V/127V na saída EPS (nunca utilizar uma fase com o neutro direto da rede CA).

---

## 3. Passo a Passo de Instalação e Comissionamento (10 Passos)

### Passo 1 — Local, Folgas de 300 mm e Suporte na Parede
- Instale em parede sólida (tijolo maciço ou concreto), com inclinação máxima de **±5°**.
- Evite exposição direta à luz solar, chuva, poeira excessiva, áreas inflamáveis ou altitude acima de **2000 m**. Temperatura ambiente permitida: **-25 °C a +60 °C**.
- Garanta folga mínima de **300 mm** em **todas** as direções (esquerda, direita, acima, abaixo e frente).
- Posicione o suporte metálico, marque os **5 furos**, perfure com broca de **8 mm** (mínimo **50 mm** de profundidade), insira as buchas e aperte os **5 parafusos M6** com **9,0 N·m**.

### Passo 2 — Encaixe e Travamento do Inversor SIW200H M050
- Com auxílio adequado (equipamento pesa **22 kg**), erga o inversor pelas alças laterais embutidas.
- Encaixe as duas barras traseiras nas duas ranhuras superiores do suporte e abaixe suavemente até assentar.
- Fixe a trava lateral com o parafuso **M5** aplicando **2,0 N·m**.

### Passo 3 — Aterramento PE do Inversor e da Bateria
- Posicione a bateria WEG HV no local definitivo (abaixo e à esquerda do inversor, mantendo área ventilada).
- Crimpe os terminais olhal nos cabos de aterramento verde-amarelo.
- Aperte o cabo de terra no terminal **`N`** (lateral direita do inversor) e no **terminal de terra da bateria** (lado direito e/ou esquerdo), ambos com parafuso **M5** e torque de **2,0 N·m**.

### Passo 4 — Plugues Terminadores `H2` na Bateria (Obrigatório para 1 Unidade)
- Na **lateral esquerda** da bateria, confirme que a **manopla CC está em `OFF`**.
- Insira os **2 plugues terminadores `H2`** fornecidos nas portas **`LINK IN`** e **`LINK OUT`**, rosqueando as porcas de vedação.
- > [!IMPORTANT]
  > Em sistemas com **apenas 1 bateria**, os dois terminadores `H2` são **obrigatórios** para fechar o laço de comunicação interna entre bateria e inversor.

### Passo 5 — Conexão de Potência CC (`8 AWG`) e BMS da Bateria
- Mantenha o interruptor CC do inversor em **`OFF`**.
- Decape **6 mm** dos cabos **`8 AWG`**, crimpe os pinos e encaixe nos conectores azuis até ouvir o **"clique"**.
- Ligue **`BAT+`** (vermelho) da porta **`D`** do inversor ao borne **`DC+`** azul na lateral direita da bateria.
- Ligue **`BAT-`** (preto) da porta **`D`** do inversor ao borne **`DC-`** azul na lateral direita da bateria.
- Ligue o cabo de comunicação **`BMS`** da porta **`K`** do inversor à porta **`PCS COM`** da bateria.

### Passo 6 — Conexão dos Arranjos Fotovoltaicos (`PV1` e `PV2`)
- Confirme novamente que o **Interruptor CC (`A`)** do inversor está em **`OFF`**.
- Utilize cabo solar **12 AWG** com **6 mm** descascados nos conectores MC4 azuis **`B` (`PV1` / MPPT 1)** e **`C` (`PV2` / MPPT 2)**.
- Verifique com multímetro:
  - Polaridade correta (`+` e `-`).
  - Tensão de circuito aberto (**`Voc`**) inferior a **600 V** (faixa MPPT: **80–550 V**).
  - Não existe continuidade nem aterramento entre polos FV e terra.

### Passo 7 — Quadro CA Limpo: Saída `EPS 220V` e `REDE 220V`
- Utilize um quadro CA dedicado contendo apenas o **Disjuntor EPS 220 V** (cargas essenciais) e o **Disjuntor REDE 220 V — 63 A** (sem Smart Meter, sem TC e sem TRAFO).
- Mantenha ambos os disjuntores **desligados** durante a montagem.
- Prepare as pontas dos cabos CA: corte os condutores ativos em **52,5 mm** e o condutor **PE** em **55 mm**; remova **12 mm** de isolamento.
- **Saída `EPS` (borne `I`):** cabo **6,0 mm²**; aperte os parafusos internos do plugue com **0,8 ± 0,1 N·m** e a porca de travamento com **2,5 ± 0,5 N·m**. Encaixe na posição `LOCK`.
- **Conexão `REDE` (borne `J`):** cabo **8,0–10,0 mm²** ligado ao disjuntor bipolar **63 A**; aperte os parafusos internos do plugue com **2,0 ± 0,2 N·m** e trave a luva rosqueada.
- Mantenha a tampa da porta **`E` (`METER/CT/RS485`)** fechada e vedada (não utilizada nesta configuração).

### Passo 8 — Sequência Segura de Energização
1. Na **lateral esquerda da bateria**, gire a **manopla CC** para a posição **`ON`**.
2. Na **lateral direita da bateria**, pressione e segure o **botão Power por 3 segundos** até o anel LED azul acender e os **LEDs verdes `S` e `SOC`** estabilizarem.
3. No **inversor**, gire o **Interruptor CC (`A`)** para **`ON`** (mantendo ainda o disjuntor CA desligado até concluir a parametrização).
4. Aguarde a inicialização do display LCD e do stick Wi-Fi (`F`).

### Passo 9 — Parametrização no LCD (e Opcional no WEG PV CLOUD)

**No painel LCD frontal do inversor:**
1. Segure o botão **`OK` (✓) por 3 segundos** para entrar na configuração inicial.
2. **Idioma:** selecione **`PORTUGUÊS`** e confirme com **`OK`**.
3. **Data & Hora:** ajuste dia, mês, ano, hora e minuto com as setas `↑` / `↓` e confirme cada campo com **`OK`**.
4. **Segurança (Norma):** selecione **`NBR-220_BR2022`** e confirme com **`OK`**.
5. Acesse **`CONFIG`** (senha padrão: **`0000`**).
6. Em **`MODO DE TRABALHO` → `SELEÇÃO MODO`:** selecione **`BACKUP`**.
   - *Nota:* o item `BACKUP` aparece no LCD quando o inversor está com **firmware atualizado**.
7. Retorne ao menu **`CONFIG` → `FORA DA REDE`**:
   - **`SAÍDA EPS`:** **`MODO UPS`** (tempo de comutação **< 20 ms**; *o Modo EPS convencional leva alguns segundos*).
   - **`FREQUÊNCIA`:** **`60 Hz`**.
   - **`TENSÃO`:** **`220 V`**.
8. Retorne a **`CONFIG` → `INICIAR/PARAR`** e selecione **`INICIAR`**.
9. Por fim, **ligue o Disjuntor CA `REDE 63 A`** e o **Disjuntor `EPS 220V`**.

**Ajustes equivalentes no portal WEG PV CLOUD *(opcional, se usar Wi-Fi)*:**
- Conecte o stick Wi-Fi pelo app **WEG PV CLOUD** (Bluetooth ligado → ícone Wi-Fi → *Rede de distribuição local* → *Configuração única* → ler QR Code do stick).
- Em `Configuração remota`:
  - `WorkModeParameters` → **`WorkMode` = `Backup`** *(ou `SelfUse` se o firmware não exibir `Backup`)*.
  - `BasicParameters2` → **`MinimumSoC-OnGrid` = `100%`** (garante que a bateria só descarregue na falta de energia CA).
  - `BasicParameters2` → **`EpsOutput` = `UpsMode`**, **`EpsFrequencySelect` = `60Hz`**, **`EpsRatedVoltage` = `220.0 V`**.
  - `BasicParameters1` → **`Meter1/CT1` = `Disable`** e **`Meter2/CT2` = `Disable`** (pois não há medidor/TC instalado).
- *Caso o Wi-Fi não conecte por firewall:* liberar **TCP/UDP** nas portas **`10001–10005`** e **`14431–14435`** para os IPs documentados no guia WEG (`8.209.80.124`, `47.91.86.144`, `47.254.142.98`, `8.211.20.96`, `47.254.159.190`, `8.209.79.219`, `8.209.116.72`).

### Passo 10 — Operação e Teste Final de Queda de Rede (`< 20 ms`)
1. Com a rede normal (`220 V`), verifique que o LED verde do inversor está aceso, a bateria está carregando/em 100% e as cargas conectadas ao **`EPS 220V`** estão energizadas.
2. **Desligue manualmente o disjuntor `REDE 63 A`** simulando uma falta de energia da concessionária.
3. Confirme que:
   - A comutação ocorre em **< 20 ms** (cargas críticas 220 V permanecem ligadas sem desligar).
   - O LED azul de bateria permanece aceso e a alimentação é assumida pela bateria WEG HV (+ FV disponível).
4. Religue o disjuntor `REDE 63 A` e confirme o retorno estável à operação conectada à rede.

---

## 4. Checklist Rápido de Conferência Final

- [ ] Folga mínima de **300 mm** nos 5 lados e parede dentro de **±5°**.
- [ ] **5× M6** no suporte (`9,0 N·m`) + trava lateral **M5** (`2,0 N·m`).
- [ ] Aterramento **PE** no inversor (`N`) e na bateria (`M5`, `2,0 N·m`).
- [ ] **2 plugues `H2`** devidamente travados em `LINK IN` e `LINK OUT` na bateria.
- [ ] Cabos **`BAT+`/`BAT-` (`8 AWG`)** com polaridade correta e **`BMS`** conectado em `PCS COM`.
- [ ] Strings **`PV1`/`PV2` (`12 AWG`)** abaixo de **600 Voc** e **sem** aterramento dos polos CC.
- [ ] Quadro CA limpo com **`REDE 8–10 mm²` (`63 A`)** e **`EPS 6,0 mm²`** (apenas cargas **220 V**).
- [ ] `NBR-220_BR2022`, **`BACKUP`**, **`MODO UPS (< 20 ms)`**, **`220 V`**, **`60 Hz`** e **`INICIAR`** confirmados.
- [ ] Teste de desligamento do disjuntor `REDE 63 A` validado sem queda das cargas essenciais 220 V.
