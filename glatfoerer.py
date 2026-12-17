from time import sleep_ms, ticks_ms, ticks_diff

import display
import vejr

INTERVAL = 15 * 60 * 1000


def opdater():
    data = vejr.hent_vejr()
    if data is None:
        display.skriv(0, "Vejr: ingen data")
        display.skriv(1, "")
        display.skriv(2, "")
        display.skriv(3, "")
        return

    temp = data["temperature_2m"]
    fugt = data["relative_humidity_2m"]
    nedboer = data["precipitation"]
    dug = vejr.dugpunkt(temp, fugt)
    glat = vejr.risiko(temp, dug, nedboer)

    print(temp, fugt, nedboer, dug, glat)
    display.skriv(0, "Temp: " + str(temp) + " C")
    display.skriv(1, "Dugpunkt: " + str(dug) + " C")
    display.skriv(2, "Nedboer: " + str(nedboer) + " mm")
    display.skriv(3, "Glatfoere: " + glat)


display.skriv(0, "Krav 17")
opdater()
sidst = ticks_ms()

try:
    while True:
        if ticks_diff(ticks_ms(), sidst) >= INTERVAL:
            sidst = ticks_ms()
            opdater()
        sleep_ms(10)

except KeyboardInterrupt:
    print("Stoppet")
