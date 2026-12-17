from machine import Pin, PWM, I2C
from mpu6050 import MPU6050
from uthingsboard.client import TBDeviceMqttClient
import time
import network
import secrets


BREMSE_GRAENSE = -1.0   
ANTAL_I_TRAEK = 2
LYS_TID_MS = 1000       
ALARM_GRAENSE = 1       
VENTETID_MS = 30000     


lys = Pin(26, Pin.OUT)
lys.value(0)
buzzer = PWM(Pin(14), freq=2000, duty=0)

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
imu = MPU6050(i2c)
time.sleep_ms(500)



def laes_x():
    vaerdier = imu.get_values()
    return vaerdier["acceleration x"] / 16384 * 9.82



def kalibrer():
    summen = 0
    for i in range(50):
        summen = summen + laes_x()
        time.sleep_ms(20)
    return summen / 50



alarm_til = False
alarm_udloest = False
hvile = 0
sidst_sendt = 0
slaaet_til_tid = 0
forbundet = False



def send_status():
    global sidst_sendt
    if not forbundet:
        return
    client.send_telemetry({"alarm_til": alarm_til, "alarm_udloest": alarm_udloest})
    sidst_sendt = time.ticks_ms()



def besked_fra_thingsboard(request_id, method, params):
    global alarm_til, alarm_udloest, hvile, slaaet_til_tid
    print("Besked:", method, params)
    if method == "setValue":
        alarm_til = params
        alarm_udloest = False
        lys.value(0)
        buzzer.duty(0)
        hvile = kalibrer()
        slaaet_til_tid = time.ticks_ms()
        send_status()



wlan = network.WLAN(network.STA_IF)
client = TBDeviceMqttClient(secrets.SERVER_IP_ADDRESS, access_token=secrets.ACCESS_TOKEN, keepalive=60)
client.set_server_side_rpc_request_handler(besked_fra_thingsboard)
if wlan.isconnected():
    client.connect()
    forbundet = True
    print("Forbundet til ThingsBoard")
    send_status()
else:
    print("Ingen WiFi - koerer uden ThingsBoard")


print("Kalibrerer - hold MPU'en helt stille...")
hvile = kalibrer()
print("Klar. Hvileniveau:", round(hvile, 2))

taeller = 0
sidst_bremset = 0

while True:
    if forbundet:
        client.check_msg()


    if time.ticks_diff(time.ticks_ms(), sidst_sendt) > 20000:
        send_status()

    
    if alarm_udloest:
        lys.value(1)
        buzzer.duty(512)
        time.sleep_ms(200)
        lys.value(0)
        buzzer.duty(0)
        time.sleep_ms(200)

    
    elif alarm_til:
        if time.ticks_diff(time.ticks_ms(), slaaet_til_tid) > VENTETID_MS:
            if abs(laes_x() - hvile) > ALARM_GRAENSE:
                alarm_udloest = True
                print("ALARM!")
                send_status()
        time.sleep_ms(100)

    
    else:
        acc = laes_x() - hvile

        if acc < BREMSE_GRAENSE:
            taeller = taeller + 1
        else:
            taeller = 0

        if taeller >= ANTAL_I_TRAEK:
            lys.value(1)
            sidst_bremset = time.ticks_ms()

        if time.ticks_diff(time.ticks_ms(), sidst_bremset) > LYS_TID_MS:
            lys.value(0)

        time.sleep_ms(40)