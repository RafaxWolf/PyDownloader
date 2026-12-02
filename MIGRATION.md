# Plan de migración: Python → Node.js + TypeScript + React

**Fecha:** 2026-09-23 · **Estado:** propuesta (arquitectura por decidir juntos, código a cargo del usuario)

## 1. Objetivo

Migrar el descargador actual (CLI en Python con Flask-stub) a un stack Node.js + TypeScript con backend API y frontend React, para no tener que reimplementar todo cuando se agregue la UI. El backend debe reproducir el comportamiento del CLI actual y estar listo para sumar TikTok.

Motivación explícita del usuario: migrar ahora con toda la funcionalidad actual, en vez de reimplementar después.

## 2. Inventario actual (qué migrar)

| Módulo | Qué hace | Destino en Node/TS |
| --- | --- | --- |
| `app.py` | CLI interactivo, 3 opciones (descargar, buscar, salir), orquesta download→convert→delete | Se reemplaza por API server (y opcionalmente un `cli/` TS) |
| `core/providers/youtube_provider.py` | `pytubefix` `client="WEB_MUSIC"`, `get_audio_only()`, listado de streams (itag/mime/abr) | Provider YouTube vía **yt-dlp** (único motor) |
| `core/providers/soundcloud_provider.py` | `yt_dlp` con `FFmpegExtractAudio` | Provider SoundCloud vía **yt-dlp** (mismo activo) |
| `core/providers/base_provider.py` | ABC `supports`/`download`/`search` | Interface `Provider` en `packages/core` |
| `core/services/provider_resolver.py` | Mapea URL → provider por `supports()` | `resolveProviderByUrl()` |
| `core/services/converter_resolver.py` | Mapea formato → converter por `supports()` | `resolveConverterByFormat()` |
| `core/services/path_service.py` | `verify_path`, `existing_path`, `sanitize_filename` (chars inválidos Windows, puntos finales, nombres reservados) | `sanitizeFilename()` + `path` utils en `packages/core` |
| `core/converters/{mp3,wav,flac,ogg}_converter.py` | pydub → ffmpeg con params: mp3 `libmp3lame -q:a 2`, flac `-ar 44100 -sample_fmt s16 -compression_level 8`, ogg `libvorbis` | `Converter` con **fluent-ffmpeg/ffmpeg** (mismos params) |
| `core/utils/audio_converter.py`, `thumbnail_scrapper.py` | helpers que no se usan desde `app.py` | Portar solo si aportan (thumbnail sí es útil en frontend) |
| `frontend/` (Flask, gitignored) | stub `0.0.0.0:80`, `/download` sin implementar | Se reemplaza por server + React |
| `yt-music-scrapper.py` | búsqueda de metadata con `ytmusicapi` (util standalone) | Opcional: descartar o cubrir con yt-dlp |
| `converters/` (legacy top-level), `deprecated/`, `tests/` | capas viejas/experimentos (Spanish prompts, OAuth de pruebas) | **NO se migran** |

Regla conservada de la versión actual: el nombre en disco se genera con `sanitizeFilename()` y debe ser **idéntico** entre `download()` y `getFilename()` para que convert/delete no pierdan el archivo.

## 3. Stack objetivo (propuesta)

Entorno detectado localmente: **Node v24.13.1**, **pnpm 12.5.1**, **npm 11.14.1**, **ffmpeg** full-build (gyan) de 2025-12-31. Python 3.13 solo quedará para correr yt-dlp si se elige esa vía.

