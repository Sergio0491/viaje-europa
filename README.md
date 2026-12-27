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
  tiquetes por persona. Los hoteles (Roma 2.425.914 COP y Florencia 1.435.669 COP, total para los tres)
  se suman en el día del check-in. Lo pagado en pesos solo entra en el total en COP.

## Estados de reserva

| Estado | Significado |
|---|---|
| `ready` | Confirmado (vuelos Avianca, Ryanair FR6341 y Vueling VY6079, tren Frecciarossa 9424, traslado Fiumicino–hotel, y hoteles de Roma y Florencia) |
| `needs_reservation` | Hay que reservar (visitas guiadas) o pedir boleto gratuito (celebraciones del Papa en la basílica) |
| `needs_ticket` | Falta comprar entrada (Casa Batlló, solo con audioguía) |
| `walk_in` | Entrada libre o sin reserva (Misa de Pascua, Urbi et Orbi, Regina Caeli, Vía Crucis) |

## Fuentes

- **Vuelos y asientos:** e-tickets Avianca de Oscar, Verónica y Bernarda (emitidos el 23 oct 2026).
- **Coliseo y metro en Viernes Santo:** cierres de 2026 (colosseo.it y ATAC), revisados el 27 dic 2026.
- **Horarios de Semana Santa:** calendario de vatican.va de 2026. Los de 2027 aún no están publicados.
- **Boletos de Semana Santa:** oficina de visitantes del Pontifical North American College (pnac.org), revisada el 27 dic 2026.
- **Visitas guiadas:** páginas de Civitatis revisadas el 2 dic 2026 (precios de referencia, no de disponibilidad).

## Pendientes antes de viajar

- Dirección exacta de la casa de la hija de doña Bernarda en Barcelona.
- Confirmar el equipaje incluido en los vuelos Barcelona → Roma (Ryanair FR6341, 25 mar, 18:35–20:30) y Florencia → Barcelona (Vueling VY6079, 1 abr, 17:50–19:45).
- Confirmar en el billete precio exacto (aprox. 450.000 COP) y hora de llegada (aprox. 16:00) del tren Roma → Florencia (Frecciarossa 9424, 29 mar, 14:30).
- Confirmar con los hoteles (Viale Giulio Cesare Guest House y Hotel Canada) horarios, maletas y ascensor.
- Pedir los boletos gratuitos de la Pasión del Señor y la Vigilia Pascual, y revisar si la Misa de Pascua pide boleto en 2027.
- Confirmar horarios de Semana Santa 2027 cuando el Vaticano los publique.
- Verificar ETIAS/EES y el seguro de viaje con cobertura Schengen.
