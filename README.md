# Trams.cat

Mapa, lista y calendario de las pruebas de motor en Catalunya: rallyes, rallysprints, rallyes de históricos, regularidad, eslálones y concentraciones de clásicos. En catalán y castellano, con el precio para el público (gratis o de pago) y el lugar (carretera, calle o circuito).

## Cómo está hecha

- `public/` es la web tal cual se publica. Netlify la sirve sin compilar nada (`netlify.toml`).
  - `index.html` es el mapa con la lista y el calendario. Lee `events.json` y `map.json`.
  - `events.json` tiene todas las pruebas. Es el único archivo que hay que tocar para actualizar.
  - `ca/` y `es/` tienen la lista de pruebas y una página por prueba. Son para Google y para compartir por WhatsApp.
  - `ics/` tiene el archivo de calendario de cada prueba.
  - `art/` y `og/` tienen las ilustraciones y las imágenes que salen al compartir un enlace.
- `build.py` genera `ca/`, `es/`, `ics/`, `sitemap.xml`, `robots.txt`, `404.html` y `favicon.svg`. No necesita nada aparte de Python 3.
- `og.py` genera las ilustraciones y las imágenes para redes. Necesita Playwright con Chromium.
- `site.json` guarda la dirección de la web. Si cambia (por ejemplo al comprar un dominio), se cambia ahí y se vuelve a ejecutar `build.py`.

## Actualizar las pruebas

1. Editar `public/events.json` (formato en `CLAUDE.md`) y poner la fecha de revisión en `checked`.
2. Ejecutar `python3 og.py` (si hay pruebas nuevas) y después `python3 build.py`.
3. Subir los cambios a la rama `main`. Netlify publica la web en un minuto.

Las pruebas pasadas desaparecen solas del mapa y de las listas, porque la web compara con la fecha del día. Conviene quitarlas de `events.json` en cada revisión.

## Licencias

Las fuentes Barlow y Barlow Condensed tienen licencia SIL Open Font License 1.1 (`public/assets/fonts/OFL.txt`). Las ilustraciones son propias y orientativas. Los datos de cada prueba enlazan su fuente oficial.

Proyecto independiente, sin relación oficial con las federaciones ni con los organizadores.
