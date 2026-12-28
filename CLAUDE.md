# CLAUDE.md — percy-portfolio

Instrucciones de contexto para Claude (extensión VS Code).
Leer este archivo antes de tocar cualquier archivo del proyecto.

---

## Qué es este proyecto

Portafolio web personal de **Percy Antonio Muñoz Barrera** — Backend Developer Semi Senior, Jefe de TI e Indie Game Dev basado en Santiago, Chile.

> **Orden de identidad (definido por Percy, dic 2026):** 1º Backend Semi Senior · 2º Jefe de TI · 3º Game Dev.
> Respetarlo en hero, metadatos y orden de secciones. No usar "Senior" a secas.

El sitio cumple dos objetivos simultáneos:
- Posicionarse como **Desarrollador Backend Semi Senior** (y Jefe de TI) ante empresas tecnológicas
- Establecerse como **creador independiente de videojuegos** ante la comunidad indie

El portafolio es un sitio estático HTML/CSS puro, sin frameworks de frontend.

---

## Stack y arquitectura de deployment

```
VS Code (desarrollo local)
    │
    └── push → GitHub (BlueJadees/percy-portfolio)
                    │
                    └── Actions → GHCR → Portainer (HomeLab)
                                          │
                                          └── Docker stack (docker-compose.yml)
                                                    │
                                                    └── Nginx (sirve archivos estáticos)
                                                              │
                                                              └── portafolio.tecg8n.xyz
                                                                    (Cloudflare Tunnel)
```

**Repositorio:** `github.com/BlueJadees/percy-portfolio`
**URL de producción:** `https://portafolio.tecg8n.xyz`
**Servidor:** HomeLab personal — Ubuntu Linux, Docker + Portainer
**Proxy:** Cloudflare Tunnels (ya configurado en el homelab)
**Redeploy:** automático — GitHub Actions + sondeo de Portainer (ver "Ciclo de trabajo")

---

## Estructura de archivos del proyecto

```
percy-portfolio/
├── CLAUDE.md               ← este archivo
├── Dockerfile              ← construye la imagen (copia src/ y nginx/ DENTRO)
├── docker-compose.yml      ← stack de Portainer (build: . )
├── nginx/
│   └── default.conf        ← configuración del servidor estático (copiada en la imagen)
├── tools/
│   └── dev-server.py       ← servidor de desarrollo local (localhost:5500)
└── src/
    ├── index.html          ← portafolio principal
    ├── assets/
    │   ├── css/            ← estilos (si se separan del HTML)
    │   ├── img/            ← imágenes, capturas de proyectos
    │   └── games/          ← builds HTML5 de juegos (hunt-the-space-dragon/ ya integrado)
    └── favicon.ico
```

---

## Ciclo de trabajo (CI/CD)

1. Editar en `src/`, commit y `git push` a `main`
2. GitHub Actions (`.github/workflows/deploy.yml`) valida enlaces y JSON (`tools/check-site.py`),
   construye la imagen, la prueba en un contenedor real y la publica en
   `ghcr.io/bluejadees/percy-portfolio:<commit>`
3. El workflow escribe ese tag en la rama `deploy` (solo contiene `docker-compose.yml`)
4. Portainer sondea la rama `deploy` (GitOps → Polling) y redespliega solo
5. Verificar en `https://portafolio.tecg8n.xyz`

Si una prueba falla, no se publica nada y producción sigue con la versión anterior.
Se usa sondeo y no webhook para no exponer Portainer a internet ni guardar secretos en GitHub.
Los cambios que solo tocan `.md` o `docs/` no despliegan. No editar la rama `deploy` a mano,
salvo para volver atrás: `git revert` de su último commit restaura la versión anterior.

**Configuración única en Portainer:** stack → referencia `refs/heads/deploy`, compose path
`docker-compose.yml`, GitOps updates activado con Polling. El paquete de GHCR debe ser público.
El `docker-compose.yml` de `main` (con `build: .`) queda como respaldo para desplegar a mano.

