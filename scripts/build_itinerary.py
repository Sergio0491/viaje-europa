#!/usr/bin/env python3
"""Genera data/itinerary.json y las 21 páginas dias/YYYY-MM-DD.html del viaje Europa 2027.

Los datos viven declarados en este script (no hay Excel de origen).
Correr desde cualquier carpeta:

    python3 scripts/build_itinerary.py

Fuentes principales:
- E-tickets Avianca, reserva AMDZQR (horarios y asientos exactos).
- Plan del viaje Europa 2027 (ruta, hospedaje, visitas guiadas, validación Civitatis 2 dic 2026).
- Calendario de Semana Santa de vatican.va (2026) y calendario de la Prefectura de la Casa
  Pontificia (audiencias 24 y 31 mar 2027). Los horarios de 2027 aún no están publicados.
"""

import datetime as dt
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# --- Tasas de cambio (ajustar aquí) -----------------------------------------
EUR_TO_COP = 3762  # 1 EUR, 2 dic 2026 (Xe, Bloomberg Línea)
USD_TO_EUR = 0.85  # aproximado: 3.185 COP/USD (tiquete Avianca) / 3.762 COP/EUR

SOURCE = "Plan del viaje Europa 2027 (2 dic 2026)"
SOURCE_AVIANCA = "E-ticket Avianca, reserva AMDZQR (emitido 23 oct 2026)"

WEEKDAYS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

TRAVELERS = [
    {"id": "oscar", "name": "Oscar Arley Franco Garzón", "short": "Oscar"},
    {"id": "veronica", "name": "Verónica Andrea Gil Silva", "short": "Verónica"},
    {"id": "bernarda", "name": "Bernarda de Jesús Garzón de Franco", "short": "Bernarda"},
]

# key: (nombre visible, búsqueda para Google Maps, lat, lng)
PLACES = {
    "MDE": ("Aeropuerto José María Córdova (MDE)", "Aeropuerto José María Córdova Medellín", 6.1645, -75.4231),
    "BOG": ("Aeropuerto El Dorado (BOG)", "Aeropuerto El Dorado Bogotá", 4.7016, -74.1469),
    "BCN": ("Aeropuerto El Prat (BCN)", "Aeropuerto Josep Tarradellas Barcelona-El Prat", 41.2974, 2.0833),
    "LIN": ("Aeropuerto Linate (LIN)", "Aeropuerto Milano Linate", 45.4454, 9.2767),
    "FCO": ("Aeropuerto Fiumicino (FCO)", "Aeropuerto Leonardo da Vinci Fiumicino", 41.8003, 12.2389),
    "CASA_BCN": ("Casa de la hija de doña Bernarda", "Barcelona centro (dirección por confirmar)", 41.3874, 2.1686),
    "HOTEL_ROMA": ("Hotel en Roma (Borgo/Prati, por elegir)", "Borgo Pio, Roma", 41.9028, 12.4585),
    "SAN_PEDRO": ("Plaza de San Pedro", "Plaza de San Pedro, Ciudad del Vaticano", 41.9022, 12.4539),
    "SAN_PEDRO_BASI": ("Basílica de San Pedro", "Basílica de San Pedro, Ciudad del Vaticano", 41.9022, 12.4577),
    "MUSEOS_VAT": ("Museos Vaticanos", "Museos Vaticanos, Ciudad del Vaticano", 41.9065, 12.4536),
    "COLISEO": ("Coliseo", "Coliseo, Roma", 41.8902, 12.4922),
    "TERMINI": ("Estación Roma Termini", "Stazione Roma Termini", 41.9010, 12.5018),
    "PLAZA_ESPANA": ("Plaza de España (Roma)", "Piazza di Spagna, Roma", 41.9058, 12.4823),
    "TREVI": ("Fontana di Trevi", "Fontana di Trevi, Roma", 41.9009, 12.4833),
    "PANTEON": ("Panteón", "Panteón, Roma", 41.8986, 12.4769),
    "NAVONA": ("Piazza Navona", "Piazza Navona, Roma", 41.8992, 12.4731),
    "HOTEL_FLO": ("Hotel en Florencia (Santa Maria Novella, por elegir)", "Santa Maria Novella, Firenze", 43.7752, 11.2470),
    "SMN": ("Estación Firenze Santa Maria Novella", "Stazione Firenze Santa Maria Novella", 43.7762, 11.2483),
    "UFFIZI": ("Galería Uffizi", "Galleria degli Uffizi, Firenze", 43.7677, 11.2553),
    "DUOMO_FLO": ("Catedral de Florencia (Duomo)", "Duomo di Firenze", 43.7731, 11.2560),
    "PONTE": ("Ponte Vecchio", "Ponte Vecchio, Firenze", 43.7680, 11.2531),
    "SIGNORIA": ("Piazza della Signoria", "Piazza della Signoria, Firenze", 43.7693, 11.2558),
    "PIAZZALE": ("Piazzale Michelangelo", "Piazzale Michelangelo, Firenze", 43.7629, 11.2650),
    "SAN_LORENZO": ("Piazza San Lorenzo (Florencia)", "Piazza San Lorenzo, Firenze", 43.7735, 11.2540),
    "MIL_CENTRAL": ("Estación Milano Centrale", "Stazione Milano Centrale", 45.4864, 9.2043),
    "HOTEL_MIL": ("Hotel en Milán (cerca de Centrale, por elegir)", "Via Boscovich 57, Milano", 45.4793, 9.2090),
    "DUOMO_MIL": ("Catedral de Milán (Duomo)", "Duomo di Milano", 45.4641, 9.1919),
    "GALERIA": ("Galería Vittorio Emanuele II", "Galleria Vittorio Emanuele II, Milano", 45.4654, 9.1900),
    "CENA": ("Santa Maria delle Grazie (Última Cena)", "Santa Maria delle Grazie, Milano", 45.4660, 9.1706),
    "SFORZA": ("Castillo Sforzesco", "Castello Sforzesco, Milano", 45.4703, 9.1796),
    "SAN_AMBROGIO": ("Basílica de San Ambrosio", "Basilica di Sant'Ambrogio, Milano", 45.4658, 9.1738),
    "CAMP_NOU": ("Spotify Camp Nou", "Spotify Camp Nou, Barcelona", 41.3809, 2.1228),
    "SAGRADA": ("Sagrada Familia", "Basílica de la Sagrada Familia, Barcelona", 41.4036, 2.1744),
    "PARC_GUELL": ("Park Güell", "Park Güell, Barcelona", 41.4145, 2.1527),
    "GOTICO": ("Barrio Gótico (Plaça de Catalunya)", "Plaça de Catalunya, Barcelona", 41.3870, 2.1700),
    "BATLLO": ("Casa Batlló", "Casa Batlló, Barcelona", 41.3917, 2.1649),
    "MONTJUIC": ("Castillo de Montjuïc", "Castell de Montjuïc, Barcelona", 41.3703, 2.1663),
    "MONTSERRAT": ("Monasterio de Montserrat", "Monestir de Montserrat", 41.5932, 1.8376),
}


def P(key):
    name, query, lat, lng = PLACES[key]
    return {"name": name, "query": query, "lat": lat, "lng": lng}


def F(code, severity, message):
    """Alerta de un evento o día. severity: critical | high | medium | low."""
    return {"code": code, "severity": severity, "message": message}


def C(item, amount, currency="EUR", per_person=True):
    return {"item": item, "amount": amount, "currency": currency, "perPerson": per_person}


def usd(item, usd_amount):
    """Precio de Civitatis (US$ por persona, tarifa 'desde') convertido a EUR."""
    return C(f"{item} (US${usd_amount} según Civitatis)", round(usd_amount * USD_TO_EUR, 2), "EUR", True)


def E(
    start,
    end,
    title,
    category,
    status="na",
    *,
    frm=None,
    to=None,
    mode="none",
    dur=0,
    notes="",
    inferred=True,
    detail="",
    desc="",
    costs=(),
    flags=(),
    res="",
    bring=(),
    dont=(),
    source=None,
):
    """Evento de un día. Las horas son inferidas salvo que inferred=False."""
    return {
        "start": start,
        "end": end,
        "title": title,
        "category": category,
        "status": status,
        "frm": frm,
        "to": to,
        "mode": mode,
        "dur": dur,
        "notes": notes,
        "inferred": inferred,
        "detail": detail,
        "desc": desc,
        "costs": list(costs),
        "flags": list(flags),
        "res": res,
        "bring": list(bring),
        "dont": list(dont),
        "source": source or SOURCE,
    }


DAYS_RAW = []


def day(date, city, title, summary, center, hotel, food, events, day_flags=(), bring=(), avoid=()):
    DAYS_RAW.append(
        {
            "date": date,
            "city": city,
            "title": title,
            "summary": summary,
            "center": center,
            "hotel": hotel,
            "food": food,
            "events": events,
            "day_flags": list(day_flags),
            "bring": list(bring),
            "avoid": list(avoid),
        }
    )


