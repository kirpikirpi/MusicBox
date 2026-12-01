from mfrc522 import SimpleMFRC522
from pathlib import Path
import pygame
import time
import lgpio
import threading

CHIP = 0
#all pins are GIPO, not pin nr.
PIN_off=27 #red, off button-not connected right now 011226
PIN_v_up=16 #yellow, plus pin, raise volume
PIN_v_down=17 #blue, lower volume

h = lgpio.gpiochip_open(CHIP) #hendl
lgpio.gpio_claim_alert(h, PIN_off, lgpio.RISING_EDGE, lgpio.SET_PULL_UP)
lgpio.gpio_claim_alert(h, PIN_v_up, lgpio.RISING_EDGE, lgpio.SET_PULL_UP)
lgpio.gpio_claim_alert(h, PIN_v_down, lgpio.RISING_EDGE, lgpio.SET_PULL_UP)
lgpio.gpio_set_debounce_micros(h, PIN_off, 100_000)   # 200 ms equals bouncetime=200
lgpio.gpio_set_debounce_micros(h, PIN_v_up, 100_000)
lgpio.gpio_set_debounce_micros(h, PIN_v_down, 100_000)

pygame.mixer.init(channels=1)
reader = SimpleMFRC522()
lastReading = ""
debug=True #prints out debug messages
volume=0.1 #starting volume
text="kwörker"
last_played = None #logic needed when song ends (avoid looping of song)
tag_timeout = True #possible to read old chip again
timeout_time = 2 #in seconds

def play_soundtrack(soundtrack_path, volume):
    pygame.mixer.music.load(soundtrack_path)
    pygame.mixer.music.play()
    pygame.mixer.music.set_volume(volume)

#takes in text from RFID scanner and returns a path string
def build_path(txt):
    path = Path("/home/box/Audio_Resources")
    audioFile = txt.rstrip()
    audio = path/audioFile
    return audio

#changes volume up or down, depending on corresponding channel, needs current volume
#for storage of value outside of callback
def volume_change(chip, channel, level, timestamp):
    global volume
    planned_volume = volume
    if(channel==PIN_v_up):
        planned_volume+=0.05
    elif(channel==PIN_v_down):
        planned_volume-=0.05
    volume = max(min(planned_volume,1),0)
    pygame.mixer.music.set_volume(volume)
    if(debug==True):
        print(f"volume change: {channel}, Volume: {volume}")

def shutdown(chip, channel, level, timestamp):
    print("shutting down...")

#callbacks for buttons
cb = lgpio.callback(h, PIN_off, lgpio.RISING_EDGE, shutdown)
cb1 = lgpio.callback(h, PIN_v_up, lgpio.RISING_EDGE, volume_change)
cb2 = lgpio.callback(h, PIN_v_down, lgpio.RISING_EDGE, volume_change)

#Timout logic (no tag scanned)
timer = None

def on_timeout():
    print("tag timeout")
    pygame.mixer.music.pause()

def reset_timer(ms=1500):
    global timer
    if timer:
        timer.cancel()
    timer = threading.Timer(ms/1000, on_timeout)
    timer.start()

while True:
    id, text = reader.read()
    tag_present = text.count(".wav")>0
    print("Tag status: {tag_present}")
    playing = pygame.mixer.music.get_busy()

    if tag_present:
        if text != last_played:
            play_soundtrack(build_path(text), volume)
            last_played = text
            print(f"last played: {last_played}")
        elif (text == last_played) and not playing:
            pygame.mixer.music.unpause()
    else:
        if not playing:
            last_played = None
    reset_timer()
    time.sleep(1)


###TODO: if song is finished and tag is timeout, last played is None

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    cb.cancel()
    cb1.cancel()
    cb2.cancel()
    lgpio.gpiochip_close(h)