El sitio es HTML/CSS estático, pero se **hornea dentro de una imagen** (Dockerfile) en lugar
de montarse por volumen. Motivo: Portainer, al desplegar desde un repositorio, no resuelve de
forma fiable los bind mounts relativos (`./src`, `./nginx`) y termina montando carpetas vacías
sobre las rutas de nginx → nginx arranca sin config, sirve la página de fábrica y responde 502
detrás del tunnel. Copiar los archivos en la imagen elimina esa dependencia por completo.

---

## docker-compose.yml (referencia)

```yaml
services:
  portfolio:
    build: .
    image: percy-portfolio:latest
    container_name: percy-portfolio
    restart: unless-stopped
    ports:
      - "${HOST_PORT:-8081}:80"
```

```dockerfile
# Dockerfile
FROM nginx:alpine
COPY nginx/default.conf /etc/nginx/conf.d/default.conf
COPY src/ /usr/share/nginx/html/
EXPOSE 80
```

> El puerto del host es configurable con la variable `HOST_PORT` — **default 8081**, porque el
> 8080 ya está ocupado por otro servicio del HomeLab. Cloudflare Tunnel debe apuntar al
> puerto elegido (`localhost:8081`).

> **Historial de este deploy (para no repetir errores):**
> 1. Montar `nginx.conf` como archivo suelto → *"not a directory"*. Se pasó a montar la carpeta.
> 2. Puerto 8080 ocupado por otro servicio → se parametrizó y quedó en 8081.
> 3. Montar `./src` y `./nginx` como volúmenes relativos → Portainer los resolvía como carpetas
>    vacías; nginx arrancaba sin config y devolvía 502. **Solución final: Dockerfile que copia
>    todo dentro de la imagen, sin volúmenes.**

> El puerto 8081 es el interno del HomeLab. Cloudflare Tunnel apunta desde
> `portafolio.tecg8n.xyz` a `localhost:8081` del servidor.

---

## nginx/default.conf (referencia)

```nginx
server {
    listen 80;
    server_name _;

    root /usr/share/nginx/html;
    index index.html;

    # Compresión (incluye application/wasm, que no viene por defecto)
    gzip on;
    gzip_min_length 1024;
    gzip_types text/css application/javascript application/json image/svg+xml application/wasm;

    # Rutas normales
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Juegos HTML5 embebidos (Godot export) — ^~ para que la regla regex de cache no los capture
    location ^~ /assets/games/ {
        add_header Cross-Origin-Opener-Policy same-origin always;
        add_header Cross-Origin-Embedder-Policy require-corp always;
        add_header Cache-Control "no-cache" always;
        try_files $uri $uri/ =404;
    }

    # Cache para assets estáticos
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|wasm|pck)$ {
        expires 30d;
        add_header Cache-Control "public, no-transform";
    }
}
```

> Los headers `COOP` y `COEP` en `/assets/games/` solo son obligatorios para exports de Godot 4
> **con hilos** (SharedArrayBuffer). El build actual de Hunt the Space Dragon se exportó **sin
> hilos** y no los necesita; se dejan por si un juego futuro sí los usa.
>
> `Cache-Control: no-cache` en `/assets/games/`: los exports de Godot usan siempre los mismos
> nombres (`index.wasm`, `index.pck`); con cache de 30 días, al subir una build nueva un visitante
> podría quedar con `.wasm` viejo + `.pck` nuevo. `no-cache` revalida por ETag (304, barato).
>
> **Juegos embebidos:** cada build va en `src/assets/games/<juego>/` tal cual sale de Godot. La
> página del proyecto lo muestra con `[data-game-embed]` (lógica en `site.js`): el iframe se crea
> recién al hacer clic, para no descargar el `.wasm` (~10 MB gzip) a cada visitante. Para
> actualizar una build basta con reemplazar los archivos. Notas de la build de HTSD:
> `docs/hunt-the-space-dragon-web-build.md`.

---

## Proyectos que se muestran en el portafolio

> **Frameworks (importante):** el framework principal de Percy es **Flask**, usado en la mayoría de
> sus proyectos web (incluidos los personales del HomeLab como Satelite, Nexo). **Django** se usó
> específicamente en **Kuppel Management**. No asumir Django por defecto. Los proyectos de
> scraping/automatización (Logística, Cobranza) no usan framework web — son scripts con Selenium/Pandas.

