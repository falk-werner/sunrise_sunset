#!/usr/bin/env python

import math
from datetime import date, datetime, timezone
import argparse
from typing import Optional, Tuple

def pos(rad, min):
    return rad + (min / 60.0)

KNOWN_LOCATIONS = {
    "Berlin": (pos(52, 31), pos(13, 24)),
    "Minden": (pos(52, 17), pos(8, 55)),
    "Leer": (pos(52, 14), pos(7,27)),
    "Lübeck": (pos(53, 52), pos(10,41)),
    "Köln": (pos(50,56), pos(6,57)),
    "New York": (pos(40,43), pos(-74, 0)),
}

def sunrise_sunset_utc(
    latitude: float,
    longitude: float,
    day: date
) -> Tuple[Optional[datetime], Optional[datetime]]:
    """
    Computes the Sunrise and Sunset in UTC.

    return:
    - (sunrise_utc, sunset_utc) datetime tuple
    - (None, None) at polar day / polar night
    """

    # 1. Day of the Year
    N = day.timetuple().tm_yday

    # 2. Calculate degrees
    lat_rad = math.radians(latitude)

    # Declination of the sun
    decl = math.radians(
        23.44 * math.sin(math.radians((360 / 365) * (N - 81)))
    )

    # Height of the sun inkl. Refraction
    h = math.radians(-0.833)

    # 5. Stundenwinkel
    cos_omega = (
        math.sin(h) - math.sin(lat_rad) * math.sin(decl)
    ) / (
        math.cos(lat_rad) * math.cos(decl)
    )

    # No sunrise / sunset on polar day / night
    if cos_omega < -1 or cos_omega > 1:
        return None, None

    omega = math.degrees(math.acos(cos_omega))

    # Equation of Time
    B = math.radians((360 / 365) * (N - 81))
    equation_of_time = (
        9.87 * math.sin(2 * B)
        - 7.53 * math.cos(B)
        - 1.5 * math.sin(B)
    )


    sunrise_solar = 12 - omega / 15
    sunset_solar  = 12 + omega / 15

    sunrise_utc = sunrise_solar - longitude / 15 - equation_of_time / 60
    sunset_utc  = sunset_solar  - longitude / 15 - equation_of_time / 60

    def to_datetime(utc_hours: float) -> datetime:
        utc_hours = utc_hours % 24
        hours = int(utc_hours)
        minutes = int((utc_hours - hours) * 60)
        seconds = int((((utc_hours - hours) * 60) - minutes) * 60)

        return datetime(
            year=day.year,
            month=day.month,
            day=day.day,
            hour=hours,
            minute=minutes,
            second=seconds,
            tzinfo=timezone.utc
        )

    return (
        to_datetime(sunrise_utc),
        to_datetime(sunset_utc)
    )

def main():
    parser = argparse.ArgumentParser(
        description="Prints sunrise and sunset of a given location in local tine.")
    parser.add_argument("-l", "--location", type=str, default="Berlin",
        help="""Either a known location or position in format LATITUTE:LONGITUDE,
            Default: Berlin""")
    parser.add_argument("-L", "--list", action="store_true",
        help="Lists known locations")
    parser.add_argument("day", type=str, nargs="?",
        help="date in format dd.mm.yyyy, Default: current date")
    args = parser.parse_args()

    if args.list:
        for location, pos in KNOWN_LOCATIONS.items():
            latitude, longitude = pos
            print(f"{location} ({latitude:0.2f}, {longitude:0.2f})")
        return

    if args.location in KNOWN_LOCATIONS:
        latitude, longitude = KNOWN_LOCATIONS[args.location]
    else:
        latitude, longitude = [float(x) for x in args.location.split(":")]

    day = datetime.strptime(args.day, "%d.%m.%Y").date() if args.day else datetime.now()
    sunrise, sunset = sunrise_sunset_utc(latitude, longitude, day)
    if sunset != None:
        print(sunrise.astimezone())
        print(sunset.astimezone())
    else:
        print("Kein Sonnenaufgang")

if __name__ == "__main__":
    main()