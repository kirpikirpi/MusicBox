import time
import lgpio

CHIP = 0
#all pins are GIPO, not pin nr.
#PIN_off=27 #red, off button
PIN_v_up=16 #yellow, plus pin, raise volume
PIN_v_down=17 #blue, lower volume

h = lgpio.gpiochip_open(CHIP) #hendl
#lgpio.gpio_claim_alert(h, PIN_off, lgpio.RISING_EDGE, lgpio.SET_PULL_UP)
lgpio.gpio_claim_alert(h, PIN_v_up, lgpio.RISING_EDGE, lgpio.SET_PULL_UP)
lgpio.gpio_claim_alert(h, PIN_v_down, lgpio.RISING_EDGE, lgpio.SET_PULL_UP)
#lgpio.gpio_set_debounce_micros(h, PIN_off, 200_000)   # 200 ms equals bouncetime=200
lgpio.gpio_set_debounce_micros(h, PIN_v_up, 200_000)
lgpio.gpio_set_debounce_micros(h, PIN_v_down, 200_000)

def button_callback(chip, gpio, level, timestamp):
    print("button pressed")
    print("GPIO:", gpio)

#cb = lgpio.callback(h, PIN_off, lgpio.RISING_EDGE, button_callback)
cb1 = lgpio.callback(h, PIN_v_up, lgpio.RISING_EDGE, button_callback)
cb2 = lgpio.callback(h, PIN_v_down, lgpio.RISING_EDGE, button_callback)

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    #cb.cancel()
    cb1.cancel()
    cb2.cancel()
    lgpio.gpiochip_close(h)