HOTEL_CASA = {"name": "Casa de la hija de doña Bernarda", "group": "Casa de la hija (Barcelona)"}
HOTEL_ROMA = {"name": "Roma: hotel por elegir (3 opciones)", "group": "Roma (Borgo / Prati)"}
HOTEL_FLO = {"name": "Florencia: hotel por elegir (3 opciones)", "group": "Florencia (Santa Maria Novella)"}
HOTEL_MIL = {"name": "Milán: hotel por elegir (3 opciones)", "group": "Milán (Centrale)"}
EN_TRANSITO = {"name": "En tránsito (sin hotel)", "group": "En tránsito"}

# ---------------------------------------------------------------------------
# 21 días
# ---------------------------------------------------------------------------

day(
    "2027-03-21",
    "En tránsito",
    "Medellín → Bogotá → Barcelona",
    "Vuelo Avianca con conexión en Bogotá. Noche en el avión.",
    P("BCN"),
    EN_TRANSITO,
    15,
    [
        E(
            "12:40",
            "13:35",
            "Vuelo AV9301: Medellín → Bogotá",
            "vuelo",
            "ready",
            frm=P("MDE"),
            to=P("BOG"),
            mode="flight",
            dur=55,
            inferred=False,
            notes="Avianca, tarifa Classic. Asientos: Verónica 04A, Oscar 04B, Bernarda 04C. Una pieza de equipaje en bodega por persona.",
            detail="Confirmado. Reserva Avianca AMDZQR.",
            desc="Llegar al aeropuerto José María Córdova al menos 2 horas antes. Tener a la mano el pasaporte de los tres y los e-tickets en el celular. Check-in y entrega de maletas en el mostrador de Avianca.",
            costs=[C("Tiquetes Avianca AMDZQR, ida y regreso (total por persona)", 3305041, "COP")],
            res="AMDZQR",
            source=SOURCE_AVIANCA,
            bring=["Pasaporte de cada uno", "E-tickets (PDF) en el celular"],
            dont=["Dar por hecho que el equipaje de mano va incluido: el e-ticket confirma una pieza en bodega"],
        ),
        E(
            "16:05",
            "08:15 (+1)",
            "Vuelo AV18: Bogotá → Barcelona (10 h 10 min)",
            "vuelo",
            "ready",
            frm=P("BOG"),
            to=P("BCN"),
            mode="flight",
            dur=610,
            inferred=False,
            notes="Avianca, Terminal 1 en Bogotá. Asientos: Verónica 14D, Oscar 14E, Bernarda 14F.",
            detail="Confirmado. Reserva Avianca AMDZQR.",
            desc="Conexión de 2 h 30 min en Bogotá, en la misma terminal. Llegada el lunes 22 de marzo a las 08:15 al aeropuerto de El Prat. Es un vuelo nocturno: conviene cenar en Bogotá y llevar algo para dormir.",
            flags=[F("CONEXION_BOG", "low", "Conexión de 2 h 30 min en Bogotá, en la misma terminal.")],
            res="AMDZQR",
            source=SOURCE_AVIANCA,
        ),
    ],
    day_flags=[
        F(
            "DOCUMENTOS",
            "high",
            "Pasaporte vigente para los tres. Revisar el requisito de ETIAS/EES y contratar el seguro de viaje con cobertura Schengen antes de salir.",
        )
    ],
    bring=["Pasaportes vigentes de los tres", "E-tickets y código AMDZQR", "Seguro de viaje con cobertura Schengen", "Adaptador de enchufe tipo C/F", "Medicinas en el equipaje de mano"],
    avoid=["Dar por hecho que el equipaje de mano va incluido sin revisar la tarifa"],
)

day(
    "2027-03-22",
    "Barcelona",
    "Llegada a Barcelona",
    "Llegada a las 08:15 y descanso en la casa de la hija de doña Bernarda.",
    P("CASA_BCN"),
    HOTEL_CASA,
    20,
    [
        E(
            "08:30",
            "10:30",
            "Migración, maletas y traslado a casa de la hija",
            "traslado",
            "na",
            frm=P("BCN"),
            to=P("CASA_BCN"),
            mode="taxi",
            dur=40,
            notes="Taxi desde El Prat, tarifa aprox. 40 € a Barcelona centro (por confirmar).",
            detail="Sin reserva. Taxi o Aerobús.",
            desc="Pasar migración y recoger las maletas de los tres. Pedir el taxi en la zona oficial del aeropuerto. Tener la dirección exacta de la casa en el celular: todavía no está confirmada.",
            costs=[C("Taxi aeropuerto → casa (aprox., por grupo)", 40, "EUR", False)],
            flags=[F("DIRECCION_PENDIENTE", "high", "La dirección exacta de la casa de la hija no está en el plan. Confirmarla antes de viajar.")],
        ),
        E(
            "10:30",
            "14:00",
            "Descanso en familia y almuerzo",
            "libre",
            "na",
            to=P("CASA_BCN"),
            detail="Sin reserva.",
            desc="Dejar las maletas y descansar después del vuelo nocturno. Primer día sin actividades programadas.",
        ),
        E(
            "17:00",
            "19:30",
            "Paseo a pie por el Barrio Gótico",
            "libre",
            "walk_in",
            to=P("GOTICO"),
            mode="walk",
            dur=25,
            notes="A pie desde el centro, unos 25 min. Si la casa está lejos, tomar metro.",
            detail="Sin reserva.",
            desc="Caminata suave por el Barrio Gótico y la catedral. Buen primer contacto con Barcelona, sin esfuerzo para doña Bernarda.",
        ),
    ],
    bring=["Pasaportes", "Dirección de la casa en el celular"],
    avoid=["Planear actividades el primer día: el vuelo llega a las 08:15"],
)

day(
    "2027-03-23",
    "Barcelona → Roma",
    "Vuelo a Roma",
    "Vuelo directo de Barcelona a Fiumicino y llegada al hotel de Borgo, a pasos del Vaticano.",
    P("HOTEL_ROMA"),
    HOTEL_ROMA,
    30,
    [
        E(
            "11:00",
            "11:45",
            "Traslado a El Prat",
            "traslado",
            "na",
            frm=P("CASA_BCN"),
            to=P("BCN"),
            mode="taxi",
            dur=35,
            notes="Taxi o Aerobús. Salir con 2 h de margen para el vuelo.",
            detail="Sin reserva.",
            desc="Llevar las maletas de los tres. Pedir el taxi con tiempo; en Semana Santa las calles cerca del aeropuerto pueden tener tráfico.",
        ),
        E(
            "14:00",
            "16:10",
            "Vuelo Barcelona → Roma (Fiumicino)",
            "vuelo",
            "needs_reservation",
            frm=P("BCN"),
            to=P("FCO"),
            mode="flight",
            dur=130,
            notes="Vuelo directo de unas 2 h (Vueling o ITA, por confirmar).",
            detail="Por comprar. Vuelo directo BCN–FCO para los tres (Vueling o ITA). Precio por cotizar.",
            desc="Comprar cuanto antes: Semana Santa sube los precios. Llegar al aeropuerto 2 h antes. Desde Fiumicino, el tren Leonardo Express llega a Termini en unos 32 min; el taxi a Borgo cuesta una tarifa fija de aprox. 50 €.",
            flags=[F("VUELO_SIN_COMPRAR", "high", "Vuelo Barcelona → Roma sin comprar. Comprar en cuanto se confirme el horario.")],
        ),
        E(
            "17:30",
            "19:00",
            "Traslado al hotel en Roma",
            "traslado",
            "na",
            frm=P("FCO"),
            to=P("HOTEL_ROMA"),
            mode="taxi",
            dur=50,
            notes="Taxi de tarifa fija aprox. 50 € (o Leonardo Express a Termini y luego metro).",
            detail="Sin reserva.",
            desc="Llegar al hotel de Borgo o Prati y dejar las maletas. El check-in depende de la opción de hotel que se elija.",
        ),
        E(
            "19:00",
            "20:00",
            "Check-in en hotel de Roma (elegir 1 de 3 opciones)",
            "hotel",
            "needs_reservation",
            to=P("HOTEL_ROMA"),
            detail="Reservar antes de Semana Santa. Habitación triple para 3 personas.",
            desc="Opción 1: Pensión BoRooms (Borgo Pio 203), desde unos 77 € por noche; habitación estándar para 3, 17 m², con cocina, a unos 600 m de San Pedro. Opción 2: Borgo Pio 91, desde unos 87 € por noche; apartamento a pocos pasos de la plaza (confirmar que la capacidad sea para 3). Opción 3: Trianon Borgo Pio Aparthotel (Piazza delle Vaschette 13), desde unos 190 € por noche; apartamentos con cocina y desayuno en la terraza con vista a la cúpula. Precios de noviembre y diciembre de 2026 para otras fechas: en Semana Santa suben. Confirmar cancelación gratuita.",
            flags=[F("HOTEL_SIN_RESERVA", "high", "Hotel de Roma sin reservar. Es la reserva más urgente por la alta demanda de Semana Santa.")],
        ),
    ],
    bring=["Documentos de los tres", "Maletas con etiqueta"],
    avoid=["Llegar al aeropuerto justo a tiempo"],
)

