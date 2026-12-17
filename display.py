from machine import Pin
from gpio_lcd import GpioLcd

lcd = GpioLcd(rs_pin=Pin(27), enable_pin=Pin(25),
              d4_pin=Pin(33), d5_pin=Pin(32), d6_pin=Pin(21), d7_pin=Pin(22),
              num_lines=4, num_columns=20)
lcd.clear()


def skriv(linje, tekst):
    tekst = tekst + " " * (20 - len(tekst))
    lcd.move_to(0, linje)
    lcd.putstr(tekst)
