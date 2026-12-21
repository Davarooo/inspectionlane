# Traspaso

**Estado (21 dic 2026):** sitio publicado en https://inspectionlane.com (HTTPS activo, sitemap en Search Console y Bing). Mapa con pines y listas de GA, VA, NV, NC e IL en el PR de `station-maps`. Fusionar a `main` construye, prueba y publica en GitHub Pages.

- Diseño v4 aprobado (amarillo de etiqueta + tinta, Schibsted Grotesk, logo medidor). Sin estética "IA": nada de degradados, emojis ni tarjetas con sombra.
- 29 estados + D.C. tienen programa hoy. Idaho (2023) y New Hampshire (2026) lo eliminaron.
- Solo se publica lo que dice una página oficial. No hay precios, horarios ni esperas por estación salvo donde el organismo los publica.
- Sin fichas por estación: 20.000 páginas casi vacías perjudicarían SEO y AdSense. Las estaciones van en páginas de ciudad (8 o más) y condado (3 o más).
- AdSense: `ADS_ENABLED = False` en `src/build.py` hasta la aprobación. ads.txt, meta y script ya están.
- Dominio en Namecheap. DNS para Pages: 4 registros A de `@` y CNAME `www` a `davarooo.github.io`.

- Mapa: Leaflet propio y teselas de OpenStreetMap, carga diferida. Coordenadas calculadas con los ficheros TIGER del Censo (`scripts/geocode_stations.py`), sin enviar direcciones a terceros. Si el tráfico crece mucho, cambiar de proveedor de teselas: OSM no garantiza servicio.

**Vigilar:** Ohio y Carolina del Norte (posible fin del test si la EPA aprueba), Luisiana (cambio el 1 ene 2027), precio de VEIP en Maryland, máximos de Nevada 2027, lista de Ohio (es de 2023).

**Sin dato oficial verificado:** tarifa en Travis y Williamson (TX), tarifas por condado en Utah, tarifa de emisiones en Virginia, precio en Indiana y Wisconsin, ZIP exactos de California fuera de los 34 condados de la DMV.

**Siguiente:** lista de estaciones de más estados (MO, WI, MA, TN y otros). Pensilvania no tiene lista utilizable: su buscador no responde. Refresco mensual de listas.