day(
    "2027-03-24",
    "Roma",
    "Audiencia General del Papa",
    "Primer encuentro con el Papa en la Plaza de San Pedro, y free tour de Roma por la tarde.",
    P("SAN_PEDRO"),
    HOTEL_ROMA,
    30,
    [
        E(
            "08:45",
            "09:30",
            "Caminar al Vaticano",
            "traslado",
            "na",
            frm=P("HOTEL_ROMA"),
            to=P("SAN_PEDRO"),
            mode="walk",
            dur=12,
            notes="A pie desde Borgo, unos 10 a 12 min.",
            detail="Sin reserva.",
            desc="Salir temprano: la plaza se llena y los controles de seguridad toman tiempo.",
        ),
        E(
            "10:00",
            "11:30",
            "Audiencia General del Papa (Plaza de San Pedro)",
            "papal",
            "needs_reservation",
            to=P("SAN_PEDRO"),
            mode="walk",
            detail="Boleto gratuito, solicitado a la Prefectura de la Casa Pontificia (registro previo en su sitio).",
            desc="Llegar 1 h antes: hay controles de seguridad con detector de metal. El boleto es gratuito pero obligatorio; imprimirlo o llevarlo en el celular. Es un acto religioso: no hay guía. Llevar agua y sombrero.",
            flags=[
                F(
                    "AUDIENCIA_CONFIRMAR",
                    "medium",
                    "La audiencia del 24 de marzo de 2027 aparece en el calendario de la Prefectura. El horario de las 10:00 viene del patrón de 2026: confirmar en eventi.pontificalisdomus.va antes de viajar.",
                )
            ],
            res="Solicitud de boletos en eventi.pontificalisdomus.va",
        ),
        E(
            "15:00",
            "17:30",
            "Free tour de Roma en español (Plaza de España)",
            "tour",
            "needs_reservation",
            to=P("PLAZA_ESPANA"),
            mode="walk",
            dur=0,
            detail="Reserva gratuita en Civitatis. Se paga propina al guía.",
            desc="Recorrido a pie por el centro histórico con guía en español. Punto de encuentro en la Plaza de España. Acepta hasta 6 personas por reserva, así que los tres caben.",
            costs=[C("Free tour: sin precio fijo (propina al guía)", 0, "EUR", True)],
        ),
    ],
    bring=["Boleto de la audiencia (impreso o en el celular)", "Documento de identidad", "Calzado cómodo"],
    avoid=["Llegar tarde: la plaza cierra accesos con controles"],
)

day(
    "2027-03-25",
    "Roma",
    "Jueves Santo: Misa Crismal y tarde libre",
    "Misa Crismal en San Pedro por la mañana; tarde libre por Trevi, el Panteón y Piazza Navona.",
    P("TREVI"),
    HOTEL_ROMA,
    30,
    [
        E(
            "08:45",
            "09:30",
            "Caminar a la Basílica de San Pedro",
            "traslado",
            "na",
            frm=P("HOTEL_ROMA"),
            to=P("SAN_PEDRO_BASI"),
            mode="walk",
            dur=12,
            detail="Sin reserva.",
            desc="A pie desde Borgo.",
        ),
        E(
            "09:30",
            "11:30",
            "Misa Crismal (Jueves Santo), Basílica de San Pedro",
            "misa",
            "walk_in",
            to=P("SAN_PEDRO_BASI"),
            mode="walk",
            detail="Entrada libre, sin boleto. Llegar temprano.",
            desc="Misa del Papa con la bendición de los santos óleos. En 2026 empezó a las 9:30 (horario del año pasado; confirmar). Hay controles de seguridad y colas. Vestir con hombros y rodillas cubiertos.",
        ),
        E(
            "15:30",
            "17:30",
            "Tarde libre: Fontana di Trevi, Panteón y Piazza Navona",
            "libre",
            "walk_in",
            to=P("TREVI"),
            mode="walk",
            dur=20,
            notes="A pie entre las tres paradas, unos 2 km en total.",
            detail="Sin reserva. El Panteón cobra entrada aparte.",
            desc="Recorrido a pie por el centro con paradas en la Fontana di Trevi, el Panteón y Piazza Navona. Se puede hacer con descanso en cada parada. Llevar monedas para la fuente.",
        ),
    ],
    bring=["Hombros y rodillas cubiertos para la misa", "Calzado cómodo"],
    avoid=["Shorts o escotes en la basílica"],
)

day(
    "2027-03-26",
    "Roma",
    "Viernes Santo: Pasión del Señor y Vía Crucis",
    "Celebración de la Pasión en San Pedro a las 17:00 y Vía Crucis en el Coliseo a las 21:15.",
    P("COLISEO"),
    HOTEL_ROMA,
    30,
    [
        E(
            "15:30",
            "16:45",
            "Llegar a la Basílica de San Pedro (controles de seguridad)",
            "traslado",
            "na",
            frm=P("HOTEL_ROMA"),
            to=P("SAN_PEDRO_BASI"),
            mode="walk",
            dur=12,
            detail="Sin reserva.",
            desc="Llegar con 1 h 30 min de anticipación: la basílica se llena y los controles toman tiempo.",
        ),
        E(
            "17:00",
            "18:30",
            "Celebración de la Pasión del Señor, Basílica de San Pedro",
            "misa",
            "walk_in",
            to=P("SAN_PEDRO_BASI"),
            detail="Entrada libre, sin boleto.",
            desc="Celebración litúrgica de Viernes Santo presidida por el Papa. En 2026 empezó a las 17:00. Es un acto litúrgico: no hay guía. Vestir con hombros y rodillas cubiertos.",
        ),
        E(
            "18:45",
            "20:45",
            "Cena rápida y traslado al Coliseo",
            "traslado",
            "na",
            frm=P("SAN_PEDRO"),
            to=P("COLISEO"),
            mode="metro",
            dur=30,
            notes="Metro línea A hasta Termini y línea B hasta Colosseo, unos 30 min.",
            detail="Sin reserva.",
            desc="Cenar temprano cerca de San Pedro o en Termini. Para el Vía Crucis conviene estar en la zona del Coliseo antes de las 20:30.",
        ),
        E(
            "21:15",
            "22:30",
            "Vía Crucis en el Coliseo (presidido por el Papa)",
            "misa",
            "walk_in",
            to=P("COLISEO"),
            detail="Sin entrada asignada: el acceso depende de la afluencia de ese día.",
            desc="Vía Crucis en el Coliseo, transmitido en vivo. No tiene entrada asignada: llegar temprano y en grupo, con abrigo para la noche. Es un acto religioso: no hay guía. En 2026 empezó a las 21:15.",
            flags=[F("VIACRUCIS_SIN_ENTRADA", "medium", "Sin entrada asignada. Llegar temprano; el acceso depende de la afluencia el mismo día.")],
        ),
    ],
    bring=["Abrigo para la noche", "Agua", "Calzado cómodo", "Ropa para iglesia (hombros y rodillas cubiertos)"],
    avoid=["Llegar al Coliseo a última hora"],
)

day(
    "2027-03-27",
    "Roma",
    "Sábado Santo: Museos Vaticanos y Vigilia Pascual",
    "Visita guiada en español a los Museos Vaticanos y la Capilla Sixtina por la mañana; Vigilia Pascual de noche, opcional.",
    P("MUSEOS_VAT"),
    HOTEL_ROMA,
    30,
    [
        E(
            "08:30",
            "09:00",
            "Caminar a los Museos Vaticanos",
            "traslado",
            "na",
            frm=P("HOTEL_ROMA"),
            to=P("MUSEOS_VAT"),
            mode="walk",
            dur=15,
            detail="Sin reserva.",
            desc="A pie desde Borgo, unos 15 min. Llegar 20 min antes de la hora de la entrada guiada.",
        ),
        E(
            "09:00",
            "12:00",
            "Visita guiada en español: Museos Vaticanos y Capilla Sixtina",
            "visita",
            "needs_reservation",
            to=P("MUSEOS_VAT"),
            mode="walk",
            detail="Reservar tour en español con entrada sin colas (Civitatis).",
            desc="Guía en persona en español. Es la visita cultural más solicitada de Roma. En la Capilla Sixtina no se permiten fotos. Los museos cierran los domingos y el lunes de Pascua: por eso esta visita va el sábado.",
            costs=[usd("Entrada guiada Museos Vaticanos y Capilla Sixtina", 64)],
            res="Entrada guiada en español sin colas (Civitatis)",
        ),
        E(
            "12:30",
            "14:00",
            "Almuerzo libre en Prati",
            "libre",
            "na",
            detail="Sin reserva.",
            desc="Almuerzo rápido cerca del Vaticano; las panaderías de Prati sirven comida para llevar.",
        ),
        E(
            "21:00",
            "23:30",
            "Vigilia Pascual en San Pedro (opcional)",
            "misa",
            "walk_in",
            to=P("SAN_PEDRO_BASI"),
            detail="Entrada libre, sin boleto. Opcional: es larga y termina de noche.",
            desc="La Vigilia Pascual empieza en la noche del sábado. En 2026 empezó a las 21:00. Es opcional: si el grupo está cansado, se puede omitir sin perder nada del programa.",
            flags=[F("VIGILIA_OPCIONAL", "low", "Vigilia opcional: larga y termina de noche.")],
        ),
    ],
    bring=["Entrada guiada impresa o en el celular", "Abrigo para la noche (vigilia)"],
    avoid=["Llevar mochilas grandes a los museos"],
)

