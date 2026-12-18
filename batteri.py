from machine import ADC, Pin

adc = ADC(Pin(34))
adc.atten(ADC.ATTN_11DB)

def hent_batteri():
   
    total = 0
    for i in range(50):
        total = total + adc.read_uv()
    gennemsnit = total / 50
    spaending = gennemsnit / 1000000 * 2

   
    if spaending >= 4.20:
        return 100
    elif spaending >= 4.10:
        return 90
    elif spaending >= 4.00:
        return 80
    elif spaending >= 3.93:
        return 70
    elif spaending >= 3.87:
        return 60
    elif spaending >= 3.82:
        return 50
    elif spaending >= 3.78:
        return 40
    elif spaending >= 3.74:
        return 30
    elif spaending >= 3.68:
        return 20
    elif spaending >= 3.60:
        return 10
    else:
        return 0