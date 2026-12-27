# Handoff do Projeto — WEG SIW200H M050 W00 (Modo Backup 3D)

> **Escopo de engenharia vinculante (Montagem Limpa):** Este projeto documenta e anima exclusivamente a instalação do inversor híbrido **WEG SIW200H M050 W00** em **Modo Backup** com **1 bateria WEG HV** e cargas essenciais em **220 V** pela saída **EPS**. Por requisito explícito do projeto, **não há** transformador (`TRAFO 220V/127V`), **não há** `Smart Meter` (`CHNT DDSU666`), **não há** `TC/CT` e **não há** cabo `RS485`. A porta `E` (`METER`) permanece fechada e vedada.

---

## 1. Resumo Executivo e Estado Atual

Todos os entregáveis planejados estão **concluídos, testados e prontos para transferência**, consolidados nesta pasta (`/home/antigravity/siw200h_m050_3d/`) e espelhados no diretório de artefatos da conversa (`ART`).

- **Visualizadores 3D interativos (WebGL + fallback Canvas 2D automático + narração pt-BR):** widget compacto inline (`height: 290px`, `scrollHeight <= 450px`) e aplicativo em tela cheia com modo `?cinema=1` e exportadores `.GLB`/`.STL`/`.WebM` no cliente.
- **QA automatizado (Playwright em WebGL real):** **0 erros fatais**, layouts desktop e mobile verificados, variância de pixels validada e ausência de malhas proibidas confirmada (**56 malhas** inline / **76 malhas** tela cheia).
- **Vídeo MP4 narrado em português:** `H.264 / AAC`, `1280×720 @ 15 fps`, `155,14 s` (`2.328` quadros), `8,9 MB`, com efeitos sonoros sincronizados (`chime` no Passo 8 e clique de relé no Passo 10).
- **Manual técnico ilustrado em PDF:** exatamente **4 páginas A4** (`390 KB`), paleta WEG (`#00579d`), tabela consolidada (`Tab. 6.2`), 10 passos com 6 renders 3D, parâmetros `WEG PV CLOUD` e checklist final `[ ]`.
- **Modelos 3D CAD:** arquivos `.glb`, `.stl`, `.obj` e `.mtl` gerados para o inversor isolado, sistema híbrido de referência e **Modo Backup limpo** (`45` malhas, `6.772` triângulos).
- **Arquivo legado:** `weg_siw200h_m050_3d.html` e `WEG_SIW200H_M050_Sistema_Hibrido.*` representam o **Modo Híbrido completo** (referência com medidor/TC/trafo). Para entregas de **Modo Backup**, utilize sempre `*_backup*` / `*_Modo_Backup*`.

---

## 2. Arquitetura e Pipeline de Geração

```mermaid
flowchart LR
    PDFS["Fontes Oficiais WEG (Datasheet + Manual R1 + Guia Híbrido R1)"] --> PARAMS["Especificações Homologadas (Tab. 6.2 / Torques / LCD)"]
    PARAMS --> CAD["generate_siw200h_3d.py (CAD .GLB / .STL / .OBJ)"]
    PARAMS --> HTML["Visualizadores 3D (Inline + Tela Cheia ?cinema=1)"]
    PARAMS --> MD["guia_instalacao_siw200h_m050_backup.md"]
    HTML --> QA["test_3d_viewers.py (Playwright + with_server.py)"]
    QA --> RENDERS["Renders Limpos 1280x720 (scratch/render_*.png)"]
    HTML --> VIDEO["render_backup_video.py (espeak-ng + SFX + ffmpeg)"]
    VIDEO --> MP4["WEG_SIW200H_M050_Guia_Backup_3D.mp4 (H.264 / AAC)"]
    RENDERS --> PDFGEN["generate_backup_pdf.py (ReportLab Platypus A4)"]
    PDFGEN --> PDF["Guia_Instalacao_WEG_SIW200H_M050_Modo_Backup.pdf"]
```

---

## 3. Inventário de Arquivos (`./`)