day(
    "2027-03-28",
    "Roma",
    "Domingo de Pascua: misa y Urbi et Orbi",
    "Misa de Pascua en la Plaza de San Pedro y bendición Urbi et Orbi a mediodía. Cambio de hora en Europa.",
    P("SAN_PEDRO"),
    HOTEL_ROMA,
    30,
    [
        E(
            "08:45",
            "09:30",
            "Llegar a la Plaza de San Pedro",
            "traslado",
            "na",
            frm=P("HOTEL_ROMA"),
            to=P("SAN_PEDRO"),
            mode="walk",
            dur=12,
            detail="Sin reserva.",
            desc="A pie desde Borgo. Hay mucha gente y controles de seguridad.",
        ),
        E(
            "10:00",
            "11:30",
            "Misa de Pascua en la Plaza de San Pedro",
            "misa",
            "walk_in",
            to=P("SAN_PEDRO"),
            detail="Entrada libre. Confirmar si la misa pide boleto.",
            desc="Misa de Pascua presidida por el Papa en la plaza. En 2026 empezó a las 10:15: horario del año pasado. Llegar 1 h 30 min antes. Es un acto religioso: no hay guía.",
            flags=[
                F(
                    "CAMBIO_HORA",
                    "high",
                    "Hoy Europa adelanta el reloj una hora. Diferencia con Colombia: 6 h hasta el 27 de marzo y 7 h desde hoy. Verificar las horas en hora local.",
                )
            ],
        ),
        E(
            "12:00",
            "13:00",
            "Bendición Urbi et Orbi (Plaza de San Pedro)",
            "misa",
            "walk_in",
            to=P("SAN_PEDRO"),
            detail="Sin reserva.",
            desc="Bendición a la ciudad y al mundo desde el balcón de la basílica. En 2026 fue a las 12:00. Quedarse en la plaza con agua y sombrero.",
        ),
        E(
            "13:30",
            "15:00",
            "Almuerzo y descanso en Borgo",
            "libre",
            "na",
            detail="Sin reserva.",
            desc="Domingo: muchos restaurantes de la zona abren para la comida. Reservar si el grupo lo prefiere.",
        ),
    ],
    day_flags=[F("CAMBIO_HORA_DIA", "high", "Cambio de hora en Europa. Revisar todas las horas de hoy en hora local.")],
    bring=["Agua y sombrero", "Calzado cómodo"],
    avoid=["Confiar en la hora del celular de Colombia sin revisar"],
)

day(
    "2027-03-29",
    "Roma",
    "Lunes de Pascua: Regina Caeli y Coliseo guiado",
    "Regina Caeli al mediodía en San Pedro y visita guiada al Coliseo, el Foro y el Palatino por la tarde.",
    P("COLISEO"),
    HOTEL_ROMA,
    30,
    [
        E(
            "12:00",
            "12:45",
            "Regina Caeli (Plaza de San Pedro)",
            "papal",
            "walk_in",
            to=P("SAN_PEDRO"),
            detail="Entrada libre, sin boleto.",
            desc="Rezo del Regina Caeli del Lunes de Pascua con el Papa, al mediodía. Llegar antes de las 11:30. Es un acto religioso: no hay guía.",
        ),
        E(
            "13:00",
            "14:15",
            "Traslado al Coliseo",
            "traslado",
            "na",
            frm=P("SAN_PEDRO"),
            to=P("COLISEO"),
            mode="metro",
            dur=25,
            notes="Metro línea A hasta Termini y línea B hasta Colosseo, unos 25 min.",
            detail="Sin reserva.",
            desc="Comer algo ligero en el camino. Llegar 15 min antes del tour.",
        ),
        E(
            "14:30",
            "17:00",
            "Visita guiada en español: Coliseo, Foro y Palatino",
            "visita",
            "needs_reservation",
            to=P("COLISEO"),
            mode="walk",
            detail="Reservar tour en español (Civitatis). Es el mismo tour del viaje de 2022.",
            desc="Guía en persona en español por el anfiteatro, el Foro Romano y el Palatino. Recorrido largo y con sol: llevar agua. Tiene escaleras en el Palatino; hay bancas para descansar.",
            costs=[usd("Entrada guiada Coliseo, Foro y Palatino", 67)],
            bring=["Agua", "Gorra o sombrero", "Calzado cómodo"],
            res="Entrada guiada en español (Civitatis)",
        ),
    ],
    bring=["Agua", "Gorra o sombrero", "Calzado cómodo"],
    avoid=["Programar otras actividades en la tarde: el tour dura 2 h 30"],
)

day(
    "2027-03-30",
    "Roma → Florencia",
    "Tren a Florencia",
    "Frecciarossa de Roma Termini a Santa Maria Novella y primera tarde en Florencia.",
    P("SMN"),
    HOTEL_FLO,
    25,
    [
        E(
            "09:00",
            "10:00",
            "Check-out y traslado a Termini",
            "traslado",
            "na",
            frm=P("HOTEL_ROMA"),
            to=P("TERMINI"),
            mode="metro",
            dur=20,
            notes="Metro línea A hasta Termini, unos 20 min.",
            detail="Sin reserva.",
            desc="Check-out del hotel de Roma. Llegar a Termini con 30 min de anticipación.",
        ),
        E(
            "10:30",
            "12:00",
            "Tren Frecciarossa: Roma Termini → Firenze Santa Maria Novella",
            "tren",
            "needs_reservation",
            frm=P("TERMINI"),
            to=P("SMN"),
            mode="tren",
            dur=90,
            notes="Frecciarossa (Trenitalia), unos 1 h 30 min.",
            detail="Por comprar. Precio por cotizar; reservar con la hora de salida.",
            desc="Tren directo. En Frecciarossa el billete trae asiento asignado: comprar los tres juntos para sentarse juntos.",
            flags=[F("TREN_SIN_RESERVA", "high", "Tren Roma–Florencia sin comprar. En Semana Santa los trenes se llenan.")],
        ),
        E(
            "12:30",
            "13:00",
            "Check-in en hotel de Florencia (elegir 1 de 3)",
            "hotel",
            "needs_reservation",
            to=P("HOTEL_FLO"),
            detail="Reservar antes de viajar. Habitación triple para 3 personas.",
            desc="Opción 1: Hotel Fiorita (Via Fiume 20), triple de 19 m² desde unos 103 € por noche, desayuno incluido, a 2 min a pie de la estación. Opción 2: Hotel Rosso 23 (Piazza Santa Maria Novella 21), triple desde unos 90 a 135 US$ en diciembre, a 5 min de la estación. Opción 3: Hotel Santa Maria Novella (Piazza Santa Maria Novella 1), triple superior desde unos 171 US$ por noche con impuestos, a 6 min a pie de la catedral.",
            flags=[F("HOTEL_SIN_RESERVA", "high", "Hotel de Florencia sin reservar.")],
        ),
        E(
            "16:00",
            "18:15",
            "Free tour de Florencia en español (Piazza San Lorenzo)",
            "tour",
            "needs_reservation",
            to=P("SAN_LORENZO"),
            mode="walk",
            detail="Reserva gratuita en Civitatis. Se paga propina al guía.",
            desc="Recorrido a pie por el centro histórico con guía en español: la catedral, Piazza della Signoria y el Ponte Vecchio por fuera. Punto de encuentro en Piazza San Lorenzo.",
            costs=[C("Free tour: sin precio fijo (propina al guía)", 0, "EUR", True)],
        ),
    ],
    bring=["Billetes de tren impresos o en el celular", "Maletas con ruedas bien cerradas"],
    avoid=["Llegar tarde a Termini: el tren no espera"],
)

