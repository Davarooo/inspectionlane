# Traspaso

**Estado (21 dic 2026):** sitio publicado en https://inspectionlane.com (HTTPS activo, sitemap en Search Console y Bing). Mapa con pines en el PR 2. Listas de PA, MO, MA, VT, HI, RI, CT, WI, NM y DE en el PR de `more-lists`: 27 de los 30 programas tienen lista. Fusionar a `main` construye, prueba y publica en GitHub Pages.

- Diseño v4 aprobado (amarillo de etiqueta + tinta, Schibsted Grotesk, logo medidor). Sin estética "IA": nada de degradados, emojis ni tarjetas con sombra.
- 29 estados + D.C. tienen programa hoy. Idaho (2023) y New Hampshire (2026) lo eliminaron.
- Solo se publica lo que dice una página oficial. No hay precios, horarios ni esperas por estación salvo donde el organismo los publica.
- Sin fichas por estación: 20.000 páginas casi vacías perjudicarían SEO y AdSense. Las estaciones van en páginas de ciudad (8 o más) y condado (3 o más).
- AdSense: `ADS_ENABLED = False` en `src/build.py` hasta la aprobación. ads.txt, meta y script ya están.
- Dominio en Namecheap. DNS para Pages: 4 registros A de `@` y CNAME `www` a `davarooo.github.io`.

- Mapa: Leaflet propio y teselas de OpenStreetMap, carga diferida. Coordenadas calculadas con los ficheros TIGER del Censo (`scripts/geocode_stations.py`), sin enviar direcciones a terceros. Si el tráfico crece mucho, cambiar de proveedor de teselas: OSM no garantiza servicio.

**Vigilar:** Ohio y Carolina del Norte (posible fin del test si la EPA aprueba), Luisiana (la EPA debe aprobar el fin del test de Baton Rouge; hasta entonces la Act 701 no rige en las cinco parroquias), precio de VEIP en Maryland (la ley lo ajusta por inflación: releer COMAR 11.11.05.06), máximos de Nevada 2027, lista de Ohio (es de 2023).

**Sin dato oficial verificado:** tarifas por condado en Utah, tarifa de emisiones en Virginia, precio en Indiana y Wisconsin, ZIP exactos de California fuera de los 34 condados de la DMV.

**Actualización automática:** cada lunes (`refresh.yml`, explicado en el README). Lee 21 listas oficiales, conserva la anterior si algo no cuadra y publica sola. CO, DC, DE, IL, IN, OR y dos condados de Utah (Weber y Cache) son listas cortas a mano: revisarlas de vez en cuando.

**Medición de visitas:** `CLOUDFLARE` en `src/build.py` (vacío = no se mide). Al llenarlo aparece también el apartado de la página de privacidad.

**Facilidad de uso (21 dic 2026):** al escribir un ZIP salen las 5 estaciones más cercanas aptas para ese condado (`suits()`), y las listas se ordenan por cercanía. El buscador entiende apodos, erratas y pueblos sin página propia. En el móvil hay menú en todas las páginas y el mapa no atrapa el dedo hasta tocarlo.

**Condados con emisiones (22 dic 2026):** los 56 de Texas, Georgia y Pensilvania (`FULL_COUNTY`) tienen página con todas sus estaciones, reglas del condado, oficina donde renovar y condados vecinos que prueban o no (`full_county_page()`, `data/neighbors.json`). En Pensilvania salen primero las que hacen emisiones. Falta: ninguna página oficial dice si en Texas vale probar en otro condado, así que no se afirma.

**Condados de Nueva York (prueba desde el 23 dic 2026):** 12 condados (`NY_FULL` en `places.py`) tienen página con todas las estaciones, pueblos, reglas y vecinos con su precio máximo (`ny_county_page()`). Conservan URL, título y H1. Los demás siguen con la página corta para comparar en Search Console; Oneida, Columbia y Westchester no se tocan porque ahí ya había posiciones. Para ampliar, añadir nombres a `NY_FULL`: sirve para todos menos Hamilton (2 estaciones) y Bronx, Brooklyn, Manhattan y Staten Island, que repetirían su página de ciudad. El tope de precio depende de dónde está la estación (VS-77), no de dónde vive el dueño. `NY_YEAR` sigue a `YEAR`. Los nombres de pueblos mal escritos se corrigen en `ALIAS` de `import_stations.py`.

