# WEG SIW200H M050 W00 — Guia 3D Modo Backup (`3d_inverter_gravuty`)

Projeto completo de visualização, documentação técnica, vídeo 3D narrado e modelos CAD para instalação do inversor híbrido **WEG SIW200H M050 W00** em **Modo Backup** com **1 bateria WEG de alta tensão (HV)** e saída **EPS 220 V** exclusiva (**sem** transformador `220V/127V`, **sem** Smart Meter `CHNT DDSU666`, **sem** `TC/CT` e **sem** cabo `RS485`).

---

## Principais Entregáveis

| Arquivo | Descrição |
| :--- | :--- |
| `weg_siw200h_m050_backup_animado_3d.html` | Visualizador 3D interativo em tela cheia (10 passos, narração pt-BR, modo `?cinema=1`, exportação `.WebM`/`.GLB`/`.STL`) |
| `weg_siw200h_m050_backup_inline.html` | Widget 3D compacto (`290px` de palco, acessível, fallback Canvas 2D automático) |
| `WEG_SIW200H_M050_Guia_Backup_3D.mp4` | Vídeo 3D narrado em português (`1280×720 @ 15 fps`, `155,14 s`, `H.264/AAC`) |
| `Guia_Instalacao_WEG_SIW200H_M050_Modo_Backup.pdf` | Manual técnico ilustrado em A4 (4 páginas, Tabela 6.2, fluxos LCD/PV Cloud e checklist) |
| `guia_instalacao_siw200h_m050_backup.md` | Guia de instalação e comissionamento em Markdown |
| `WEG_SIW200H_M050_Modo_Backup.{glb,stl,obj,mtl}` | Modelo CAD limpo Modo Backup |
| `WEG_SIW200H_M050.{glb,stl,obj,mtl}` | Modelo CAD apenas do inversor |
| `HANDOFF.md` | Documentação técnica completa, API `window.__setVideoFrame`, runbook de QA/build e próximos passos |

---

## Scripts de Automação

- `generate_siw200h_3d.py` — Geração procedural das malhas CAD (`.glb`, `.stl`, `.obj`, `.mtl`).
- `test_3d_viewers.py` — Suíte de QA visual/interativo com Playwright (desktop, mobile e renders `1280×720`).
- `render_backup_video.py` — Pipeline determinístico quadro a quadro (`?cinema=1` + `espeak-ng` pt-BR + SFX + `ffmpeg`).
- `generate_backup_pdf.py` — Geração do manual PDF de 4 páginas via `reportlab`.

Veja instruções detalhadas de execução e transferência para novas sessões em [`HANDOFF.md`](./HANDOFF.md).