day(
    "2027-03-31",
    "Florencia",
    "Uffizi, Ponte Vecchio y Piazzale Michelangelo",
    "Galería Uffizi con guía en español por la mañana y atardecer en Piazzale Michelangelo.",
    P("UFFIZI"),
    HOTEL_FLO,
    30,
    [
        E(
            "08:30",
            "09:00",
            "Caminar a la Galería Uffizi",
            "traslado",
            "na",
            frm=P("HOTEL_FLO"),
            to=P("UFFIZI"),
            mode="walk",
            dur=12,
            detail="Sin reserva.",
            desc="A pie desde Santa Maria Novella, unos 12 min.",
        ),
        E(
            "09:00",
            "11:00",
            "Visita guiada en español: Galería Uffizi",
            "visita",
            "needs_reservation",
            to=P("UFFIZI"),
            mode="walk",
            detail="Reservar tour en español con horario asignado (Civitatis).",
            desc="Guía en persona por la colección renacentista: Botticelli (El nacimiento de Venus, La primavera), Leonardo y Miguel Ángel. Entrada con horario asignado.",
            costs=[usd("Entrada guiada Galería Uffizi", 85)],
            res="Entrada guiada en español (Civitatis)",
        ),
        E(
            "12:00",
            "13:00",
            "Ponte Vecchio y Piazza della Signoria",
            "libre",
            "walk_in",
            to=P("PONTE"),
            mode="walk",
            dur=10,
            notes="A pie desde Uffizi, unos 10 min.",
            detail="Sin reserva.",
            desc="Paseo a pie por el Ponte Vecchio y la plaza de la Signoria. Sin costo.",
        ),
        E(
            "13:00",
            "16:30",
            "Almuerzo y descanso",
            "libre",
            "na",
            detail="Sin reserva.",
            desc="Tarde libre para almorzar y descansar en el hotel.",
        ),
        E(
            "19:00",
            "20:30",
            "Proyecto Gardenia",
            "libre",
            "walk_in",
            frm=P("HOTEL_FLO"),
            to=P("PIAZZALE"),
            mode="taxi",
            dur=15,
            notes="Taxi desde el centro, unos 15 min. Bajar a pie es posible.",
            detail="Sin reserva.",
            desc="Vista de la ciudad al atardecer. Llevar abrigo: refresca al anochecer.",
        ),
    ],
    bring=["Abrigo para el atardecer", "Agua"],
    avoid=["Ir a Uffizi sin reserva: el acceso es por horario"],
)

day(
    "2027-04-01",
    "Florencia",
    "Catedral de Florencia con subida a la cúpula",
    "Visita guiada a la Catedral y subida a la cúpula por la mañana; tarde libre en Florencia.",
    P("DUOMO_FLO"),
    HOTEL_FLO,
    30,
    [
        E(
            "08:45",
            "09:00",
            "Caminar a la Catedral",
            "traslado",
            "na",
            frm=P("HOTEL_FLO"),
            to=P("DUOMO_FLO"),
            mode="walk",
            dur=6,
            detail="Sin reserva.",
            desc="A pie desde la estación, unos 6 min.",
        ),
        E(
            "09:00",
            "11:30",
            "Visita guiada en español: Catedral con subida a la cúpula",
            "visita",
            "needs_reservation",
            to=P("DUOMO_FLO"),
            mode="walk",
            detail="Reservar tour en español con subida a la cúpula (Civitatis).",
            desc="Guía en persona por la Catedral de Santa Maria del Fiore, el baptisterio y la cúpula de Brunelleschi. La subida tiene 463 escalones. Si doña Bernarda prefiere no subir, puede quedarse por abajo: confirmar con Civitatis si la reserva lo permite.",
            costs=[usd("Entrada guiada Catedral con subida a la cúpula", 95)],
            flags=[F("CUPULA_ESCALERAS", "medium", "La subida a la cúpula tiene 463 escalones. Confirmar la opción de quedarse en la planta baja.")],
            res="Entrada guiada en español (Civitatis)",
        ),
        E(
            "12:00",
            "15:00",
            "Almuerzo libre y tarde en el centro",
            "libre",
            "na",
            detail="Sin reserva.",
            desc="Almuerzo libre. Tarde para pasear sin programa: Santa Croce o el Mercado Central.",
        ),
    ],
    bring=["Calzado cómodo", "Agua"],
    avoid=["Llegar tarde a la reserva de la cúpula"],
)

day(
    "2027-04-02",
    "Florencia → Milán",
    "Tren a Milán y Duomo con terrazas",
    "Frecciarossa de Florencia a Milano Centrale, check-in y visita guiada a la Catedral con terrazas por la tarde.",
    P("MIL_CENTRAL"),
    HOTEL_MIL,
    30,
    [
        E(
            "08:30",
            "09:15",
            "Check-out y traslado a Santa Maria Novella",
            "traslado",
            "na",
            frm=P("HOTEL_FLO"),
            to=P("SMN"),
            mode="walk",
            dur=6,
            detail="Sin reserva.",
            desc="Check-out del hotel de Florencia y caminata a la estación, unos 6 min.",
        ),
        E(
            "09:30",
            "11:25",
            "Tren Frecciarossa: Firenze SMN → Milano Centrale",
            "tren",
            "needs_reservation",
            frm=P("SMN"),
            to=P("MIL_CENTRAL"),
            mode="tren",
            dur=115,
            notes="Frecciarossa (Trenitalia), unos 1 h 55 min.",
            detail="Por comprar. Precio por cotizar.",
            desc="Tren directo a Milano Centrale. Llegar 30 min antes. Comprar los tres juntos para sentarse juntos.",
            flags=[F("TREN_SIN_RESERVA", "high", "Tren Florencia–Milán sin comprar. Comprar con anticipación.")],
        ),
        E(
            "12:00",
            "12:45",
            "Check-in en hotel de Milán (elegir 1 de 3)",
            "hotel",
            "needs_reservation",
            to=P("HOTEL_MIL"),
            detail="Reservar antes de viajar. Habitación triple para 3 personas.",
            desc="Opción 1: ibis Styles Milano Centro (Via Boscovich 57), triple desde unos 89 € por noche, a 10 min a pie de Centrale. Opción 2: IH Hotels Milano Centrale (Via Antonio da Recanate 4), triple desde unos 120 € por noche, a menos de 5 min a pie. Opción 3: Hotel Central Station (Via Sammartini 15), triple a unos 120 m de la estación; el precio no está publicado con claridad: confirmar antes de reservar.",
            flags=[F("HOTEL_SIN_RESERVA", "high", "Hotel de Milán sin reservar.")],
        ),
        E(
            "13:00",
            "14:45",
            "Almuerzo libre y metro al Duomo",
            "libre",
            "na",
            frm=P("MIL_CENTRAL"),
            to=P("DUOMO_MIL"),
            mode="metro",
            dur=10,
            notes="Metro línea 3 hasta Duomo, unos 10 min.",
            detail="Sin reserva.",
            desc="Almuerzo libre en el camino.",
        ),
        E(
            "15:00",
            "16:30",
            "Visita guiada en español: Catedral de Milán con terrazas",
            "visita",
            "needs_reservation",
            to=P("DUOMO_MIL"),
            mode="walk",
            detail="Reservar tour en español con terrazas (Civitatis, desde 66 US$ por persona).",
            desc="Guía en persona por la Catedral y las terrazas del tejado, con vista a las agujas. Las terrazas se suben en ascensor. Confirmar en la reserva que la modalidad incluya el ascensor.",
            costs=[usd("Entrada guiada Catedral con terrazas", 66)],
            flags=[F("TERRAZAS_ALTA_DEMANDA", "medium", "Las terrazas suelen agotar cupo: reservar con anticipación.")],
            res="Entrada guiada en español (Civitatis)",
        ),
        E(
            "17:00",
            "18:00",
            "Galería Vittorio Emanuele II",
            "libre",
            "walk_in",
            to=P("GALERIA"),
            mode="walk",
            dur=5,
            notes="A pie desde el Duomo, unos 5 min.",
            detail="Sin reserva.",
            desc="Paseo por la galería de hierro y cristal y el mosaico del toro. Sin costo.",
        ),
    ],
    bring=["Billetes de tren", "Documento de identidad"],
    avoid=["Cargar las maletas a pie desde la estación sin necesidad"],
)