| Capa | Opción | Notas de investigación |
| --- | --- | --- |
| Runtime / TS | Node 24 + TypeScript 5 | Presente en el sistema |
| Package manager | **pnpm workspaces** | **FIJADO.** En el sistema hay pnpm 12.5.1. ¡No es "NPM 2": bloquea build-scripts ajeno y vive de `pnpm-workspace.yaml`! Ver guía rápida §11 |
| ffmpeg | **del sistema** | **FIJADO** (gyan build 2025-12-31 detectado). README lo declara como requisito; se agrega un check de entorno que avise si falta (no auto-descarga) |
| Backend API | **Express 5** | **FIJADO.** Express es el default de npm desde 5.1.0 (mar 2025, hoy 5.2.x); Express 4 entra a EOL en oct 2026, se arranca directo en 5. Mayor ecosistema, más ejemplos y menor curva que Fastify (elegido por ser quien escribe el código novato en ambos) |
| Frontend | **React + Vite (SPA)** | **FIJADO.** El usuario ya maneja ese stack. Se agrega TanStack Query + React Router v7 |
| UI lib | TanStack Query + React Router v7 (si Vite); Tailwind/shadcn opcional | Estándar 2026 |
| Motor de descarga | **yt-dlp** único motor (YouTube + SoundCloud + TikTok) | **FIJADO** (2026-09-23) — una sola lib de descarga, se elimina pytubefix |
| Integración yt-dlp | **`@choewy/yt-dlp`** | **FIJADO** (2026-09-23) — trae su binario de yt-dlp por plataforma (cero Python en runtime), API fluent-ffmpeg-style, fully typed. Se apunta `ffmpeg` al binario del sistema |
| Video descarga TikTok | yt-dlp (`TikTokPostExtractor`), fallback `--extractor-args tiktok:device_id=...` | Ver §5 |
| Conversión audio | **fluent-ffmpeg** (usa ffmpeg del sistema o `ffmpeg-static`) | Sustituye a pydub |
| CLI (opcional) | `commander` + `@clack/prompts` | Solo si se quiere conservar la UX de `app.py` |

## 4. Investigación: motor de descarga en Node

- **yt-dlp** soporta nativamente YouTube, SoundCloud y TikTok con un solo binario. Decisión clave para el port: **unificar en yt-dlp y eliminar `pytubefix`**. Ventajas: un único código de descarga, y moderno yt-dlp ya **requiere un runtime JS (Node/Deno)** para extraer YouTube (`yt-dlp-ejs`) → perfecto porque el proyecto queda en Node.
- Wrappers evaluados:
  - `youtube-dl-exec` (v3.1.x, MIT, ~49-52k descargas/semana, mantenido por microlink, actualizado jul-2026). Descarga el binario de yt-dlp en postinstall. ⚠️ **Requiere Python ≥3.9 (`python3`) en el sistema** o lanza error; se puede saltar con `YOUTUBE_DL_SKIP_PYTHON_CHECK` y apuntar a un binario propio. Es el más popular y con tipos.
  - `@choewy/yt-dlp` — **FIJADO (2026-09-23).** Envuelve `yt-dlp` y trae **binario de plataforma + `ffmpeg-static`** por defecto: cero Python en runtime. Tiene API fluida (`.video()/.audio().download()/buffer()/stream()`, `.audioFormat('mp3')`, `.printJson()`), auto-instala el binario e integra ffmpeg — en este proyecto se apunta con `.ffmpeg(path)` al **ffmpeg del sistema**. Fully typed. Fallback si algo falla: binario vendido + `execa`.
  - Binario vendido + `spawn` directo (via `execa`) — control total, sin dependencias; se actualiza el `.exe` manualmente.
- **ffmpeg**: ya está en el sistema (gyan build). En Node se usa `fluent-ffmpeg` apuntando a él, o `ffmpeg-static` para empaquetado portable. Los parámetros de los converters Python mapean 1:1 a args de ffmpeg.

## 5. Investigación: TikTok

- **Oficial**: no sirve para descargar. `Content Posting API` (subir, requiere aprobación+OAuth), `Research API` (metadatos, solo investigadores académicos acreditados), `oEmbed` (gratis, metadata + thumbnail, **sin** URL de descarga → útil solo para previews en React).
- **No oficial (Node)** evalúe: `@ssut/tiktok-api` (TS typed, firma de URLs, watermark, adopción baja), `zvatikoz` (resolver TS moderno, ESM+CJS, streaming), `@tobyg74/tiktok-api-dl` (⚠️ delega en webs terceras SSSTik/MusicalDown, frágil → evitar).
- **Recomendación**: TikTok vía **yt-dlp** (mismo motor). Audio extraíble (`-x --audio-format mp3|m4a`, con ffmpeg). Gotcha documentado: algunos videos fallan JSON del feed y necesitan `--extractor-args "tiktok:device_id=..."` (device_id del menú Ajustes de la app).

