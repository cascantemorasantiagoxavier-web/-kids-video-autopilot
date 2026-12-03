# Zoomy Facts Autopilot

Sistema que produce y publica **un video nuevo cada día** en **Zoomy Facts** (@zoomyfacts), el canal
infantil de YouTube en inglés, sin que tengas que abrir nada. Claude es el cerebro; GitHub Actions es la fábrica.

## Cómo trabaja durante el día (hora de Costa Rica)

| Hora | Quién | Qué hace |
| --- | --- | --- |
| 4:11 a. m. | Claude (tarea programada, 2-3 horas de trabajo) | Revisa las estadísticas de los videos anteriores y anota qué funcionó (`data/learnings.md`). Investiga tendencias y temas para niños, verifica los datos con 2+ fuentes, elige el tema del día, escribe 5 ganchos y 10 títulos y los puntúa con las Skills de YouTube, escribe el guion, dibuja las ilustraciones originales, pasa una revisión de editor (agente evaluador de ECC), redibuja lo que no quedó bien y sube el plan. |
| al recibir el plan | GitHub Actions | Control de calidad (Skills `hookscore.py`, `title.py`, anti-repetición, seguridad infantil), narración con voz neural, animación de escenas, subtítulos tipo karaoke, música original, transiciones, volumen normalizado, miniatura, capítulos y un Short vertical. Guarda todo en un *Release* de GitHub. |
| 12:00 m. | YouTube | Sale el Short (programado). |
| 11:30 a. m. | GitHub Actions | Si el plan de hoy no llegó, te avisa (panel y celular). |
| 3:00 p. m. | YouTube | Sale el video principal (programado con `publishAt`). |
| cada hora | GitHub Actions | Reintenta lo que haya fallado, confirma con la API que el video está **público** y solo entonces lo marca como publicado. |
| cada 6 h | GitHub Actions | Descarga vistas, me gusta, suscriptores, tiempo visto y % de retención. |

Nada se marca como subido hasta que YouTube devuelve el ID y la API puede leer el video, y nada se
marca como publicado hasta que la API dice `public`. Si el servidor se cae a mitad de un render, la
siguiente ejecución retoma desde la etapa que no terminó; antes de subir, busca en el canal un video
con el mismo título para no subirlo dos veces.

## Convertir el canal de GTA en Zoomy Facts

Todo lo necesario está en `assets/brand/` (foto de perfil, banner, marca de agua, descripción y
palabras clave en `channel.md`). Desde la app de YouTube en el celular: **Tu canal → lápiz (editar)**
→ cambiá nombre a `Zoomy Facts`, identificador a `@zoomyfacts`, la descripción, la foto y el banner.
En YouTube Studio → Configuración → Canal → Configuración avanzada: "Sí, está dirigido a niños".

Videos viejos de GTA: cuando YouTube esté conectado, **Actions → Pipeline → Run workflow** con
`legacy` hace la lista de los videos que no hizo el sistema (no borra nada). Revisás la lista en
`data/legacy.json` y con `delete-videos ID1,ID2,...` se borran para siempre solo esos.

## Lo que falta conectar (una sola vez)

### 1. YouTube (obligatorio para publicar)

1. Entrá a **console.cloud.google.com** con la cuenta dueña del canal infantil y creá un proyecto
   (por ejemplo `kids-autopilot`).
2. **APIs y servicios → Biblioteca**: activá **YouTube Data API v3** y **YouTube Analytics API**.
3. **Google Auth Platform** (pantalla de consentimiento): tipo **Externo**, nombre de la app y tu
   correo. Luego en **Público** tocá **Publicar app** (modo *En producción*). Así el permiso no vence
   a los 7 días. No necesita verificación porque solo la usás vos.
4. **Clientes → Crear cliente → Aplicación web**. En *URI de redireccionamiento autorizados* poné
   `https://developers.google.com/oauthplayground`. Copiá el **ID de cliente** y el **secreto**.