day(
    "2027-04-03",
    "Milán → Barcelona",
    "Free tour, Última Cena y vuelo a Barcelona",
    "Free tour de Milán y Última Cena guiada por la mañana y temprano en la tarde. Taxi a Linate y vuelo directo a Barcelona: se duerme en casa de la hija.",
    P("CENA"),
    HOTEL_CASA,
    30,
    [
        E(
            "09:30",
            "12:00",
            "Free tour de Milán en español (Piazza del Duomo)",
            "tour",
            "needs_reservation",
            to=P("DUOMO_MIL"),
            mode="walk",
            detail="Reserva gratuita en Civitatis. Se paga propina al guía.",
            desc="Recorrido a pie en español con guía: Duomo, Galería, Teatro alla Scala y el Castillo Sforzesco por fuera. Punto de encuentro en la Piazza del Duomo.",
            costs=[C("Free tour: sin precio fijo (propina al guía)", 0, "EUR", True)],
            flags=[F("CASTILLO_SIN_ENTRADA", "low", "El Castillo Sforzesco solo se ve por fuera en este tour.")],
        ),
        E(
            "12:15",
            "14:15",
            "Metro a Santa Maria delle Grazie y almuerzo",
            "traslado",
            "na",
            frm=P("DUOMO_MIL"),
            to=P("CENA"),
            mode="metro",
            dur=20,
            notes="Metro línea 1 hasta Cadorna y a pie unos 10 min.",
            detail="Sin reserva.",
            desc="Almuerzo libre cerca de la iglesia antes de la visita.",
        ),
        E(
            "14:30",
            "15:45",
            "Visita guiada en español: Última Cena de Leonardo da Vinci",
            "visita",
            "needs_reservation",
            to=P("CENA"),
            mode="walk",
            detail="Reservar la modalidad en español (Civitatis, desde 69 US$). Existe también en inglés: elegir español.",
            desc="Guía en español con horario asignado. El mural está en el refectorio del convento y la entrada se hace por franjas: llegar 15 min antes con documento de identidad.",
            costs=[usd("Entrada guiada Última Cena", 69)],
            flags=[F("ULTIMA_CENA_CUPO", "high", "Cupos limitados por franja horaria. Reservar en cuanto abra la venta.")],
            res="Modalidad en español (Civitatis)",
        ),
        E(
            "15:50",
            "16:30",
            "Taxi al hotel: recoger maletas y check-out",
            "traslado",
            "na",
            frm=P("CENA"),
            to=P("HOTEL_MIL"),
            mode="taxi",
            dur=25,
            notes="Taxi desde Santa Maria delle Grazie al hotel cerca de Centrale, unos 25 min.",
            detail="Sin reserva.",
            desc="Recoger el equipaje y hacer check-out en el hotel de Milán.",
        ),
        E(
            "16:30",
            "17:15",
            "Taxi a Linate",
            "traslado",
            "na",
            frm=P("HOTEL_MIL"),
            to=P("LIN"),
            mode="taxi",
            dur=30,
            notes="Taxi hasta Linate, unos 30 min. El bus Linate Express sale de Centrale.",
            detail="Sin reserva.",
            desc="Llegar a Linate con casi 2 h de margen antes del vuelo.",
        ),
        E(
            "19:00",
            "21:15",
            "Vuelo directo: Milán Linate → Barcelona",
            "vuelo",
            "needs_reservation",
            frm=P("LIN"),
            to=P("BCN"),
            mode="flight",
            dur=135,
            notes="Vuelo directo de unas 2 h 15 min. Horario y aerolínea por confirmar.",
            detail="Por comprar. Vuelo directo Linate–Barcelona para los tres.",
            desc="Confirmar aerolínea y horario antes de comprar: el horario de este vuelo es estimado. Los tres deben viajar en el mismo vuelo.",
            flags=[F("VUELO_SIN_COMPRAR", "high", "Vuelo Milán–Barcelona sin comprar; el horario es estimado.")],
        ),
        E(
            "21:30",
            "22:15",
            "Llegada a Barcelona y traslado a casa de la hija",
            "traslado",
            "na",
            frm=P("BCN"),
            to=P("CASA_BCN"),
            mode="taxi",
            dur=40,
            notes="Taxi aprox. 40 € a la casa (por confirmar).",
            detail="Sin reserva.",
            desc="Recoger maletas y tomar taxi a la casa de la hija. Confirmar la dirección exacta antes de viajar.",
            costs=[C("Taxi aeropuerto → casa (aprox., por grupo)", 40, "EUR", False)],
        ),
    ],
    bring=["Documento de identidad (Última Cena)", "Pasaportes", "E-tickets del vuelo a Barcelona", "Agua", "Calzado cómodo"],
    avoid=["Llevar mochilas grandes a la Última Cena"],
)

day(
    "2027-04-04",
    "Barcelona",
    "Partido FC Barcelona vs Sevilla en el Camp Nou",
    "Mañana libre en casa y partido de La Liga en el Spotify Camp Nou el domingo por la noche (horario por anunciar).",
    P("CAMP_NOU"),
    HOTEL_CASA,
    20,
    [
        E(
            "10:00",
            "19:00",
            "Mañana y tarde libres en familia",
            "libre",
            "na",
            to=P("CASA_BCN"),
            detail="Sin reserva.",
            desc="Día libre antes del partido. Comer en casa o en el barrio antes de salir.",
        ),
        E(
            "19:15",
            "20:00",
            "Traslado al Camp Nou",
            "traslado",
            "na",
            frm=P("CASA_BCN"),
            to=P("CAMP_NOU"),
            mode="metro",
            dur=40,
            notes="Metro o taxi, unos 40 min con tráfico. Confirmar la ruta en Google Maps.",
            detail="Sin reserva.",
            desc="Salir con margen: en día de partido hay más tráfico y el metro se llena. Llegar con tiempo para la entrada.",
        ),
        E(
            "21:00",
            "23:00",
            "Partido FC Barcelona vs Sevilla (La Liga, jornada 30)",
            "visita",
            "needs_reservation",
            to=P("CAMP_NOU"),
            mode="walk",
            detail="Por comprar. Fecha confirmada (domingo 4 de abril de 2027); horario y precio por anunciar.",
            desc="Partido de La Liga en el Spotify Camp Nou. La fecha ya está en el calendario oficial del Barça; el horario se anuncia pocas semanas antes. Comprar las tres entradas juntas en la web oficial del Barça.",
            flags=[
                F("PARTIDO_ENTRADAS", "high", "Entradas del partido sin comprar. Comprar en la web oficial del Barça en cuanto abra la venta."),
                F("PARTIDO_HORARIO", "medium", "El horario es estimado (21:00). Revisar cuando LaLiga lo confirme."),
            ],
            res="3 entradas FC Barcelona vs Sevilla",
        ),
        E(
            "23:00",
            "23:45",
            "Regreso a casa en taxi",
            "traslado",
            "na",
            frm=P("CAMP_NOU"),
            to=P("CASA_BCN"),
            mode="taxi",
            dur=30,
            notes="Taxi o metro. Después del partido hay mucha gente: esperar a que baje la multitud.",
            detail="Sin reserva.",
            desc="Regreso a la casa de la hija.",
        ),
    ],
    bring=["Documento de identidad", "Entradas del partido (impresas o en la app)", "Chamarra para la noche"],
    avoid=["Comprar entradas en reventa sin verificar", "Llegar tarde a la entrada del estadio"],
)

day(
    "2027-04-05",
    "Barcelona",
    "Sagrada Familia",
    "Visita guiada en español a la Sagrada Familia por la mañana y tarde libre en casa.",
    P("SAGRADA"),
    HOTEL_CASA,
    30,
    [
        E(
            "09:15",
            "10:00",
            "Metro a la Sagrada Familia",
            "traslado",
            "na",
            frm=P("CASA_BCN"),
            to=P("SAGRADA"),
            mode="metro",
            dur=25,
            notes="Metro hasta Sagrada Família (línea 2 o 5), unos 25 min desde el centro.",
            detail="Sin reserva.",
            desc="Salir 30 min antes de la visita.",
        ),
        E(
            "10:00",
            "11:45",
            "Visita guiada en español: Sagrada Familia",
            "visita",
            "needs_reservation",
            to=P("SAGRADA"),
            mode="walk",
            detail="Entrada con horario asignado (Civitatis, desde 54 US$).",
            desc="Visita guiada por la basílica con horario asignado. Varias reseñas recientes dicen que el tour fue en español e inglés a la vez y que las explicaciones quedaron cortas. Antes de reservar, confirmar que sea solo en español; si no, la alternativa es un tour privado.",
            costs=[usd("Entrada guiada Sagrada Familia", 54)],
            flags=[F("SAGRADA_IDIOMA", "medium", "Revisar que el tour sea solo en español: reseñas recientes hablan de tours bilingües con poca explicación. Alternativa: tour privado.")],
            res="Entrada guiada en español (Civitatis)",
        ),
        E(
            "12:30",
            "14:30",
            "Almuerzo libre en el Eixample",
            "libre",
            "na",
            detail="Sin reserva.",
            desc="Almuerzo libre cerca de la basílica.",
        ),
        E(
            "16:00",
            "19:00",
            "Tiempo en familia en casa",
            "libre",
            "na",
            to=P("CASA_BCN"),
            detail="Sin reserva.",
            desc="Tarde libre en casa de la hija.",
        ),
    ],
    bring=["Documento de identidad", "Agua", "Calzado cómodo"],
    avoid=["Llegar tarde: el horario de entrada es fijo"],
)

day(
    "2027-04-06",
    "Barcelona",
    "Park Güell y Barrio Gótico",
    "Visita guiada en español al Park Güell por la mañana y free tour del Barrio Gótico al atardecer.",
    P("PARC_GUELL"),
    HOTEL_CASA,
    30,
    [
        E(
            "09:30",
            "10:00",
            "Traslado al Park Güell (metro y bus)",
            "traslado",
            "na",
            frm=P("CASA_BCN"),
            to=P("PARC_GUELL"),
            mode="metro",
            dur=30,
            notes="Metro hasta Lesseps (línea 3) y bus 24 o 32 hasta la entrada. Confirmar la ruta en Google Maps.",
            detail="Sin reserva.",
            desc="Llegar a la entrada 15 min antes del tour. Taxi como alternativa (unos 20 min).",
        ),
        E(
            "10:00",
            "11:30",
            "Visita guiada en español: Park Güell",
            "visita",
            "needs_reservation",
            to=P("PARC_GUELL"),
            mode="walk",
            detail="Reservar tour en español (Civitatis, desde 38 US$).",
            desc="Visita guiada con horario asignado. El parque tiene pendientes: ir a paso de doña Bernarda y usar las bancas para descansar.",
            costs=[usd("Entrada guiada Park Güell", 38)],
            bring=["Agua", "Gorra"],
            res="Entrada guiada en español (Civitatis)",
        ),
        E(
            "12:00",
            "16:30",
            "Almuerzo y descanso en casa",
            "libre",
            "na",
            detail="Sin reserva.",
            desc="Pausa larga para descansar antes del free tour.",
        ),
        E(
            "17:00",
            "19:00",
            "Free tour del Barrio Gótico en español (Plaça de Catalunya)",
            "tour",
            "needs_reservation",
            to=P("GOTICO"),
            mode="walk",
            detail="Reserva gratuita en Civitatis. Se paga propina al guía.",
            desc="Recorrido a pie en español por el Barrio Gótico, la catedral y la Plaça Reial. Punto de encuentro en la Plaça de Catalunya.",
            costs=[C("Free tour: sin precio fijo (propina al guía)", 0, "EUR", True)],
        ),
    ],
    bring=["Agua", "Gorra", "Calzado cómodo"],
    avoid=["Subir al Park Güell a mediodía con sol fuerte"],
)

