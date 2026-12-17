import ssl
import gc
import json
from umqtt.simple import MQTTClient
import secrets

BROKER = "192.168.50.10"
PORT = 8883
EMNE = "scs/cykel1/telemetri"

klient = None


def lav_ctx():
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.verify_mode = ssl.CERT_REQUIRED
    f = open("ca.der", "rb")
    ctx.load_verify_locations(cadata=f.read())
    f.close()
    return ctx


def forbind():
    global klient
    gc.collect()
    klient = MQTTClient("cykel1", BROKER, port=PORT,
                        user=secrets.MQTT_USER, password=secrets.MQTT_PASS,
                        ssl=lav_ctx(), keepalive=60)
    klient.connect()
    print("Forbundet til Home Assistant med TLS")


def send(data):
    global klient
    try:
        if klient is None:
            forbind()
        klient.publish(EMNE, json.dumps(data))
        return True
    except Exception as e:
        print("MQTT-fejl:", e)
        try:
            klient.sock.close()
        except Exception:
            pass
        klient = None
        return False