| Arquivo | Tamanho | Papel no Projeto |
| :--- | ---: | :--- |
| `weg_siw200h_m050_backup_inline.html` | `55 KB` | Widget 3D inline compacto (`290px`, voz `Web Speech`) |
| `weg_siw200h_m050_backup_animado_3d.html` | `104 KB` | Visualizador 3D tela cheia (10 passos, `?cinema=1`, export `.WebM`/`.GLB`/`.STL`) |
| `WEG_SIW200H_M050_Guia_Backup_3D.mp4` | `8,9 MB` | Vídeo narrado pt-BR (`1280×720`, `15 fps`, `155,14 s`, `H.264/AAC`) |
| `Guia_Instalacao_WEG_SIW200H_M050_Modo_Backup.pdf` | `390 KB` | Manual técnico ilustrado A4 (4 páginas, 6 renders 3D, checklist) |
| `guia_instalacao_siw200h_m050_backup.md` | `12 KB` | Guia técnico textual em Markdown (Mermaid + checklist) |
| `generate_siw200h_3d.py` | `44 KB` | Gerador CAD (inversor isolado, híbrido e **Modo Backup limpo**) |
| `test_3d_viewers.py` | `13 KB` | Suíte QA Playwright (desktop/mobile, layout, pixels, atalhos, ARIA) + renders |
| `render_backup_video.py` | `14 KB` | Pipeline determinístico MP4 (`espeak-ng` + SFX + `ffmpeg`) |
| `generate_backup_pdf.py` | `30 KB` | Gerador PDF A4 de 4 páginas (`reportlab` Platypus) |
| `WEG_SIW200H_M050_Modo_Backup.{glb,stl,obj,mtl}` | `2,2 MB` total | Modelo CAD limpo Modo Backup (entrega principal) |
| `WEG_SIW200H_M050.{glb,stl,obj,mtl}` | `1,5 MB` total | Modelo CAD só inversor |
| `WEG_SIW200H_M050_Sistema_Hibrido.{glb,stl,obj,mtl}` | `2,3 MB` total | Modelo CAD híbrido *(legado / referência)* |
| `weg_siw200h_m050_3d.html` | `94 KB` | Visualizador Modo Híbrido *(legado / referência)* |

---

## 4. Parâmetros Técnicos Homologados (Fonte da Verdade)

| Grupo | Parâmetro Exato |
| :--- | :--- |
| **Inversor** | `SIW200H M050 W00` · `5,0 kW` · `434 × 418 × 185 mm` · `22 kg` · `IP65` · folga `300 mm` (5 lados) · inclinação máx. `±5°` |
| **Suporte / Trava** | 5× expansão `M6` (broca `8 mm`, prof. `≥ 50 mm`, torque **`9,0 N·m`**) · trava lateral `M5` (**`2,0 N·m`**) |
| **Aterramento PE** | Terminal `N` (inversor) + terminal terra (bateria HV), parafuso `M5` (**`2,0 N·m`**) |
| **Bateria HV (1 unid.)** | `80–480 V` LFP · máx. `40 A` · cabo **`8 AWG`** (`6 mm` decape) · `BAT+/BAT-` (porta `D` → `DC+/DC-`) · `BMS` (porta `K` → `PCS COM`) · **2× terminadores `H2` obrigatórios** em `LINK IN` e `LINK OUT` |
| **Strings FV** | `PV1` / `PV2` (`B` e `C`) · cabo solar **`12 AWG`** (`6 mm` decape) · `80–550 V` MPPT · `Voc < 600 V` · `16 A / MPPT` · **não** aterrar polos FV |
| **Quadro CA Limpo (Tab. 6.2)** | **`REDE` (borne `J`):** `8,0–10,0 mm²`, disjuntor **`63 A`**, plugue `2,0 ± 0,2 N·m` · **`EPS 220V` (borne `I`):** `6,0 mm²`, plugue `0,8 ± 0,1 N·m` / luva `2,5 ± 0,5 N·m` · corte ativos **`52,5 mm`**, corte `PE` **`55 mm`**, decape **`12 mm`** |
| **Energização Segura** | `1º` Manopla CC bateria `ON` → `2º` Botão `Power` (`3 s`, LEDs verdes `S` e `SOC`) → `3º` Interruptor CC inversor `ON` |
| **Parametrização LCD** | `OK 3 s` → `Português` → Data/Hora → `NBR-220_BR2022` → `CONFIG` (senha **`0000`**) → `BACKUP` *(requer firmware atualizado)* → `FORA DA REDE`: `MODO UPS (< 20 ms)` / `220 V` / `60 Hz` → `INICIAR` |
| **WEG PV Cloud** | `WorkMode = Backup` (ou `SelfUse` se s/ firmware) · `MinimumSoC-OnGrid = 100%` · `EpsOutput = UpsMode` (`60 Hz`, `220.0 V`) · `Meter1/CT1 = Disable` · `Meter2/CT2 = Disable` |
| **Portas firewall (se Wi-Fi falhar)** | `TCP/UDP` `10001–10005` e `14431–14435` (IPs do guia WEG: `8.209.80.124`, `47.91.86.144`, `47.254.142.98`, `8.211.20.96`, `47.254.159.190`, `8.209.79.219`, `8.209.116.72`) |

