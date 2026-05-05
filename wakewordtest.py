import pvporcupine
from pvrecorder import PvRecorder
import os

accessKey = "" 

try:
    porcupine = pvporcupine.create(
        access_key=accessKey, 
        keywords=['picovoice'],
        sensitivities=[0.1]
    )
    
    recorder = PvRecorder(device_index=0, frame_length=porcupine.frame_length) # use verifymic.py to check index each time
    recorder.start()

    print("listening for 'picovoice'...")

    while True:
        pcm = recorder.read() 

        result = porcupine.process(pcm)

        if result >= 0:
            print("\nwake word detected yippee")
            os.system("speaker-test -D plughw:2,0 -t sine -f 800 -l 1") # blares a horrible siren noise to prove it works

except KeyboardInterrupt:
    print("\nstopping")
finally:
    recorder.stop()
    recorder.delete()
    porcupine.delete()