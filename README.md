# Viaje Europa 2027 · Semana Santa

Itinerario estático para Oscar, Verónica y doña Bernarda (21 mar – 10 abr 2027).
Mismo motor que el sitio de Japón: HTML, CSS y JavaScript sin framework, con mapas Leaflet
y rutas OSRM.

## Cómo verlo

Los datos se cargan con `fetch`, así que hay que abrirlo con un servidor local:

```bash
cd ~/Documents/viaje-europa/web
python3 -m http.server 8765
```

Luego abrir <http://localhost:8765>. El filtro por viajero se guarda en la URL (`?p=oscar,veronica`).

## Regenerar el sitio

Todo sale de `scripts/build_itinerary.py`. Los eventos, precios, hoteles y alertas están
declarados ahí; después de editar, correr:

```bash
python3 scripts/build_itinerary.py
```

Esto escribe `data/itinerary.json` y las 21 páginas `dias/2027-03-21.html` a `dias/2027-04-10.html`.

## Tasas y supuestos

- **EUR → COP:** 3.762 (cotización del 2 dic 2026, Xe / Bloomberg Línea). Está en `EUR_TO_COP`.
- **USD → EUR:** 0.85, aproximado a partir del tiquete de Avianca (3.185 COP/USD). Está en `USD_TO_EUR`.
  Los precios de Civitatis están en US$ por persona (tarifa "desde") y se convierten con esta tasa.
- **Totales por persona:** suman una comida estimada por día (`foodBudgetEUR`) más las entradas y
  tiquetes por persona. **El hospedaje no se suma**: los hoteles aún no están elegidos y sus precios
  aparecen en la descripción del evento de check-in.

## Estados de reserva

| Estado | Significado |
|---|---|
| `ready` | Confirmado (vuelos Avianca AMDZQR) |
| `needs_reservation` | Hay que reservar (hoteles, trenes, vuelos internos, visitas guiadas) |
| `needs_ticket` | Falta comprar entrada (Casa Batlló, solo con audioguía) |
| `walk_in` | Entrada libre o sin reserva (misas y actos del Papa, Vía Crucis) |

## Fuentes

- **Vuelos y asientos:** e-tickets Avianca de Oscar, Verónica y Bernarda (reserva AMDZQR, emitida el 23 oct 2026).
- **Audiencia General (24 mar):** calendario de la Prefectura de la Casa Pontificia.
- **Horarios de Semana Santa:** calendario de vatican.va de 2026. Los de 2027 aún no están publicados.
- **Visitas guiadas:** páginas de Civitatis revisadas el 2 dic 2026 (precios de referencia, no de disponibilidad).

## Pendientes antes de viajar

- Dirección exacta de la casa de la hija de doña Bernarda en Barcelona.
- Comprar vuelo Barcelona → Roma (23 mar), tren Roma → Florencia (30 mar), tren Florencia → Milán (2 abr) y vuelo Milán → Barcelona (3 abr).
- Elegir hotel en Roma, Florencia y Milán (las tres opciones de cada ciudad están en su check-in).
- Confirmar horarios de Semana Santa 2027 cuando el Vaticano los publique.
- Verificar ETIAS/EES y el seguro de viaje con cobertura Schengen.
