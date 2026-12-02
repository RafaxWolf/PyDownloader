# MEMORY.md — Cómo trabajamos (memoria operativa)

**Proyecto:** YouTube PyDownloader — version actual Python 3.0 funcional (CLI, descarga YouTube + SoundCloud → convierte a mp3/wav/flac/ogg). 

**Estado:** la versión Python está terminada y se mantiene intacta como producción en `main`. Estamos **migrando a Node.js + TypeScript + React** siguiendo `MIGRATION.md`. No se toca el código Python salvo pedido explícito.

---

## Cómo nos manejamos

- **Idioma:** la conversación con el usuario es en español; responder en español.
- **Rol de este asistente:** investigar, planificar, verificar, tomar decisiones de arquitectura recomendadas y consensuadas. **NO escribir el código de la migración** — lo escribe el usuario.
- **Architecture "juntos":** grandes decisiones se discuten; los puntos de la fase 0 ya están **fijados** (ver abajo). Cambiarlos requiere avisar.
- La guía de la migración completa, con investigación y fases, vive en `MIGRATION.md`. Este archivo es solo la memoria operativa corta.

## Decisiones fijadas (fase 0, 2026-09-23)

| Tema | Decisión |
|---|---|
| Motor de descarga | **yt-dlp** único (YouTube + SoundCloud + TikTok), se elimina `pytubefix` |
| Integración yt-dlp | **`@choewy/yt-dlp`** (binario propio por plataforma, cero Python en runtime) |
| Backend | **Express 5** (2.5.2/a actual) |
| Frontend | **React + Vite (SPA)** + TanStack Query + React Router v7 |
| Package manager | **pnpm 12** + workspaces (`-F`, `workspace:*`, `approve-builds`) |
| ffmpeg | **del sistema**; requisito en README + check de entorno (sin auto-descarga) |
| CLI | target **`apps/cli`** liviano (refleja `app.py`), descartable |
| TikTok | dentro de **fase 3** (casi gratis con el motor único) |
| Git | branch **`Node`**, en **carpeta local separada**; `main` intacto |

## Workflow de Git (nunca lo pierdas de vista)

- Repo: `https://github.com/RafaxWolf/PyDownloader`.
- **Este directorio (Python) queda en `main` y NO se le hace `git checkout Node`.**
- La migración vive en `D:\rafa\Escritorio\THW Self-made Projects\PyDownloader-Node`, clon, branch `Node`, root del repo = proyecto Node/TS (los archivos Python se borran **solo ahí**).
- `MIGRATION.md` y `MEMORY.md` se conservan en ambas branches. `AGENTS.md` (del Python) quedará obsoleto en `Node`: reescribirlo al cierre de la fase 1.
- No hay merge `Node → main` hasta fase 8.

## Gotchas que se conocieron

- `tests/` tiene **credenciales reales** (SoundCloud/Tidal/Spotify) → NO viajan a la branch `Node`.
- Pnpm novato: config en `pnpm-workspace.yaml` (`.npmrc` solo auth/registry), `minimumReleaseAge` default 1 día, build-scripts bloqueados hasta `pnpm approve-builds`, deps estrictas.
- El yt-dlp moderno exige runtime JS para YouTube (cuadrado: Node). Fallback TikTok con device_id en `--extractor-args "tiktok:device_id=..."`.
- En el código Python: `sanitize_filename()` en `core/services/path_service.py` es la lógica de nombres a portar; mantener download/getFileName consistentes (gotcha AGENTS.md).

## Estado y siguiente paso

- [x] Fase 0 — decisiones fijadas
- [ ] **Fase 1 — Scaffold** (la hace el usuario): receta en `MIGRATION.md` §7-fase 1
- [ ] Fase 2 — Core puro
- [ ] Fase 3+ — según `MIGRATION.md`

**Checkpoint:** cuando el usuario termine el scaffold de la fase 1, revisar el esqueleto juntos antes de la fase 2.