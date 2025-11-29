from geopy.geocoders import Nominatim
from datetime import datetime
import pytz
import swisseph as swe

# ---------- CONFIG ----------

swe.set_ephe_path('.')                  # eph files ka path (adjust later)
swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0) # Vedic (sidereal) with Lahiri

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer",
    "Leo", "Virgo", "Libra", "Scorpio",
    "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashirsha",
    "Ardra", "Punarvasu", "Pushya", "Ashlesha",
    "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha", "Mula",
    "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

# Nakshatra lords sequence (Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury) x3
NAKSHATRA_LORDS = [
    "Ketu", "Venus", "Sun", "Moon", "Mars",
    "Rahu", "Jupiter", "Saturn", "Mercury"
] * 3

TITHIS = [
    "Pratipada", "Dvitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dvadashi", "Trayodashi", "Chaturdashi", "Purnima",
    "Pratipada", "Dvitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dvadashi", "Trayodashi", "Chaturdashi", "Amavasya",
]

YOGAS = [
    "Vishkumbha", "Preeti", "Ayushman", "Saubhagya", "Shobhana",
    "Atiganda", "Sukarman", "Dhrti", "Shoola", "Ganda",
    "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
    "Siddhi", "Vyatipata", "Variyana", "Parigha", "Shiva",
    "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma",
    "Indra", "Vaidhriti"
]

# ---------- DIGNITY CONFIG ----------

PLANET_EXALTATION = {
    "Sun": "Aries",
    "Moon": "Taurus",
    "Mars": "Capricorn",
    "Mercury": "Virgo",
    "Jupiter": "Cancer",
    "Venus": "Pisces",
    "Saturn": "Libra",
    "Rahu": "Taurus",
    "Ketu": "Scorpio"
}

PLANET_DEBILITATION = {
    "Sun": "Libra",
    "Moon": "Scorpio",
    "Mars": "Cancer",
    "Mercury": "Pisces",
    "Jupiter": "Capricorn",
    "Venus": "Virgo",
    "Saturn": "Aries",
    "Rahu": "Scorpio",
    "Ketu": "Taurus"
}

PLANET_OWN_SIGNS = {
    "Sun": ["Leo"],
    "Moon": ["Cancer"],
    "Mars": ["Aries", "Scorpio"],
    "Mercury": ["Gemini", "Virgo"],
    "Jupiter": ["Sagittarius", "Pisces"],
    "Venus": ["Taurus", "Libra"],
    "Saturn": ["Capricorn", "Aquarius"]
    # Rahu/Ketu schools differ → skipped here
}

# ---------- HELPERS ----------

def get_lat_lon(place: str):
    geolocator = Nominatim(user_agent="astro_app")
    location = geolocator.geocode(place)
    if not location:
        raise ValueError(f"Location not found for: {place}")
    return location.latitude, location.longitude


def get_zodiac_sign(longitude: float) -> str:
    index = int(longitude // 30) % 12
    return SIGNS[index]


def get_julian_day(dob: str, time_str: str, tz_name: str = "Asia/Kolkata") -> float:
    local_tz = pytz.timezone(tz_name)
    dt_local = local_tz.localize(datetime.strptime(
        f"{dob} {time_str}", "%Y-%m-%d %H:%M"
    ))
    dt_utc = dt_local.astimezone(pytz.utc)

    ut_hour = dt_utc.hour + dt_utc.minute / 60.0 + dt_utc.second / 3600.0
    jd_ut = swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, ut_hour)
    return jd_ut


