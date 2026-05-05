import pvporcupine
from pvrecorder import PvRecorder
import os

accessKey = "" # picovoice access key


try:
    
    porcupine = pvporcupine.create(
        access_key=accessKey, 
        keywords=['bumblebee'],
        sensitivities=[0.5]
    )
    
    recorder = PvRecorder(device_index=0, frame_length=porcupine.frame_length)     # start recorder - device index 0 is USB mic for me

    recorder.start()

    print("listening...")

    while True:
        # reads in a frame of audio
        pcm = recorder.read() 

        result = porcupine.process(pcm)    # processes the audio frame to check for wake word


        if result >= 0:         # result >= 0 means successful detection 

            print("\n hello! playing beep...")
            
            
            os.system("aplay -D plughw:2,0 /home/mirte/hello.wav &") # speaker device index = 0

except KeyboardInterrupt:
    print("\nstopping...")
finally:
    # delete instances ensures the audio device isn't locked to old instance after restart
    if 'recorder' in locals():
        recorder.stop()
        recorder.delete()
    if 'porcupine' in locals():
        porcupine.delete()