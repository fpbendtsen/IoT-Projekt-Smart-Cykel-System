import math
import requests


def hent_vejr(lat, lon):
    url = ("https://api.open-meteo.com/v1/forecast?latitude=" + str(lat)
           + "&longitude=" + str(lon)
           + "&current=temperature_2m,relative_humidity_2m,precipitation")
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            response.close()
            return data["current"]
        print("Fejl:", response.status_code)
        response.close()
    except:
        print("Ingen forbindelse - kunne ikke hente vejr")
    return None


def dugpunkt(temp, fugt):
    a = 17.62
    b = 243.12
    gamma = math.log(fugt / 100) + (a * temp) / (b + temp)
    return round(b * gamma / (a - gamma), 1)


def risiko(temp, dugpunkt, nedboer):
    if temp <= 0 and (nedboer > 0 or temp - dugpunkt < 2):
        return "HOEJ"
    elif temp <= 3:
        return "MIDDEL"
    else:
        return "LAV"