day(
    "2027-04-07",
    "Barcelona → Montserrat",
    "Excursión a Montserrat",
    "Excursión de día completo a Montserrat con tren cremallera y guía en español.",
    P("MONTSERRAT"),
    HOTEL_CASA,
    25,
    [
        E(
            "08:00",
            "08:45",
            "Traslado al punto de encuentro de la excursión",
            "traslado",
            "na",
            frm=P("CASA_BCN"),
            to=P("GOTICO"),
            mode="metro",
            dur=30,
            notes="Confirmar el punto de encuentro en la reserva de Civitatis.",
            detail="Sin reserva.",
            desc="Llegar al punto de encuentro con 10 min de anticipación.",
        ),
        E(
            "09:00",
            "17:00",
            "Excursión a Montserrat con guía en español y tren cremallera",
            "tour",
            "needs_reservation",
            to=P("MONTSERRAT"),
            mode="tren",
            dur=60,
            notes="Tren cremallera o funicular hasta el monasterio (confirmar en la reserva).",
            detail="Reservar tour (Civitatis, 64 US$ por persona).",
            desc="Guía en español durante la excursión: el monasterio, la Virgen de Montserrat (la Moreneta) y el mirador. Confirmar en la reserva qué transporte está incluido. Llevar agua y abrigo.",
            costs=[usd("Excursión a Montserrat con tren cremallera", 64)],
            bring=["Agua", "Comida ligera", "Abrigo"],
            flags=[F("MONTSERRAT_CAMINO", "low", "Si doña Bernarda prefiere no caminar, usar funicular o bus hasta el monasterio.")],
            res="Reserva en Civitatis (64 US$ por persona)",
        ),
    ],
    bring=["Agua", "Comida ligera", "Abrigo", "Calzado cómodo"],
    avoid=["Salir tarde: el tren cremallera tiene horarios fijos"],
)

day(
    "2027-04-08",
    "Barcelona",
    "Casa Batlló y Montjuïc",
    "Casa Batlló con audioguía por la mañana (no hay guía en español) y Montjuïc al atardecer.",
    P("BATLLO"),
    HOTEL_CASA,
    30,
    [
        E(
            "09:30",
            "10:00",
            "Traslado a Casa Batlló (metro)",
            "traslado",
            "na",
            frm=P("CASA_BCN"),
            to=P("BATLLO"),
            mode="metro",
            dur=20,
            notes="Metro hasta Passeig de Gràcia, unos 20 min.",
            detail="Sin reserva.",
            desc="Metro hasta Passeig de Gràcia y caminar 3 min.",
        ),
        E(
            "10:00",
            "11:30",
            "Casa Batlló con audioguía",
            "visita",
            "needs_ticket",
            to=P("BATLLO"),
            mode="walk",
            detail="Falta comprar entrada. Solo hay entrada con audioguía; precio por confirmar.",
            desc="Entrada con audioguía, sin guía en persona. Es visita opcional si el grupo prefiere no pagar la entrada.",
            flags=[F("BATLLO_SIN_GUIA", "medium", "Solo hay entrada con audioguía: no tiene guía en persona en español.")],
        ),
        E(
            "16:00",
            "18:30",
            "Montjuïc: castillo y miradores",
            "libre",
            "walk_in",
            frm=P("BATLLO"),
            to=P("MONTJUIC"),
            mode="taxi",
            dur=25,
            notes="Taxi hasta la base del castillo. Funicular de Montjuïc desde Paral·lel.",
            detail="Sin reserva.",
            desc="Caminata suave o teleférico a la cima para ver la ciudad. Sin guía; sin costo para ver los jardines.",
        ),
    ],
    bring=["Calzado cómodo", "Agua"],
    avoid=["Esperar guía en Casa Batlló: solo hay audioguía"],
)

day(
    "2027-04-09",
    "Barcelona",
    "Día libre con la familia",
    "Día sin programa para descansar y pasar tiempo con la familia.",
    P("CASA_BCN"),
    HOTEL_CASA,
    25,
    [
        E(
            "09:00",
            "20:00",
            "Día libre con la familia",
            "libre",
            "na",
            to=P("CASA_BCN"),
            detail="Sin reserva.",
            desc="Día sin actividades programadas. Ideas sin reserva: paseo por la Barceloneta, mercado de La Boqueria o un paseo por el puerto.",
        ),
    ],
    bring=["Lo que necesiten para el día"],
    avoid=["Reservar actividades para hoy: el día es libre"],
)

day(
    "2027-04-10",
    "Barcelona → Medellín",
    "Regreso a Medellín",
    "Traslado al aeropuerto, vuelo AV19 (Barcelona–Bogotá) y vuelo AV9304 (Bogotá–Medellín).",
    P("BCN"),
    EN_TRANSITO,
    15,
    [
        E(
            "10:30",
            "11:30",
            "Traslado a El Prat",
            "traslado",
            "na",
            frm=P("CASA_BCN"),
            to=P("BCN"),
            mode="taxi",
            dur=40,
            notes="Taxi o Aerobús.",
            detail="Sin reserva.",
            desc="Salir con 2 h 30 min de margen para el vuelo de las 13:50. Taxi con tiempo.",
            costs=[C("Taxi a El Prat (aprox., por grupo)", 40, "EUR", False)],
        ),
        E(
            "13:50",
            "17:45",
            "Vuelo AV19: Barcelona → Bogotá",
            "vuelo",
            "ready",
            frm=P("BCN"),
            to=P("BOG"),
            mode="flight",
            dur=655,
            inferred=False,
            notes="Avianca. Asientos: Verónica 12D, Oscar 12E, Bernarda 12F. Una pieza de equipaje en bodega por persona.",
            detail="Confirmado. Reserva Avianca AMDZQR.",
            desc="Check-in en el mostrador de Avianca. Llegada a Bogotá a las 17:45 y conexión con el vuelo de las 20:15 a Medellín.",
            res="AMDZQR",
            source=SOURCE_AVIANCA,
        ),
        E(
            "20:15",
            "21:15",
            "Vuelo AV9304: Bogotá → Medellín",
            "vuelo",
            "ready",
            frm=P("BOG"),
            to=P("MDE"),
            mode="flight",
            dur=60,
            inferred=False,
            notes="Avianca. Asientos: Verónica 04A, Oscar 04B, Bernarda 04C.",
            detail="Confirmado. Reserva Avianca AMDZQR.",
            desc="Llegada a Medellín a las 21:15. Fin del viaje.",
            res="AMDZQR",
            source=SOURCE_AVIANCA,
        ),
    ],
    bring=["Pasaportes", "E-tickets del regreso", "Compras de Barcelona: revisar el peso de las maletas"],
    avoid=["Llegar tarde al aeropuerto de El Prat"],
)

# ---------------------------------------------------------------------------
# Booking ladder (qué reservar y cuándo)
# ---------------------------------------------------------------------------

BOOKING_LADDER = [
    {
        "when": "Ya mismo",
        "title": "Hoteles de Roma para Semana Santa",
        "detail": "Alta demanda en Pascua. Elegir una de las 3 opciones y confirmar que la habitación sea triple y con cancelación gratuita.",
        "href": "https://www.booking.com/",
        "linkLabel": "Buscar en Booking",
    },
    {
        "when": "Ya mismo",
        "title": "Boletos gratuitos para la Audiencia General y las celebraciones del Papa",
        "detail": "Solicitar en la Prefectura de la Casa Pontificia. Hay que registrarse antes de pedir el boleto.",
        "href": "https://eventi.pontificalisdomus.va/?lang=en-us",
        "linkLabel": "Solicitar en la Prefectura",
    },
    {
        "when": "Ya mismo (la venta de trenes abre unos 4 meses antes)",
        "title": "Trenes Roma–Florencia y Florencia–Milán",
        "detail": "Frecciarossa de Trenitalia. Los precios suben al acercarse la fecha.",
        "href": "https://www.trenitalia.com/",
        "linkLabel": "Ver Trenitalia",
    },
    {
        "when": "Ya mismo",
        "title": "Vuelos internos: Barcelona → Roma y Milán → Barcelona",
        "detail": "Vuelo directo BCN–FCO (Vueling o ITA) y vuelo directo Linate–Barcelona. Comparar equipaje incluido.",
        "href": "https://www.vueling.com/",
        "linkLabel": "Ver Vueling",
    },
    {
        "when": "Apenas abra la venta",
        "title": "Última Cena de Leonardo (Santa Maria delle Grazie)",
        "detail": "Cupos limitados por franja. Elegir la modalidad en español (Civitatis).",
        "href": "https://www.civitatis.com/es/milan/",
        "linkLabel": "Ver tours en Civitatis",
    },
    {
        "when": "Apenas abra la venta",
        "title": "Entradas FC Barcelona vs Sevilla (Camp Nou, domingo 4 abr 2027)",
        "detail": "Partido de La Liga en el Camp Nou. Horario y precio por anunciar. Comprar las tres entradas juntas.",
        "href": "https://www.fcbarcelona.es/es/football/primer-equipo/calendario",
        "linkLabel": "Ver calendario del Barça",
    },
    {
        "when": "Unos 60 días antes (≈ 20 ene 2027)",
        "title": "Museos Vaticanos, Sagrada Familia y terrazas del Duomo de Milán",
        "detail": "Son los cupos que más se agotan en Semana Santa.",
        "href": "https://www.museivaticani.va/",
        "linkLabel": "Museos Vaticanos",
    },
    {
        "when": "Unos 30 días antes (≈ 19 feb 2027)",
        "title": "Coliseo, Foro y Palatino (tour en español)",
        "detail": "Reservar la franja del lunes 29 de marzo, después del Regina Caeli.",
        "href": "https://www.civitatis.com/es/roma/",
        "linkLabel": "Ver tours en Civitatis",
    },
]