---

## 5. API Determinística do Motor 3D (`weg_siw200h_m050_backup_animado_3d.html`)

**Query Params:** `?cinema=1` (layout limpo `100vh` c/ barra de progresso), `?hud=0`, `?caption=0`, `?callout=0`, `?theme=light`.

```js
window.__setVideoFrame(stepIdx, stepTimeSec, {
  cinema: true,
  preview: false,
  overviewCam: false,
  showHud: true,
  showCaption: true,
  showCallout: true,
  lightTheme: false,
  progress: 0.5,
  yawOffset: 0.0,
  pitchOffset: 0.0,
  distOffset: 0.0,
  globalTimeSec: 0.0,
});
```

---

## 6. Runbook Operacional

```bash
ART=/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bbb6279d-622a-48e6-bcbb-99de1ba91707
PROJ=/home/antigravity/siw200h_m050_3d

# 1. Regerar modelos CAD
python3 "$PROJ/generate_siw200h_3d.py"

# 2. Validar sintaxe JS e ausência de malhas proibidas
node -e '
const fs = require("fs");
for (const f of ["weg_siw200h_m050_backup_inline.html", "weg_siw200h_m050_backup_animado_3d.html"]) {
  const html = fs.readFileSync(process.env.PROJ + "/" + f, "utf8");
  const scripts = [...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/gi)].map(m => m[1]).filter(s => s.trim());
  scripts.forEach(s => new Function(s));
  const code = scripts.join("\n").replace(/\/\/.*$/gm, "").replace(/\/\*[\s\S]*?\*\//g, "");
  const ids = [...code.matchAll(/add\(\s*[\x27"]([^\x27"]+)[\x27"]/g)].map(m => m[1]);
  const bad = ids.filter(id => /(trafo|meter|chnt|ddsu|rs485|\btc\b)/i.test(id));
  console.log(f, "meshes:", ids.length, "forbidden:", bad);
}
'

# 3. Rodar QA Playwright + gerar renders 1280x720 em $ART/scratch/
python3 /home/antigravity/.agents/skills/webapp-testing/scripts/with_server.py \
  --server "python3 -m http.server 8781 --directory $ART --bind 127.0.0.1" \
  --port 8781 --timeout 30 \
  -- python3 "$PROJ/test_3d_viewers.py" --base-url http://127.0.0.1:8781

# 4. Regerar Manual PDF (4 páginas A4)
python3 "$PROJ/generate_backup_pdf.py"

# 5. Regerar Vídeo MP4 (1280x720 @ 15 fps)
python3 "$PROJ/render_backup_video.py"
```

---

## 7. Decisões Técnicas e Armadilhas Resolvidas

- **WebGL + fallback 2D:** chamar `gl.disableVertexAttribArray(locM.aNrm)` e `aUv` antes de `progL` evita `GL_INVALID_OPERATION`; trocar o elemento `<canvas>` antes de `getContext('2d')` no fallback.
- **Regras `generative_ui` / Tailwind v4:** sem `:root` / `:where(:root)` local; usar `bg-[var(--card)]` sólido (sem `/90`, `/92`, `/95`); widget inline sem `h-full`/`100vh`, `scrollHeight <= 450px` (`386 px` desktop, `437 px` mobile).
- **ReportLab / WinAnsi:** usar `<super>2</super>` em `Paragraph` e `->`/`>=`/`<=` no lugar de glifos Unicode sem suporte em Helvetica.
- **Manual PDF WEG:** decodificação com deslocamento `chr(ord(c) + 29)` para códigos `14..97`.
- **Sincronia entre pastas:** os scripts Python leem `ART` como origem dos HTMLs e renders (`scratch/`). Se editar HTMLs em `PROJ`, copie-os para `ART` antes de rodar QA/vídeo/PDF.

---

## 8. Próximos Passos Sugeridos

1. Publicar `/home/antigravity/siw200h_m050_3d` em um repositório GitHub (com `.gitignore` para `__pycache__/`).
2. Opcional: trocar `espeak-ng` em `render_backup_video.py` por voz neural pt-BR mantendo a sincronia de SFX e quadros.
3. Opcional: criar variante paralela de 2–4 baterias HV sem alterar a cena limpa de 1 bateria + 2× `H2`.
4. Se houver demanda futura por cargas `127 V`, inserir transformador isolador `220V/127V` exclusivamente após a saída `EPS`.