5. Abrí **developers.google.com/oauthplayground**, tocá el engranaje ⚙️ → *Use your own OAuth
   credentials* → pegá el ID y el secreto. En el cuadro de la izquierda pegá estos 4 permisos
   separados por espacios y tocá **Authorize APIs**:
   ```
   https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly https://www.googleapis.com/auth/youtube.force-ssl
   ```
   Elegí tu cuenta y **el canal Zoomy Facts** (si Google pregunta qué canal). Si dice "Google no
   verificó esta app": *Configuración avanzada → Ir a ...*. Luego **Exchange authorization code for
   tokens** y copiá el **Refresh token**.
6. En GitHub: este repositorio → **Settings → Secrets and variables → Actions → New repository
   secret**, y creá tres secretos: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
7. **Actions → Doctor → Run workflow**. Tiene que salir ✅ en *YouTube connection* y *YouTube
   Analytics*. Los videos ya renderizados se suben solos en la siguiente hora (los atrasados, de a
   uno por día para no saturar el canal).

### 2. Auditoría de la API de YouTube (para que salgan públicos solos)

YouTube deja **privados** los videos subidos por API desde proyectos que no pasaron su auditoría.
El sistema sí los sube, y si siguen privados después de la hora programada los marca como
"Privado (falta auditoría API)" y te avisa. Para quitar el bloqueo, llená el formulario
*YouTube API Services - Audit and Quota Extension Form*
(support.google.com/youtube/contact/yt_api_form) con el número de tu proyecto de Google Cloud.
Mientras tanto podés ponerlos públicos a mano desde YouTube Studio.

### 3. Recomendado

- **Miniaturas personalizadas**: verificá el canal con tu teléfono en youtube.com/verify.
- **Audiencia**: en YouTube Studio → Configuración → Canal → Configuración avanzada: "Sí, está
  dirigido a niños". El sistema ya marca cada video como *made for kids*.
- **Panel de control**: **Settings → Pages → Source: GitHub Actions**, y luego **Actions →
  Dashboard → Run workflow**. Queda en
  `https://cascantemorasantiagoxavier-web.github.io/-kids-video-autopilot/`.
- **Avisos en el celular**: instalá la app **ntfy**, suscribite a un tema con un nombre largo y
  secreto, y guardalo como secreto `NTFY_TOPIC`.

## Ajustes (`config.json`)

- `schedule.publish_time` y `shorts.publish_time`: horas de publicación (hora de Costa Rica).
- `publishing.mode`: `auto` (publica solo).
- `voice.voice`: voz en inglés (por defecto `en-US-EmmaMultilingualNeural`).
- `quality`: mínimos de gancho, título, escenas y anti-repetición.
- `limits`: reintentos por etapa, tope diario de cuota de YouTube y de caracteres de voz.

## Comandos útiles (Actions → Pipeline → Run workflow)

- `tick`: avanzar todo lo pendiente ahora.
- `retry 2026-12-03`: darle otra oportunidad a un día que falló.
- `doctor --notify`: revisar todas las conexiones y mandar un aviso de prueba.
- `stats`: refrescar estadísticas.

## Qué hay en el repositorio

- `BRAIN.md`: el manual diario de Claude (investigación, guion, arte, QA, envío).
- `engine/`: el motor (`plan.py` QA, `tts.py` voz, `render.py` edición, `music.py` música original,
  `youtube.py` subida y estadísticas, `pipeline.py` estados y recuperación).
- `skills/youtube-agent-skill/`: las 11 Skills de YouTube (licencia MIT), usadas por Claude y por el QA.
- `tools/svgkit.py`: piezas de ilustración originales reutilizables.
- `plans/AAAA-MM-DD/`: el plan y el arte de cada día.
- `data/`: estado, historial, estadísticas, registro de actividad, costos (lo lee el panel).
- `docs/index.html`: el panel de control.

## Costos

GitHub Actions es gratis en repositorios públicos. La voz (Edge neural TTS) no usa clave. YouTube
cuesta cuota, no dinero: ~2.100 de 10.000 unidades diarias por video + Short. El cerebro usa tu plan
de Claude a través de las tareas programadas.

La voz usa el servicio de lectura en voz alta de Microsoft Edge mediante el paquete `edge-tts`, que
no es una API oficial: si un día falla, la etapa se reintenta cada hora y te llega un aviso.