### Backend & Arquitectura
| Proyecto | Descripción corta |
|---|---|
| **Kuppel Management** | ERP interno Django/SQL Server integrado con Softland Cloud via SOAP. Proyecto principal. Su página incluye la recuperación de Softland en 30 días (sin página propia, decisión de Percy). |
| **Automatización Logística** | Selenium scraping de 4 transportistas (El Arriero, TVP, Movituto, Chile Post); consolida Cartas de Porte y estados de entrega en un Excel unificado |
| **DB Explorer Tool** | Utilidad interna personal (Python) para explorar la BD espejo SQL Server: búsqueda de valores por toda la BD, mapa de tablas/columnas, cruce de 2 campos. **No es card propia** — se menciona como tooling de apoyo dentro de la página de Kuppel. |
| **Automatización de Cobranza** (Agecob) | Modernización de datos y campañas para cobranza extrajudicial: esquema SQL Server (reemplaza Excel masivo), campañas de correo automatizadas con Selenium/Pandas (correos vía Brevo), scraping del CRM NeoHotel → SharePoint → dashboard Power BI. Carteras de Falabella/Paris. |
| **Infraestructura HomeLab** | Notebook reciclado → servidor propio: Linux + Docker + Portainer + Cloudflare Tunnels (dominio tecg8n.xyz). Aloja en producción: este portafolio, Satelite, Nexo, Panel IA (ComfyUI, se menciona sin NSFW en el sitio) y Master (Portainer). |
| **Gestión de Turnos e Incidentes** | Consultoría para Intelligent Defence System SpA (nov 2026–). React + TypeScript, Node.js, AWS (API Gateway, S3), CI/CD, API para Power BI. En desarrollo. Sin nombre comercial: es interno (intranet). Incluye asesoría en infraestructura digital. |
| **FircyTech** | SaaS propio en desarrollo para empresas de cobranza con mailing masivo: se carga la cartera, se envía la campaña y el estado de los envíos se mide con Amazon SES para generar reportería. Django. |

### Jefatura TI
| Proyecto | Descripción corta |
|---|---|
| **Gobierno TI y Seguridad** | Jefe de TI de la oficina central de Grupo Campos (ago 2026–). Trazabilidad de accesos y datos de Softland, Entra ID, Intune, protocolos con Cumplimiento, contratación de proveedor de ciberseguridad y ofimática. **No publicar** antivirus, control de acceso físico ni brechas concretas. |

### Videojuegos Indie
| Juego | Motor | Estado |
|---|---|---|
| **Earth-Builder** | Godot 4 (3D) + Blockbench | Proyecto personal más ambicioso. Híbrido RTS (StarCraft) + FP de automatización (Satisfactory): recursos + maquinaria para sostener conflicto entre razas en un planeta. Fase de diseño conceptual, prototipado y GDD. Sin roadmap cerrado; hay imágenes del prototipo (pendientes de subir). |
| **Virals** | **Godot 3** | Party game caótico tipo WarioWare hecho en 48h de Game Jam (temática caótica). **2º lugar**, premiado con diplomado universitario. Colab con Gabriel Ladseatter (animador/diseñador). Publicado: https://jadees.itch.io/virals |
| **Hunt the Space Dragon** | GDevelop 5 (original) → **Godot 4.6** (port en alpha) | Plataformero retrofuturista tributo NES/Famicom hecho en el ramo Taller de Videojuegos (nota 6.9/7). Pixel art propio (Aseprite), solo audio open-source. La **alpha en Godot 4.6** (256×224, WebGL2, sin hilos) es **jugable en el portafolio** (`src/assets/games/hunt-the-space-dragon/`). Sin controles táctiles todavía. Roadmap: más niveles/jefes, hub de época, paleta limitada, controles táctiles. |