**Listas:** Sin lista: Luisiana (la única es de 2017), Maine y Virginia Occidental. Virginia solo tiene la de emisiones: su Policía Estatal dice que no hay lista en línea de los ~4.200 talleres de seguridad, y la página explica cómo encontrar uno y da los 7 teléfonos oficiales. La de Pensilvania es de seguridad; quién hace emisiones sale de las listas por condado de drivecleanpa.state.pa.us, cruzadas por número de estación y ZIP (6.422 de 11.270).

**Paso 1 de la auditoría (21 dic 2026):** emisiones en Pensilvania, tarifas de Texas, años de Georgia para 2027, ZIP del Censo para Texas, Georgia y Vermont (`data/zip_fill.json`), enlaces a todos los ZIP de cada ciudad y campo `bring` ("qué llevar") en 18 estados, con la guía `/what-to-bring/`. Los demás estados no lo dicen en las páginas leídas. En enero de 2028 cambian los años de Georgia.

**Estudio de estaciones (21 dic 2026):** `/inspection-station-study/`. Vanegas decidió no escribir a prensa ni a terceros. Es una foto fija en `data/study`; no se mueve con la actualización semanal. Nueva edición: `scripts/study.py`, `scripts/study_chart.py`, cambiar `DATE` en `src/study.py` y releer la página. No afirmar nada sobre tiempos de espera: no hay datos. Massachusetts incluye ahora las licencias Class A, B y D.