## 6. Arquitectura propuesta (a decidir juntos)

```text
pysong-dl/            (o nombre a elegir)
  apps/
    server/           Express/Fastify + yt-dlp + ffmpeg
    web/              React + Vite (o Next.js)
    cli/              (opcional) commander, mismo core
  packages/
    core/             Domain puro: Provider/Converter interfaces,
                      resolvers, sanitizeFilename, path service, tipos
    downloaded/  → Audio/ (gitignored), sirve los archivos al frontend
```

Flujo dominio (port fiel del CLI actual):

```text
URL → providerResolver(supports) → provider.download(url, dir) → filename = provider.getFilename(url)
   → converterResolver(format) → converter.convert(dir/filename) → (opcional) delete original
```

API propuesta (equivalente a las 3 opciones del menú):

- `POST /api/download` `{url, format, removeOriginal}` → descarga + convierte
- `POST /api/search` `{url}` → streams disponibles (YouTube: itag/abr; SC/TikTok: título/autor/duración)
- `GET  /api/files` / `GET /api/files/:name` → listar/servir desde `Audio/`
- `POST /api/convert` `{file, format}` → reconversión puntual
- Progreso: `SSE` o `WebSocket` opcional en fase 6

Interfaces TS espejo del ABC Python:

```ts
interface Provider {
  supports(url: string): boolean;
  download(url: string, path: string, audioFormat?: Format): Promise<string>;
  getFileName(url: string, audioFormat?: Format): Promise<string>;
  search(url: string): Promise<StreamInfo[]>;
}
interface Converter {
  supports(format: Format): boolean;
  convert(audioFile: string): Promise<string>;
}
```

## 7. Plan por fases

1. **Fase 0 — Decisiones de arquitectura (juntos).** Puntos del §8. Output: stack congelado.
2. **Fase 1 — Scaffold.** Workspace pnpm, `apps/` + `packages/core`, tsconfig base, lint/format, scripts `dev`/`build`, gitignore. Sin lógica.

   **Receta Fase 1** (en la carpeta nueva sobre la branch `Node`, §13 — el directorio Python no se toca):

   ```bash
   # 1) En el clone: borrar del branch Node el flujo Python (conservar MIGRATION.md, .gitignore, README)
   git rm -r app.py core converters deprecated tests requirements.txt  # ajustar a lo que exista

   # 2) Raíz del workspace
   #    pnpm-workspace.yaml:
   #      packages: [apps/*, packages/*]
   #      minimumReleaseAge: 0        # cero "días de espera" al instalar paquetes frescos (v11+)

   # 3) Web: Vite + React + TS
   pnpm dlx create vite apps/web --template react-ts

   # 4) Server y core (vacías por ahora)
   New-Item -ItemType Directory apps/server, packages/core

   # 5) Instalar todo el workspace desde la raíz y aprobar el postinstall de esbuild (Vite)
   pnpm install
   pnpm approve-builds
   ```

   Luego `apps/server` y `packages/core` llevan su propio `package.json` con `"name"`/`"type": "module"` y el comando `dev`; al enganchar core más adelante: `pnpm -F server add core --workspace`.
3. **Fase 2 — Core puro (sin I/O).** Interfaces, resolvers, `sanitizeFilename`/path utils, tipos de streams y formatos. Tests unitarios. Idéntico a la lógica Python.
4. **Fase 3 — Providers con yt-dlp.** Warpper yt-dlp (decisión §8.3); providers YouTube, SoundCloud, TikTok. **Criterio de aceptación:** mismo nombre en disco entre `download` y `getFileName`, archivos compilables, sanitización igual a la Python.
5. **Fase 4 — Conversores ffmpeg.** mp3/wav/flac/ogg con los mismos params, más extract-only (el que ya hace yt-dlp con `-x`).
6. **Fase 5 — API server.** Endpoints del §6, validación de URL (reusar resolver), manejo de errores, path-traversal-safe para servir archivos, directorio `Audio/`.
7. **Fase 6 — Frontend React.** Vistas: descargar (URL+formato+borrar original), buscar streams, listar archivos descargados; progreso por SSE; preview por oEmbed (TikTok) al pegar URL.
8. **Fase 7 — CLI (opcional).** Reflejar `app.py` con `commander` sobre `packages/core`.
9. **Fase 8 — Validación y limpieza.** Comparativa comportamiento Python→TS (nombres, formatos, casos borde sanitización), decidir destino del código Python (rama `archive`/borrado), docs.

