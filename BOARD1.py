from machine import UART
from gps_simple import GPS_SIMPLE
from uthingsboard.client import TBDeviceMqttClient
from vejr_api import hent_vejr, dugpunkt, risiko
from batteri import hent_batteri
from display import skriv
from time import sleep
import afstand
import network
import secrets
import ha_mqtt
import time

MIN_FART = 2      
VEJR_HVER = 900   
STILLE_TID = 180  

uart = UART(2, 9600)
gps = GPS_SIMPLE(uart)

wlan = network.WLAN(network.STA_IF)

client = TBDeviceMqttClient(secrets.SERVER_IP_ADDRESS,
                            access_token=secrets.ACCESS_TOKEN, keepalive=60)
forbundet = False
if wlan.isconnected():
    client.connect()
    forbundet = True
    print("Forbundet til ThingsBoard")
else:
    print("Ingen WiFi - koerer uden ThingsBoard")

temperatur = None
glatfoere = None
vejr_taeller = VEJR_HVER
stille_taeller = 0
parkeret = False
tyveri = "Nej"
cm = afstand.MAKS_AFSTAND
blink = True
sekund_taeller = 0
sidst_sendt = 0

def kurs_til_retning(kurs):
    if kurs < 22.5:
        return "N"
    elif kurs < 67.5:
        return "NE"
    elif kurs < 112.5:
        return "E"
    elif kurs < 157.5:
        return "SE"
    elif kurs < 202.5:
        return "S"
    elif kurs < 247.5:
        return "SW"
    elif kurs < 292.5:
        return "W"
    elif kurs < 337.5:
        return "NW"
    else:
        return "N"

while True:
    
    cm = afstand.maal(temperatur)
    if afstand.skal_blinke(cm):
        blink = not blink
        if blink:
            afstand.vis_farve(afstand.ROED)
        else:
            afstand.vis_farve(afstand.SLUKKET)
        skriv(3, "PAS PAA: OVERHALING")
    else:
        afstand.vis_farve(afstand.farve(cm))

    
    sekund_taeller = sekund_taeller + 1
    if sekund_taeller >= 10:
        sekund_taeller = 0

        if not afstand.skal_blinke(cm):
            if glatfoere != None:
                skriv(3, f"Glatfoere: {glatfoere}")
            else:
                skriv(3, "")

        if gps.receive_nmea_data():
            if gps.get_validity() == "A":
                lat = gps.get_latitude()
                lon = gps.get_longitude()
                kurs = gps.get_course()
                fart = gps.get_speed()
                batteri = hent_batteri()
                retning = kurs_til_retning(kurs)
                if fart < MIN_FART:
                    fart = 0
               
                if fart == 0:
                    stille_taeller = stille_taeller + 1
                else:
                    stille_taeller = 0
                if stille_taeller >= STILLE_TID:
                    parkeret = True
                if parkeret == True and fart > 0:
                    tyveri = "Muligt tyveri!"
                    print("ADVARSEL: Cyklen flyttes!")
                
                if wlan.isconnected():
                    vejr_taeller = vejr_taeller + 1
                    if vejr_taeller >= VEJR_HVER:
                        try:
                            vejr = hent_vejr(lat, lon)
                        except:
                            vejr = None
                            print("Kunne ikke hente vejr")
                        if vejr != None:
                            temperatur = vejr["temperature_2m"]
                            dp = dugpunkt(temperatur, vejr["relative_humidity_2m"])
                            glatfoere = risiko(temperatur, dp, vejr["precipitation"])
                        else:
                            temperatur = None
                            glatfoere = None
                        vejr_taeller = 0
                    telemetry = {"latitude": lat, "longitude": lon, "speed": fart,
                                 "course": kurs, "battery": batteri,
                                 "temperature": temperatur, "ice_risk": glatfoere,
                                 "tyveri": tyveri, "afstand": cm}
                    try:
                        client.send_telemetry(telemetry)
                        print("Sendt:", telemetry)
                    except:
                        print("Kunne ikke sende til ThingsBoard")
                else:
                    print("Intet netvaerk")
                    temperatur = None
                    glatfoere = None
                    vejr_taeller = VEJR_HVER
                skriv(0, f"{round(fart, 1)} km/t {retning} Bat{batteri}%")
                skriv(1, f"N{round(lat, 5)} E{round(lon, 5)}")
                if temperatur != None:
                    skriv(2, f"Temp: {temperatur} C")
                else:
                    skriv(2, "Vejr: ingen data")
                if time.ticks_diff(time.ticks_ms(), sidst_sendt) > 10000:
                    data = {"fart": fart, "retning": retning, "lat": lat,
                            "lon": lon, "batteri": batteri, "temperatur": temperatur}
                    if ha_mqtt.send(data):
                        print("Sendt til HA:", data)
                    sidst_sendt = time.ticks_ms()
            else:
                print("Venter paa GPS-fix")
                skriv(0, "Venter paa GPS...")

    sleep(0.1)