**Códigos check engine (publicado el 22 dic 2026):** diez páginas en `/check-engine-light/<código>/` (tarea #66). `src/codes.py`: `RULES` es la tabla de estados que comparten todas y `CODES` lo propio de cada código. Aprobadas por Vanegas el 22 dic. Sin confirmar en página oficial: Ohio y Rhode Island, y tres condados de Utah (Davis, Utah y Weber).

**Luisiana 2027 (publicado el 23 dic 2026, con el sí de Vanegas):** los textos dicen "desde el 1 de enero de 2027". El 1 de enero, releer la página VIP QR de la OMV y la de Nueva Orleans, quitar la frase sobre multas y actualizar `checked`. Sin resolver en fuentes oficiales: el precio (18 $ según la DEQ, 8 $ según un cargo de la OMV en The Advocate), las normas de Nueva Orleans para 2027 y si en las cinco parroquias se sigue haciendo la parte de seguridad. Cuando la EPA apruebe el fin del test, Luisiana pasa a `ended`.

**Preparación para AdSense (25 dic 2026, tanda 1 aprobada por Vanegas y publicada el 25 dic; las tandas 2 y 3 esperan su sí):** las ciudades y los condados cortos cambian el bloque repetido por datos contados de las listas (`src/local.py`): calles con varias estaciones, sábados, tarifas publicadas, parte del condado, estaciones más cercanas fuera, condados vecinos (`data/neighbors_more.json`, de `scripts/import_neighbors.py`) y coches por estación (NC, NJ y PA, del estudio). Los estados sin inspección, Idaho y Nuevo Hampshire tienen reglas propias con enlace oficial en `src/none_facts.py`. About dice quién hace la web (`MAKER`), y el método lleva un registro de correcciones (`CORRECTIONS`): añadir una línea cada vez que se corrija una regla publicada.
- Las diez páginas de códigos ya no repiten la tabla de estados: está una sola vez en `/check-engine-light/#states` y cada código enlaza a su fila y muestra solo lo que cambia con él. En estados con pocas estaciones, cada ciudad dice qué códigos ZIP la tienen como la más cercana. Ambas cosas siguen las tandas (0 las deshace).
- Se publica por tandas. `WAVE` en `src/build.py`: 1 = páginas sin impresiones al 24 dic, 2 = páginas con impresiones, 3 = páginas con clics y ciudades de Nueva York, 0 = todo como estaba. La lista está en `data/waves.json`. Para ver otra tanda sin publicarla: `WAVE=3 python src/build.py`. Esperar a ver Search Console entre una tanda y la siguiente.
- No cambian en ninguna tanda: URL, títulos, descripciones, H1, encabezados que ya había, ni el recuadro de respuesta (lo vigila `test_batches_never_touch_what_ranks`). Excepciones: dos frases cortadas en Maryland ("Vehicles or Baltimore City") e Indiana ("9,000 lbs,."), que se corrigen en todas las tandas, y la línea de fuentes de las páginas de códigos.
- Las páginas de condado de Nueva York no cambian en ninguna tanda.
- El día que se publique, ejecutar el build y guardar `data/lastmod.json` de ese día.
- Tras la aprobación de AdSense, antes de `ADS_ENABLED`: activar en AdSense el mensaje de consentimiento para Europa y Reino Unido, y contarlo en `/privacy/`.

**Año de los títulos:** `YEAR` en `src/build.py` cambia todos los títulos y las edades de Nueva York. Cada enero: releer las reglas y subir `YEAR`. `LAST_YEAR` está vacío desde el 25 dic 2026: sirve para dejar un estado un año atrás si falta un dato oficial. Los tres que faltaban, resueltos:
- Connecticut: la ley (sección 14-164b) exime cuando el año actual menos el año de modelo da 25 o más. En 2027, 2002 y anteriores.
- Oregón: la regla OAR 340-256-0300 exime hasta el 1 de enero del cuarto año tras el año de modelo. En 2027, 2025 y posteriores, y 2024 si el registro vence antes de 2028.
- New Hampshire: sin inspección; el recurso y la EPA siguen pendientes, y la página lo avisa.

Cambiar cada enero en `states.py`: los años de Connecticut y Oregón, los modelos de Georgia, el máximo de Nevada y el mínimo de reparaciones de Illinois ($1,176 es el de 2026). Vigilar la EPA: Carolina del Norte (expediente EPA-R04-OAR-2025-0305), Ohio (pidió el 4 dic 2026 terminar E-Check; acabaría el 30 jun 2027), New Hampshire y las cinco parroquias de Luisiana. Un cambio de año en el título no mueve la fecha del sitemap. El estudio conserva "2026" porque es una foto fija.

**Revisión de reglas (23 dic 2026):** los 29 estados y D.C. comparados otra vez con páginas oficiales (Luisiana se había leído ese mismo día). Corregidos Utah (1995 y anteriores exentos desde el 1 oct 2026, anual desde los seis años cumplidos, diésel de Utah County de 1998 a 2021), Pensilvania (la exención por 5,000 millas exige un año con el coche), Ohio (el 30 % solo aplica a la prueba de escape), y exenciones que faltaban en Misuri e Indiana. La web del condado de Salt Lake aún muestra años anteriores a 1996; se sigue la ley estatal y la DMV.

**Revisión de enlaces (23 dic 2026):** de 257 enlaces externos, 4 daban 404 y se cambiaron (manual de la Policía de Virginia Occidental, reglamento y guía de Salt Lake, informe de Ohio). Los sitios que rechazan visitas automáticas salen como "not checked". Los 25 condados de Pensilvania coinciden con la publicación 763 de PennDOT. Maryland cobra $30 en estación y $26 en quiosco (COMAR 11.11.05.06, leído el 23 dic). Vigilar: el condado de Salt Lake propone cambiar su reglamento #22 (audiencia el 28 ene 2027; excluiría 1995 y anteriores y subiría el gasto mínimo para la exención).

**Datos para buscadores e IA (23 dic 2026, rama geo-citas, en PR):** `src/geo.py` genera llms.txt, robots.txt (bots de búsqueda e IA nombrados), JSON-LD y un resumen de 40 a 60 palabras con fuentes y fecha en la portada, `/states/` y las 10 guías. Las páginas de estado, condado y ciudad no se tocaron: ya tenían su respuesta con fuente y fecha. Si al actualizar una regla falla `test_answer_boxes_match_the_state_rules`, releer la frase en `FACTS` y corregirla junto con `uses`. "Last verified" sale de `checked` en `states.py` (la fecha más antigua de los estados citados). JSON-LD: Organization, WebSite, WebApplication (buscador por ZIP), Dataset (listas y estudio) y FAQPage en las guías. Sin `sameAs`: el Pinterest es el de los calendarios.

**Ohio corregido (23 dic 2026, rama ohio-regla-2026, en PR):** la regla OAC 3745-26-12 cambió el 21 ago 2026 y la web seguía la versión anterior, porque la fuente era la copia de law.cornell.edu. Ahora: exentos los nuevos seis años (híbridos siete), los eléctricos y los híbridos enchufables, sin trámite previo; la regla ya no menciona la mejora del 30 %. Leído en una copia de codes.ohio.gov del 18 dic. Sin publicar por falta de confirmación: el certificado por declaración jurada de la sección 3704.14.

**Revisión de fuentes de terceros o antiguas (23 dic 2026):** contrastados con fuente oficial Texas, Hawái, Illinois, Wisconsin y Utah, sin errores. Vermont: las reglas más suaves rigen desde el 1 sep (no el 1 jul). Indiana: aviso nuevo por la ley SEA 103. Utah: aviso nuevo por la multa de $1.000 desde el 1 ene 2027. Pensilvania: exenciones confirmadas con el boletín SI24-01 de PennDOT; el código oficial (pacodeandbulletin.gov) no deja leerlo desde aquí. No se releyó cada dato de los estados cuya fuente ya era la página oficial.