## 8. Puntos de arquitectura (log de decisiones)

**Fijados 2026-09-23:** Express 5 (backend) · pnpm workspaces · ffmpeg del sistema + README como requisito · React + Vite (front) · motor único yt-dlp con `@choewy/yt-dlp` · branch `Node` en carpeta separada · CLI TS liviano · TikTok en fase 3.

| # | Punto | Estado |
| --- | --- | --- |
| 1 | Motor único yt-dlp (YouTube+SC+TikTok) | ✅ **FIJADO** (2026-09-23) — se elimina pytubefix |
| 2 | Integración yt-dlp | ✅ **`@choewy/yt-dlp`** (2026-09-23) — binario propio, sin Python en runtime; ffmpeg apuntado al del sistema |
| 3 | Backend Express vs Fastify | ✅ **Express 5** (2026-09-23) |
| 4 | Frontend React+Vite vs Next.js | ✅ **React + Vite** (2026-09-23) |
| 5 | CLI TS además de la web | ✅ **sí, target `apps/cli`** (2026-09-23) — liviano, refleja `app.py`; descartable si estorba |
| 6 | ffmpeg sistema vs `ffmpeg-static` | ✅ **sistema** + check de entorno (2026-09-23) |
| 7 | TikTok en fase 3 vs después | ✅ **fase 3** (2026-09-23) — sale casi gratis con el motor único |
| 8 | Estructura de Git/repo | ✅ **Branch `Node` en el mismo repo, en carpeta local separada** (2026-09-23). Main conserva el Python intacto (este directorio NO se toca); la migración vive en un checkout de la branch `Node`. Ver §13 |

## 9. Riesgos

- **Cambio de extractor en YouTube**: `pytubefix` (WEB_MUSIC) → yt-dlp. Validar en fase 3 que la calidad/nombre del audio no cambia respecto al flujo actual. (yt-dlp exige JS runtime para YouTube: ya cuadrado con Node.)
- **TikTok no oficial**: endpoints volátiles; mitigación por device_id y ética de uso (solo contenido permitido). yt-dlp es el que mejor absorbe cambios de terceros.
- **Binarios externos** (yt-dlp/ffmpeg): versiones y disponibilidad; fijar versiones o dejarlas a cargo del wrapper.
- **CLI→web**: el CLI era monousuario; el server debe manejar descargas paralelas, cola/rate-limit y progreso. No abrir a `0.0.0.0:80` por defecto (el stub Flask actual sí lo hace: es un riesgo a corregir).
- **Consistencia de nombres**: el único bug histórico (get_filename ≠ archivo en disco) se debe blindar en la interfaz `Provider` con `getFileName` devolviendo exactamente lo que escribió `download`.

## 10. Qué NO se migra

- `deprecated/` y `tests/` (experimentos; `tests/` además contiene credenciales OAuth reales: no llevarlas al repo nuevo).
- `converters/` legacy (scripts Spanish standalone, m4a batch) — su única pieza útil, `img_converter` (PIL), solo si hace falta thumbnails (probablemente no: yt-dlp ya baja thumbnails).
- `yt-music-scrapper.py` (salvo que se quiera una pantalla de búsqueda de metadata, cubierta igual con yt-dlp).
- Credenciales/servicios de Tidal/Spotify que viven solo en `tests/`.

## 11. Guía rápida de pnpm (trucos, "no, no es NPM 2")

pnpm 12 ya **no** se comporta como npm. Lo que hay que saber:

- **Config en `pnpm-workspace.yaml`, no en `.npmrc`** (v11+). `.npmrc` quedó solo para auth/registry. Ahí también viven settings como `minimumReleaseAge`.
- **Los workspaces viven en `pnpm-workspace.yaml`**, p. ej.:

  ```yaml
  packages:
    - apps/*
    - packages/*
  ```

- **Comandos de un solo paquete con `-F` (filter):** para instalar/ejecutar en un workspace puntual:

  ```bash
  pnpm -F server add express
  pnpm -F web run dev
  pnpm -r run build    # corre build en todos los paquetes
  ```

  (El `-r` = `--recursive`, corre en todos.)
