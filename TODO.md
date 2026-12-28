# TODO — percy-portfolio

Pendientes de trabajo. Los más recientes arriba.

## Pendientes activos

- [ ] **Detallar casos nuevos con Percy** — Gestión de Turnos, SaaS de Cobranza, Gobierno TI y
      Softland en 30 días se escribieron solo con lo que dice el CV (dic 2026).
- [ ] **Capturas de los casos nuevos** — dejarlas en `src/assets/img/<proyecto>/<proyecto>-01.png`
      y descomentar el bloque CAPTURAS de su página.
- [ ] **Satelite: resúmenes en Excel** — el CV dice que existen; la página dice que los informes
      quedaron frenados. Confirmar.

- [ ] **Verificar HUD en producción** — la timeline interactiva (nodos clicables) se
      probó con screenshot headless; confirmar clic/teclado en navegador real.

- [ ] **Panel de skills con barras de nivel** — listado de tecnologías con una barra
      de capacidad. Ej: Python — experto, C# — avanzado, Java — básico.
      (Definir con Percy los lenguajes/niveles exactos. El CV lista: Python avanzado,
      Django, Flask, PHP, C#, .NET, Node.js, JS, SQL Server avanzado, etc.)

## Completado

- [x] **Iconos de contacto enormes** — corregido (2026-07-19): contenedor 2.2rem,
      svg 1.1rem, con flex-shrink/display:block. Commit f87d100.
- [x] **Historial de push de GitHub** — hecho (2026-07-19): sección "Actividad en
      GitHub" con contribution graph vía ghchart.rshah.org tintado en turquesa.
      Commit f87d100.
- [x] **Línea de tiempo (CV)** — hecho (2026-07-19): sección "Trayectoria" con timeline
      combinado (trabajos + estudios). Commit f29188c. Rediseñada a HUD interactivo
      horizontal (nodos clicables, estética sci-fi, JS) + Coliseo Smash y Polysteichon
      añadidos para completar huecos.
- [x] **Iconos de contacto ocupaban toda la pantalla** — corregido: SVG a tamaño px
      fijo (20px), una sola tarjeta de ancho completo (.contact-bar). El bug era el
      SVG en rem dentro de grid 1fr sin ancho garantizado.

## Pendientes de contenido (capturas / assets)

- [ ] Capturas para los placeholders de cada página de proyecto (en `src/assets/img/`):
      Kuppel (dashboard), Logística (Excel), Cobranza (Power BI), HomeLab (Portainer),
      Virals (gameplay), Hunt the Space Dragon (pixel art), Earth-Builder (prototipo 3D),
      Coliseo Smash (setup/escenario), Polysteichon (banda en vivo), Satelite (interfaz),
      Panel IA (galería/bóveda).

## Pendientes de pulido (del CLAUDE.md original)

- [x] Tagline del hero (dic 2026).
- [ ] Favicon personalizado.
- [ ] Meta tags OG (og:title, og:image, og:description).
- [ ] Enlaces reales donde falten (revisar cards de juegos).
