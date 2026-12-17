from machine import Pin, time_pulse_us
from neopixel import NeoPixel
from time import sleep_us

GROEN = (0, 64, 0)
GUL = (64, 40, 0)
ROED = (64, 0, 0)
SLUKKET = (0, 0, 0)

GROEN_GRAENSE = 300
ROED_GRAENSE = 100
MAKS_AFSTAND = 400
TEMP = 20
ANTAL_LED = 12

trig = Pin(23, Pin.OUT)
echo = Pin(35, Pin.IN)
ring = NeoPixel(Pin(5, Pin.OUT), ANTAL_LED)
trig.value(0)

maalinger = []


def lydhastighed(temp):
    return 331.3 + 0.606 * temp


def afstand_cm(tid_us, temp):
    if tid_us < 0:
        return MAKS_AFSTAND
    cm = tid_us * lydhastighed(temp) / 20000
    if cm > MAKS_AFSTAND:
        return MAKS_AFSTAND
    return round(cm)


def median(maalinger):
    sorteret = sorted(maalinger)
    return sorteret[len(sorteret) // 2]


def farve(cm):
    if cm >= GROEN_GRAENSE:
        return GROEN
    elif cm > ROED_GRAENSE:
        return GUL
    else:
        return ROED


def skal_blinke(cm):
    return cm <= ROED_GRAENSE


def maal(temp=TEMP):
    if temp == None:
        temp = TEMP
    trig.value(1)
    sleep_us(10)
    trig.value(0)
    tid = time_pulse_us(echo, 1, 30000)
    maalinger.append(afstand_cm(tid, temp))
    if len(maalinger) > 5:
        maalinger.pop(0)
    return median(maalinger)


def vis_farve(rgb):
    for i in range(ANTAL_LED):
        ring[i] = rgb
    ring.write()