- Para enganchar el paquete compartido `packages/core` dentro de `server`/`web` se usa la dependencia **`workspace:*`** (`pnpm -F server add core --workspace`), que hace un link local en vez de buscar en el registry.
- **Compiler: pnpm bloquea los build-scripts por defecto** (postinstall de esbuild, sharp, etc.). Con pnpm 12 el mecanismo es el mapa **`allowBuilds`** en `pnpm-workspace.yaml` (`esbuild: true`). Lo más fácil: tras el primer `pnpm install`, correr `pnpm approve-builds` (interactivo) — con Vite+React casi seguro aparece `esbuild`.
- **`minimumReleaseAge` (default 1 día):** un paquete publicado hace menos de 24 h no resuelve. Si te falla un `pnpm add` de una versión muy fresca, es esto. Se baja con `minimumReleaseAge: 0` en `pnpm-workspace.yaml`.
- **`pnpm dlx`** (alias `pnx`) es el `npx` de pnpm: `pnx create vite web` para el scaffold de Vite.
- **`-D` es devDependency** igual que npm, pero exigido: **no podés importar un paquete que no declaraste** (node_modules strict). Si algo tira "Cannot find module" de una dependencia transitiva, la declarás explícitamente en tu `package.json`.
- **Errores comunes del novato:** scripts con nombre `clean`/`setup`/`rebuild` tapan los comandos built-in de pnpm (v11+); `pnpm install` a nivel raíz instala *todo* el workspace (no hay que entrar a cada carpeta).
- Utilidades: `pnpm up` (actualizar), `pnpm dlx @pnpm/lockfile-exporter` (si un día necesitás un package-lock), `pnpm store prune` (limpiar caché).

## 13. Workflow Git (fijado 2026-09-23)

Repo: `https://github.com/RafaxWolf/PyDownloader` · Branch de migración: **`Node`**.

- **`main`** queda intacto con el proyecto Python, igual que el directorio actual. No se le toca nada.
- La migración vive en una **carpeta local separada** (hermana del directorio actual), clonada y en la branch `Node`. Este directorio Python **nunca** hace `git checkout Node`.
- **Setup de la carpeta nueva (no toca este repo):**

  ```bash
  git clone https://github.com/RafaxWolf/PyDownloader.git "D:\rafa\Escritorio\THW Self-made Projects\PyDownloader-Node"
  cd "D:\rafa\Escritorio\THW Self-made Projects\PyDownloader-Node"
  git checkout -b Node
  git push -u origin Node
  ```

- En la branch `Node`, el **root del repo ES el proyecto Node/TS** (pnpm workspace `apps/server`, `apps/web`, `packages/core`); los archivos Python (`app.py`, `core/`, `converters/`, `deprecated/`, etc.) se eliminan **solo en esa branch** en su primer commit de migración.
- `MIGRATION.md` se conserva en ambas branches (guía de la migración). `AGENTS.md` quedará obsoleto en `Node` (describe el proyecto Python): reescribirlo al cierre de la fase 1 con el stack Node. `requirements.txt`, `venv/`, `tests/` (credenciales reales incluidas) no viajan a `Node`.
- No hay merge de `Node` a `main` hasta que la migración esté completa y validada (fase 8). Mientras tanto, `main` sigue siendo el estado de producción Python.

## 12. README del repo nuevo — requisitos y setup

Bloques mínimos que el README debe declarar:

- **Requisitos:** Node ≥22 (pnpm 11+ exige 22+; en el sistema hay Node 24), `pnpm`, **`ffmpeg`** (binario del sistema; se verifica al arrancar).
- **Setup:** `pnpm install` en la raíz (instala todos los workspaces) → `pnpm -F server run dev` + `pnpm -F web run dev` (o un script raíz `pnpm dev` que levante ambos).
- **Check de entorno:** un script `scripts/check-env.ts` (o endpoint `/api/health`) que verifique `ffmpeg -version` y la ausencia/presencia del binario yt-dlp, avisando con la instrucción de instalación. No auto-descargar ffmpeg (confirmado con el usuario: improbable).
