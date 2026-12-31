# Explorador Pachuca

Prototipo de un juego de exploración: el mapa real de Pachuca empieza cubierto de niebla y se descubre conforme te mueves, a pie, en bici o en coche.

- **Modo simulado:** toca el mapa o "Explorar solo".
- **Modo GPS:** toca "GPS" y permite la ubicación. Necesita HTTPS y la pantalla encendida.

El avance se guarda solo en el navegador de cada teléfono.

## Archivos

- `index.html`: la aplicación completa. Las reglas (radio, porcentaje para completar, distancias) están al inicio del script.
- `mapa.json`: calles, colonias, lugares y secretos. Lo genera `datos/construir.py`.
- `datos/`: `extraer.py` descarga los datos abiertos y `construir.py` los compacta. Requieren `pyarrow` y `shapely`; se ejecutan dentro de esa carpeta.
- `pruebas/`: pruebas con Playwright. Ejemplo: `node pruebas/prueba.js /tmp`.

## Datos del mapa

© colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright) y [Overture Maps Foundation](https://overturemaps.org), con licencia ODbL. Los límites de las colonias son aproximados.
