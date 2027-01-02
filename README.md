# Índigos

**Camina y pinta tu ciudad.**

Prototipo de un juego de exploración: el mapa real de Pachuca empieza cubierto de niebla y se descubre conforme te mueves, a pie, en bici o en coche.

- **Modo simulado:** toca el mapa o "Explorar solo" (se activa en Ajustes).
- **Modo GPS:** toca "Iniciar recorrido" y permite la ubicación. Necesita HTTPS y la pantalla encendida.

El avance se guarda solo en el navegador de cada teléfono.

## Archivos

- `index.html`: la aplicación. Las reglas (radio, porcentaje para completar, distancias) y el correo de contacto (`CORREO`) están al inicio del script; la experiencia y los niveles, en `XP` y `PASO`; los títulos y premios, en `TIT`, `LV` y `PREM`.
- `estilo.css`: diseño visual. `arte.js`: ilustraciones propias en SVG.
- `iconos/` y `manifest.webmanifest`: icono y datos para instalarla en el teléfono. Se regeneran con `node datos/iconos.js`.
- `mapa.json`: calles, colonias, lugares, secretos y límite explorable. Lo genera `datos/construir.py`; `datos/orden.json` conserva la numeración anterior de las colonias para no perder avances.
- `datos/`: `extraer.py` descarga los datos abiertos y `construir.py` los compacta. Requieren `pyarrow` y `shapely`; se ejecutan dentro de esa carpeta.
- `pruebas/`: pruebas con Playwright. Ejemplo: `node pruebas/prueba.js /tmp`.

## Datos del mapa

© colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright) y [Overture Maps Foundation](https://overturemaps.org), con licencia ODbL. Los límites de las colonias son aproximados.