### Proyectos Especiales
| Proyecto | Descripción corta |
|---|---|
| **Satelite** | Asistente IA (interfaz anime) alojado en HomeLab. Lee correos no leídos vía IMAP y procesa solicitudes empresariales con Gemini. Frente 2 (generar informes Excel desde la BD de la empresa, con aprobación manual) quedó frenado por falta de tokens consistentes de Gemini → estabilizado como asistente de correo. Flask. Funcional pero en evolución. |
| **Panel IA** | Plataforma web Flask sobre ComfyUI (HomeLab) para generación de imagen/video IA. Bóveda de LoRAs con descarga/subida desde CivitAI, galería, video con Wan2.1-I2V, API Danbooru, traducción de prompts (Google Translate), mejora de calidad. **Tiene componente NSFW que NO se expone en el sitio** — se presenta por arquitectura técnica + uso como PoC de personajes/arte para juegos y empresas. |
| **Nexo** | Hub central del HomeLab con temática de nave espacial: panel único que reúne todas las apps autoalojadas. Un poco abandonado. Card simple (sin página de detalle). |
| **Portafolio** | Este mismo sitio. No tiene card propia — estar dentro de él es la demostración. |
| **Coliseo Smash** | Comunidad de Super Smash Bros (2018–2024, Percy se separó en 2024 pero sigue viva). **Percy fue uno de los 4 fundadores.** Producción AV: streaming (Twitch/YouTube), cámaras/audio/video, control de layout, moderación, comentarismo, oficialización en start.gg. Hitos: eventos de anime (Game Expo, Ñoño Party, Game & Dance), Espacio Geek (Mall Plaza Alameda, Estación Central), y la final transmitida más grande de Chile 2023. Canales: youtube.com/@coliseosmash4205 · twitch.tv/coliseosmashcos |
| **Polysteichon** | Banda de videojuegos (gira nacional 2023). Rol de Percy: **jugador de performance en vivo** (NO músico) — terminaba Sonic 2 (Sega) en <50 min en vivo mientras la banda tocaba el OST con variaciones según power-ups; nada grabado. Escenarios: Expo Anime, Gamer City, Festi Game + Talca, Osorno, Puerto Montt, Valparaíso, Villa Alemana, Mall Plaza Egaña. Invicto salvo 1 show (bar en Talca). La banda luego se mudó a España; Percy no siguió. |

---

## Convenciones de código

- HTML/CSS puro — **sin frameworks** (no React, no Tailwind, no Bootstrap)
- CSS con variables (`--var`) para toda la paleta de colores
- Sin transpiladores ni bundlers — lo que está en `src/` se sirve tal cual
- Nombres de archivos en minúsculas con guiones: `hunt-the-space-dragon/`
- Commits en español o inglés, consistente dentro de cada sesión

### Paleta de colores (CSS variables definidas en index.html)
Paleta azul petróleo / turquesa (tema "tech nocturno frío").
```css
--bg: #08171A;          /* fondo principal (teal muy oscuro) */
--bg-2: #0E2226;        /* cards */
--bg-3: #163035;        /* hover / secondary */
--text: #E8F0F1;        /* texto principal (blanco con tinte frío) */
--muted: #7C97A0;       /* texto secundario (gris azulado) */
--blue: #38BDF8;        /* acento backend (azul cielo) */
--teal: #2DD4BF;        /* acento gamedev (turquesa) */
--coral: #FB7185;       /* acento proyectos especiales (contraste) */
```

### Tipografías (Google Fonts, ya importadas)
- `Playfair Display` — títulos y display
- `JetBrains Mono` — código, labels, badges
- `Mulish` — cuerpo de texto

---

## Tareas pendientes conocidas

- [ ] Reemplazar links `#` de itch.io y GitHub en las cards de juegos con URLs reales
- [ ] Añadir screenshots/capturas reales de Kuppel Management (ofuscando datos sensibles)
- [ ] Añadir screenshot o GIF de Virals
- [x] Integrar build HTML5 de Hunt the Space Dragon en `src/assets/games/hunt-the-space-dragon/`
- [ ] Favicon personalizado
- [ ] Meta tags OG para compartir en redes (og:title, og:image, og:description)

---

## Contacto del propietario
- **Email:** percy.munoz08@gmail.com
- **GitHub:** github.com/BlueJadees
- **LinkedIn:** linkedin.com/in/percymumoz08/
- **Teléfono:** +56 9 4928 1669
