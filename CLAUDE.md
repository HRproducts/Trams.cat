# Trams.cat: instrucciones para actualizar

Web estática publicada por Netlify desde la carpeta `public/` de la rama `main` (sin compilación en Netlify). El dueño es Hugo; escribe en castellano.

## Actualización de las pruebas

1. Buscar pruebas nuevas y cambios hasta 12 meses vista en las fuentes de abajo.
2. Editar `public/events.json`: añadir, corregir, quitar las pruebas ya celebradas y poner la fecha de hoy en `checked` (general y de cada prueba revisada).
3. Ejecutar `python3 og.py` si hay pruebas nuevas o cambia el nombre, la fecha, el lugar o el precio de alguna (necesita Playwright con Chromium).
4. Ejecutar `python3 build.py`. Falla si hay ids repetidos o con caracteres que no sean `a-z0-9-`.
5. Comprobar que `public/events.json` es JSON válido, hacer commit y push a `main`.

No editar a mano `public/ca/`, `public/es/`, `public/ics/`, `public/art/`, `public/og/`, `sitemap.xml`, `robots.txt`, `404.html`, `favicon.svg` ni lo que hay entre `<!--SEO-->` e `<!--IDX-->` en `index.html`: los generan los scripts.

## Formato de `events.json`

`{"checked": "AAAA-MM-DD", "events": [...]}`. Cada prueba:

- `id`: minúsculas, números y guiones, con el año (`costa-brava-2027`). No cambiarlo una vez publicado: es la dirección de su página.
- `start`, `end`: `AAAA-MM-DD`.
- `type`: `rally` | `rallysprint` | `historic` | `regularity` | `slalom` | `meet`.
- `place`: `road` (carretera) | `urban` (calle o espacio abierto) | `circuit` | `tbc`.
- `price` (entrada del público): `free` solo si una fuente lo dice; `paid` con el precio en `priceNote` si se conoce; `likely` si es en carretera, calle o espacio abierto, o es una concentración pública, sin entrada conocida; `unknown` en el resto. Lo que pagan los participantes va en `entry`, no en `price`.
- `status`: `confirmed` | `provisional` (fecha sin confirmar oficialmente, o solo aparece en agregadores).
- `town`: nombre exacto de un municipio de `map.json` (`towns`). `venue`: lugar concreto o `null`.
- `name`, `desc`: `{"ca": "...", "es": "..."}`. Descripción corta y llana, sin adornos.
- `time`, `entry`, `priceNote`, `priceWhy`: `{"ca", "es"}` o `null`.
- `org`, `src` (URL https de la fuente), `srcName`, `checked`, `lon`, `lat`, `prov` (`08`, `17`, `25`, `43`).
- `links`: `[{"k": "web|ig|fb|x|yt|photos|doc|tickets|form", "url": "https://...", "label": {"ca", "es"} opcional}]`. Solo enlaces oficiales del organizador, la prueba o el circuito.
- `photoQ`: texto para buscar fotos de otras ediciones. `more`: `[]`.

## Fuentes

- Federació Catalana d'Automobilisme (fca.cat): calendarios y agenda.
- Federació Catalana de Vehicles Històrics (fcvh.cat): salidas y concentraciones.
- Organizadores: RallyClassics, V-Line Org, RACC Motorsport, Cerdanya Racing, Escuderia Lleida, Escuderia Tramsport, Classics Rent Services, Automobile Club de Monaco.
- Circuitos: Circuit de Barcelona-Catalunya, Circuit d'Osona.
- Agregadores (rallyplanner, rallyguide, carseto) solo para descubrir pruebas; si solo salen ahí, `status: provisional`.

No inventar datos: si algo no se puede confirmar, dejarlo en `null` o usar `unknown`/`provisional`.