# ---------------------------------------------------------------------------
# Construcción
# ---------------------------------------------------------------------------


def _mins(hhmm):
    h, m = hhmm[:5].split(":")
    return int(h) * 60 + int(m)


def _cargar_creditos():
    ruta = ROOT / "img" / "lugares" / "creditos.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


CREDITOS = _cargar_creditos()
# Solo las actividades en un lugar emblemático llevan foto; traslados y logística no.
SIN_FOTO = {"traslado", "vuelo", "tren", "hotel"}


def imagen_del_lugar(category, destino):
    """Devuelve (ruta relativa desde dias/, crédito) o (None, None)."""
    if category in SIN_FOTO or not destino:
        return None, None
    clave = next((k for k in PLACES if P(k) == destino), None)
    info = CREDITOS.get(clave) if clave else None
    if not info:
        return None, None
    credito = f"Foto: {info['autor']} · {info['licencia']} · Wikimedia Commons"
    return "../" + info["archivo"], credito


def build_event(date, idx, e):
    imagen, credito = imagen_del_lugar(e["category"], e["to"])
    return {
        "image": imagen,
        "imageCredit": credito,
        "id": f"{date}-{idx:02d}",
        "start": e["start"],
        "end": e["end"],
        "inferred": e["inferred"],
        "title": e["title"],
        "category": e["category"],
        "track": "all",
        "endOfDay": False,
        "flags": e["flags"],
        "description": e["desc"],
        "from": e["frm"],
        "to": e["to"],
        "travel": {
            "mode": e["mode"],
            "durationMin": e["dur"],
            "notes": e["notes"],
            "inferred": e["inferred"],
        },
        "participants": [{"id": t["id"], "name": t["name"], "going": True} for t in TRAVELERS],
        "bookingStatus": e["status"],
        "bookingDetail": e["detail"],
        "costs": e["costs"],
        "reservation": e["res"],
        "bring": e["bring"],
        "dontBring": e["dont"],
        "source": e["source"],
    }


def check_overlaps(raw):
    events = [e for e in raw["events"] if "+1" not in e["end"]]
    events.sort(key=lambda e: _mins(e["start"]))
    for a, b in zip(events, events[1:]):
        if _mins(b["start"]) < _mins(a["end"]):
            print(f"AVISO {raw['date']}: '{a['title']}' termina {a['end']} y '{b['title']}' empieza {b['start']}")
    for e in raw["events"]:
        if "+1" not in e["end"] and _mins(e["end"]) <= _mins(e["start"]):
            print(f"AVISO {raw['date']}: '{e['title']}' termina antes de empezar")


def finalize_day(index, raw):
    check_overlaps(raw)
    date = dt.date.fromisoformat(raw["date"])
    events = [build_event(raw["date"], i, e) for i, e in enumerate(raw["events"])]
    eur_costs = [c["amount"] for ev in events for c in ev["costs"] if c["perPerson"] and c["currency"] == "EUR"]
    cop_costs = [c["amount"] for ev in events for c in ev["costs"] if c["perPerson"] and c["currency"] == "COP"]
    per_person_eur = round(raw["food"] + sum(eur_costs), 2)
    per_person_cop = round(per_person_eur * EUR_TO_COP + sum(cop_costs))
    return {
        "date": raw["date"],
        "dayIndex": index,
        "dayLabel": f"Día {index}",
        "weekday": WEEKDAYS[date.weekday()],
        "title": raw["title"],
        "city": raw["city"],
        "summary": raw["summary"],
        "mapCenter": raw["center"],
        "hotel": raw["hotel"],
        "events": events,
        "foodBudgetEUR": raw["food"],
        "dayFlags": raw["day_flags"],
        "dayEssentials": {"bring": raw["bring"], "avoid": raw["avoid"]},
        "perPersonTotalEUR": per_person_eur,
        "perPersonTotalCOP": per_person_cop,
    }


DAY_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="robots" content="noindex, nofollow" />
    <title>{weekday} {date} — {title} (Día {index}) · Viaje Europa 2027</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap"
      rel="stylesheet"
    />
    <link
      rel="stylesheet"
      href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
      integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="
      crossorigin=""
    />
    <link rel="stylesheet" href="../css/theme.css" />
  </head>
  <body data-date="{date}">
    <main class="wrap" id="day-root">
      <header class="day-hero">
        <nav class="day-nav" aria-label="Navegación del itinerario">
          <a class="back" href="../index.html">← Índice</a>
          <span id="day-nav-neighbors"></span>
        </nav>
        <p class="eyebrow" id="day-date" style="margin-top:1rem;"></p>
        <h1 id="day-title">{weekday} {date} — {title}</h1>
        <p id="day-summary" style="color:var(--muted);max-width:40rem;"></p>
        <figure class="day-cover" id="day-cover" hidden>
          <img id="day-cover-image" src="" alt="" />
          <figcaption id="day-cover-caption"></figcaption>
        </figure>
        <div class="stats">
          <div class="stat"><div class="label">Ciudad</div><div class="value" id="stat-city">—</div></div>
          <div class="stat"><div class="label">Hotel</div><div class="value" id="stat-hotel">—</div></div>
          <div class="stat"><div class="label">Total / pers. (EUR)</div><div class="value" id="stat-eur">—</div></div>
          <div class="stat"><div class="label">Total / pers. (COP)</div><div class="value" id="stat-cop">—</div></div>
        </div>
        <div class="maps-warn" id="maps-warn" hidden></div>
        <div id="day-map" aria-label="Mapa del día"></div>
      </header>

      <section class="events" id="events" aria-label="Eventos del día"></section>

      <footer class="site-footer">
        Abrí cada evento (tocá la fila ▾) para ver mapa, ruta, costos y qué llevar.
        · Totales por persona: comida estimada más entradas y tiquetes; el hospedaje no se suma.
      </footer>
    </main>
    <script
      src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
      integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo="
      crossorigin=""
    ></script>
    <script type="module" src="../js/day.js"></script>
  </body>
</html>
"""


def write_day_page(day_obj):
    page = DAY_TEMPLATE.format(
        weekday=html.escape(day_obj["weekday"].capitalize()),
        date=day_obj["date"],
        title=html.escape(day_obj["title"]),
        index=day_obj["dayIndex"],
    )
    (ROOT / "dias" / f"{day_obj['date']}.html").write_text(page, encoding="utf-8")


def main():
    days = [finalize_day(i, raw) for i, raw in enumerate(DAYS_RAW)]
    if len(days) != 21:
        raise SystemExit(f"Se esperaban 21 días y hay {len(days)}")

    meta = {
        "title": "Europa en Semana Santa 2027",
        "subtitle": "Oscar, Verónica y doña Bernarda · 21 mar – 10 abr 2027",
        "startDate": "2027-03-21",
        "endDate": "2027-04-10",
        "currency": "EUR",
        "fxEUR_to_COP": EUR_TO_COP,
        "fxUSD_to_EUR": USD_TO_EUR,
        "fxNote": "Tasas estimadas. EUR→COP: 2 dic 2026 (Xe). USD→EUR: aprox. a partir del tiquete Avianca.",
        "travelers": TRAVELERS,
        "source": SOURCE,
        "bookingLadder": BOOKING_LADDER,
        "generatedBy": "scripts/build_itinerary.py",
    }

    out = {"meta": meta, "days": days}
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    (data_dir / "itinerary.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    dias_dir = ROOT / "dias"
    dias_dir.mkdir(exist_ok=True)
    for d in days:
        write_day_page(d)

    total_events = sum(len(d["events"]) for d in days)
    print(f"OK: {len(days)} días, {total_events} eventos, {len(BOOKING_LADDER)} ventanas de reserva.")


if __name__ == "__main__":
    main()