def get_navamsa(longitude: float) -> str:
    sign_index = int(longitude // 30)          # 0–11
    sign_part = longitude % 30.0               # 0–30°
    pada = int(sign_part // (30.0 / 9.0))      # 0–8

    # Movable: Aries, Cancer, Libra, Capricorn
    # Fixed: Taurus, Leo, Scorpio, Aquarius
    # Dual : Gemini, Virgo, Sagittarius, Pisces
    if sign_index in [0, 3, 6, 9]:        # movable
        start = sign_index
    elif sign_index in [1, 4, 7, 10]:     # fixed
        start = (sign_index + 8) % 12     # 9th
    else:                                 # dual
        start = (sign_index + 4) % 12     # 5th

    navamsa_sign_index = (start + pada) % 12
    return SIGNS[navamsa_sign_index]


def get_nakshatra_details(longitude: float):
    """
    Return Nakshatra info: name, number (1–27), pada (1–4), lord.
    """
    nak_len = 360.0 / 27.0                          # 13°20'
    nak_index = int(longitude // nak_len)           # 0–26
    name = NAKSHATRAS[nak_index]
    lord = NAKSHATRA_LORDS[nak_index]

    # Pada inside nakshatra (each 3°20')
    inside = longitude % nak_len
    pada = int(inside // (nak_len / 4.0)) + 1       # 1–4

    return {
        "name": name,
        "index": nak_index + 1,
        "pada": pada,
        "lord": lord
    }

# ---------- DIGNITY & ASPECT HELPERS ----------

def add_dignities(planets: dict):
    """
    Add dignity: exalted / debilitated / own / other.
    """
    for name, data in planets.items():
        sign = data["sign"]
        status = "other"

        if name in PLANET_EXALTATION and PLANET_EXALTATION[name] == sign:
            status = "exalted"
        elif name in PLANET_DEBILITATION and PLANET_DEBILITATION[name] == sign:
            status = "debilitated"
        elif name in PLANET_OWN_SIGNS and sign in PLANET_OWN_SIGNS[name]:
            status = "own"

        data["dignity"] = status


def compute_aspects(planets: dict, lagna_sign: str):
    """
    Adds:
    - aspects_to          : planets it is aspecting
    - aspected_by         : planets that aspect it
    - aspecting_houses    : which houses + signs it is aspecting (even if empty)
    Only Vedic grahas used (Sun–Saturn, Rahu, Ketu)
    """

    for data in planets.values():
        data["aspects_to"] = []
        data["aspected_by"] = []
        data["aspecting_houses"] = []

    grahas = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

    def aspect_distances(planet_name: str):
        if planet_name in ["Sun", "Moon", "Mercury", "Venus"]:
            return [7]
        elif planet_name == "Mars":
            return [4, 7, 8]
        elif planet_name == "Jupiter":
            return [5, 7, 9]
        elif planet_name == "Saturn":
            return [3, 7, 10]
        elif planet_name in ["Rahu", "Ketu"]:
            return [5, 7, 9]
        return []

    lagna_index = SIGNS.index(lagna_sign)

    for from_name in grahas:
        if from_name not in planets:
            continue

        from_data = planets[from_name]
        from_house = from_data["house"]
        allowed = aspect_distances(from_name)

        for dist in allowed:
            target_house = ((from_house - 1 + dist - 1) % 12) + 1
            target_sign = SIGNS[(lagna_index + target_house - 1) % 12]

            # ✅ Always add house aspect
            from_data["aspecting_houses"].append({
                "house": target_house,
                "sign": target_sign
            })

            # ✅ Check if any planet is present there
            for to_name in grahas:
                if to_name == from_name or to_name not in planets:
                    continue

                if planets[to_name]["house"] == target_house:
                    from_data["aspects_to"].append({
                        "planet": to_name,
                        "house": target_house,
                        "sign": target_sign
                    })

                    planets[to_name]["aspected_by"].append({
                        "planet": from_name,
                        "house": target_house,
                        "sign": target_sign
                    })

# ---------- CORE CALCULATIONS ----------

def get_planets(jd_ut: float):
    """
    Sidereal positions of major planets (including Rahu & derived Ketu),
    with navamsa + nakshatra details.
    """
    planets_codes = {
        "Sun": swe.SUN,
        "Moon": swe.MOON,
        "Mercury": swe.MERCURY,
        "Venus": swe.VENUS,
        "Mars": swe.MARS,
        "Jupiter": swe.JUPITER,
        "Saturn": swe.SATURN,
        "Uranus": swe.URANUS,
        "Neptune": swe.NEPTUNE,
        "Pluto": swe.PLUTO,
        "Rahu": swe.MEAN_NODE
    }

    result = {}

    # Main planets + Rahu
    for name, code in planets_codes.items():
        position, _ = swe.calc_ut(jd_ut, code, swe.FLG_SIDEREAL)
        longitude = position[0]

        result[name] = {
            "longitude": longitude,
            "sign": get_zodiac_sign(longitude),
            "navamsa_sign": get_navamsa(longitude),
            "nakshatra": get_nakshatra_details(longitude)
        }

    # Derived Ketu (always opposite Rahu)
    rahu_long = result["Rahu"]["longitude"]
    ketu_long = (rahu_long + 180.0) % 360.0

    result["Ketu"] = {
        "longitude": ketu_long,
        "sign": get_zodiac_sign(ketu_long),
        "navamsa_sign": get_navamsa(ketu_long),
        "nakshatra": get_nakshatra_details(ketu_long)
    }

    return result


def get_ascendant_and_houses_sidereal(jd_ut: float, lat: float, lon: float):
    """
    Tropical houses -> sidereal (ayanamsa minus).
    Returns sidereal Lagna sign, Lagna longitude, and sidereal cusps.
    """
    houses_trop, ascmc = swe.houses(jd_ut, lat, lon)
    asc_trop = ascmc[0]
    ayan = swe.get_ayanamsa(jd_ut)

    asc_sid = (asc_trop - ayan) % 360
    houses_sid = [(h - ayan) % 360 for h in houses_trop]

    asc_sign = get_zodiac_sign(asc_sid)
    return asc_sign, asc_sid, houses_sid


def get_whole_sign_houses(lagna_sign: str):
    """
    Whole-sign house system: each sign = 1 house.
    Returns dict: {1: 'Capricorn', 2: 'Aquarius', ...}
    """
    lagna_index = SIGNS.index(lagna_sign)
    houses = {}
    for i in range(12):
        houses[i + 1] = SIGNS[(lagna_index + i) % 12]
    return houses


def assign_planet_houses(planets: dict, lagna_sign: str):
    """
    For each planet, assign house number using whole-sign houses.
    """
    lagna_index = SIGNS.index(lagna_sign)

    for name, data in planets.items():
        sign_index = SIGNS.index(data["sign"])
        house_no = (sign_index - lagna_index + 12) % 12 + 1  # 1–12
        data["house"] = house_no


def get_panchang(jd_ut: float, planets: dict):
    """
    Basic Panchang: Tithi, Paksha, Weekday, Yoga.
    Based on Sun & Moon sidereal longitude.
    """
    sun_long = planets["Sun"]["longitude"]
    moon_long = planets["Moon"]["longitude"]

    # Tithi
    ang_sep = (moon_long - sun_long) % 360.0
    tithi_num = int(ang_sep // 12.0) + 1       # 1–30
    tithi_name = TITHIS[tithi_num - 1]
    paksha = "Shukla" if tithi_num <= 15 else "Krishna"

    # Weekday (0=Sun, ... 6=Sat)
    weekday_index = swe.day_of_week(jd_ut)
    weekdays = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    weekday = weekdays[weekday_index]

    # Yoga
    yoga_index = int(((sun_long + moon_long) % 360.0) // (360.0 / 27.0)) + 1  # 1–27
    yoga_name = YOGAS[yoga_index - 1]

    return {
        "tithi_number": tithi_num,
        "tithi_name": tithi_name,
        "paksha": paksha,
        "weekday": weekday,
        "yoga_number": yoga_index,
        "yoga_name": yoga_name
    }


# ---------- PUBLIC FUNCTION ----------

def generate_chart(dob: str, time_str: str, place: str, tz_name: str = "Asia/Kolkata"):
    lat, lon = get_lat_lon(place)
    jd_ut = get_julian_day(dob, time_str, tz_name)

    planets = get_planets(jd_ut)
    add_dignities(planets)

    lagna_sign, asc_long_sid, houses_sid = get_ascendant_and_houses_sidereal(jd_ut, lat, lon)
    lagna_navamsa_sign = get_navamsa(asc_long_sid)
    lagna_nakshatra = get_nakshatra_details(asc_long_sid)

    # Whole-sign houses (rashi-based)
    whole_sign_houses = get_whole_sign_houses(lagna_sign)
    assign_planet_houses(planets, lagna_sign)

    # Aspects (drishti)
    compute_aspects(planets, lagna_sign)

    # Panchang
    panchang = get_panchang(jd_ut, planets)

    navamsa_chart = {
        "Lagna": lagna_navamsa_sign,
        "Planets": {
            name: {
                "navamsa_sign": data["navamsa_sign"],
                "nakshatra": data["nakshatra"]
            }
            for name, data in planets.items()
        }
    }

    return {
        "Lagna": {
            "sign": lagna_sign,
            "longitude": asc_long_sid,
            "navamsa_sign": lagna_navamsa_sign,
            "nakshatra": lagna_nakshatra
        },
        "Planets": planets,                 # sign, navamsa_sign, nakshatra, house, dignity, aspects
        "Cusps_Sidereal": houses_sid,       # numeric cusps
        "WholeSignHouses": whole_sign_houses,
        "NavamsaChart": navamsa_chart,
        "Panchang": panchang,
        "Meta": {
            "dob": dob,
            "time": time_str,
            "place": place,
            "timezone": tz_name,
            "julian_day_ut": jd_ut
        }
    }

def process_for_ai(chart: dict):
    """
    Takes your full astrology JSON and converts it into
    a clean AI-ready summary JSON.
    """

    result = {}

    # 1. Basic Identity
    result["identity"] = {
        "lagna": chart["Lagna"]["sign"],
        "lagna_nakshatra": chart["Lagna"]["nakshatra"]["name"],
        "lagna_pada": chart["Lagna"]["nakshatra"]["pada"],
        "lagna_navamsa": chart["Lagna"]["navamsa_sign"],
        "weekday": chart["Panchang"]["weekday"],
        "tithi": f"{chart['Panchang']['paksha']} {chart['Panchang']['tithi_name']}",
        "yoga": chart["Panchang"]["yoga_name"]
    }

    # 2. Planet summary
    result["planets"] = {}

    for name, data in chart["Planets"].items():
        result["planets"][name] = {
            "sign": data["sign"],
            "house": data["house"],
            "dignity": data["dignity"],
            "nakshatra": data["nakshatra"]["name"],
            "nakshatra_pada": data["nakshatra"]["pada"],
            "navamsa": data["navamsa_sign"],
            "aspects_to_planets": [p["planet"] for p in data.get("aspects_to", [])],
            "aspecting_houses": data.get("aspecting_houses", [])
        }

    # 3. House-wise planets
    houses = {i: [] for i in range(1, 13)}
    for planet, data in chart["Planets"].items():
        houses[data["house"]].append(planet)

    result["houses"] = houses

    # 4. Conjunctions
    result["conjunctions"] = {h: p for h, p in houses.items() if len(p) > 1}

    # 5. House strength
    strength = {i: 0 for i in range(1, 13)}
    for data in chart["Planets"].values():
        if data["dignity"] == "exalted":
            strength[data["house"]] += 3
        elif data["dignity"] == "own":
            strength[data["house"]] += 2
        else:
            strength[data["house"]] += 1

    result["house_strength"] = strength

    # 6. Strong / Weak houses
    result["strong_houses"] = sorted(strength, key=strength.get, reverse=True)[:3]
    result["weak_houses"] = sorted(strength, key=strength.get)[:3]

    # 7. Element balance
    element_map = {
        "Aries": "Fire", "Leo": "Fire", "Sagittarius": "Fire",
        "Taurus": "Earth", "Virgo": "Earth", "Capricorn": "Earth",
        "Gemini": "Air", "Libra": "Air", "Aquarius": "Air",
        "Cancer": "Water", "Scorpio": "Water", "Pisces": "Water"
    }

    element_count = {"Fire": 0, "Earth": 0, "Air": 0, "Water": 0}

    for data in chart["Planets"].values():
        element_count[element_map[data["sign"]]] += 1

    result["elements"] = element_count

    # 8. Major patterns
    result["patterns"] = {
        "stelliums": chart.get("conjunctions", {}),
        "dominant_house": result["strong_houses"][0],
        "empty_houses": [h for h, p in houses.items() if len(p) == 0]
    }

    return result

# ---------- TEST RUN ----------

if __name__ == "__main__":
      # print(get_lat_lon("Unnao, India"))
    # chart = generate_chart("2006-11-26", "11:30", "Unnao, India")
    # print(chart)
      chart = generate_chart("2006-11-26", "11:30", "Unnao, India")

      ai_ready_json = process_for_ai(chart)

      print(ai_ready_json)

