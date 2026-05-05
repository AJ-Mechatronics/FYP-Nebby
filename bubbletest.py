import pvporcupine
from pvrecorder import PvRecorder
import os



# put your own access key in here and path to your wake word model
access_key = "" 
keyword_path = ""

porcupine = pvporcupine.create(access_key=access_key, keyword_paths=[keyword_path])
recorder = PvRecorder(device_index=0, frame_length=porcupine.frame_length)

print("listening for 'X'...")

try:
    recorder.start()
    while True:
        pcm = recorder.read()
        result = porcupine.process(pcm)
        if result >= 0:
            print("HEARD X!")
            os.system("aplay -D plughw:2,0 /home/mirte/hello.wav &") # use your own device index and card for plughw

finally:
    recorder.stop()
    porcupine.delete()