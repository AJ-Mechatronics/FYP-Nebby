
# pyenv activate nebby-env or whatever you named yours if using one
# the ros doesnt like working on boot so run sudo systemctl restart mirte-ros.service

# if the speaker is being weird, release it from old processes with: sudo killall -9 aplay

# make sure you're using python 3.8.10 before the virtual environment (vs code has started making the decision for me and it's WRONG)
# my virt enviro uses 3.9.16



import pvporcupine
import pvrhino
from pvrecorder import PvRecorder
import os
import time
import random
from mirte_robot import robot
from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from PIL import Image

#### screen setup ####

# initialise both displays, i2c-1 is left, i2c-3 is right
leftEye = ssd1306(i2c(port=1, address=0x3C))
rightEye = ssd1306(i2c(port=3, address=0x3C))

#### screen functions ####
def setEyeImageBoth(imagePath):
    # load the image and convert to 1-bit color
    image = Image.open(imagePath).convert('1')
    
    # display the image on both eyes
    leftEye.display(image)
    rightEye.display(image)


def setEyeImageLeft(imagePath):
    # load the image and convert to 1-bit color
    image = Image.open(imagePath).convert('1')
    
    # display the image on left eye
    leftEye.display(image)


def setEyeImageRight(imagePath):
    # load the image and convert to 1-bit color
    image = Image.open(imagePath).convert('1')
    
    # display the image on right eye
    rightEye.display(image)

dizzyImagePath = "/home/mirte/nebbyEyes/dizzy.png"
eyeClosedImagePath = "/home/mirte/nebbyEyes/eyeClosed.png"
eyeClosing1ImagePath = "/home/mirte/nebbyEyes/eyeClosing1.png"
eyeClosing2ImagePath = "/home/mirte/nebbyEyes/eyeClosing2.png"
heartEyeImagePath = "/home/mirte/nebbyEyes/heart.png"
openEyeImagePath = "/home/mirte/nebbyEyes/openEye.png"
sadEyeLeftImagePath = "/home/mirte/nebbyEyes/sadLeft.png"
sadEyeRightImagePath = "/home/mirte/nebbyEyes/sadRight.png"
lookLeftImagePath = "/home/mirte/nebbyEyes/lookLeftFinalV2.png"
lookRightImagePath = "/home/mirte/nebbyEyes/lookRightFinalV2.png"

## open the eye images once at the start to optimise ###

dizzyImage = Image.open(dizzyImagePath).convert('1')
eyeClosedImage = Image.open(eyeClosedImagePath).convert('1')
eyeClosingImage1 = Image.open(eyeClosing1ImagePath).convert('1')
eyeClosingImage2 = Image.open(eyeClosing2ImagePath).convert('1')
heartImage = Image.open(heartEyeImagePath).convert('1')
openEyeImage = Image.open(openEyeImagePath).convert('1')
sadEyeLeft = Image.open(sadEyeLeftImagePath).convert('1')
sadEyeRight = Image.open(sadEyeRightImagePath).convert('1')
lookRightEye = Image.open(lookRightImagePath).convert('1')
lookLeftEye = Image.open(lookLeftImagePath).convert('1')


### setup ###

accessKey = "" 

keywordPath = ""

mirte = robot.createRobot()

os.system("amixer -c 2 sset 'PCM' 100%") # maxes the speaker volume

# wake word setup
porcupine = pvporcupine.create(access_key=accessKey, keyword_paths=[keywordPath], sensitivities=[0.5]) # tweak sensitivity to your own liking

recorder = PvRecorder(device_index=0, frame_length=porcupine.frame_length)
recorder.start()

# speech to intent setup
rhino = pvrhino.create(
    access_key=accessKey,
    context_path=""
)

### stop function definitions ###

def stopRobot():
    print("stopping motors!")
    mirte.setMotorSpeed("left", 0)
    mirte.setMotorSpeed("right", 0) # stops left and right motors
    setEyeImageBoth(eyeClosedImagePath)

def stopRobotObstacle():
    os.system("aplay -D plughw:2,0 /home/mirte/confused_obstacle.wav &") # plays his confused beep, & allows the program to continue without waiting for the sound to finish
    print("stopping motors!")
    mirte.setMotorSpeed("left", 0)
    mirte.setMotorSpeed("right", 0)
    time.sleep(1)
    setEyeImageBoth(dizzyImagePath)
    os.system("aplay -D plughw:2,0 /home/mirte/bump.wav &")
    mirte.setMotorSpeed("left", 40) # does a mini U turn for 2 seconds
    mirte.setMotorSpeed("right", 25)
    time.sleep(2)

def stopRobotName():
    print("stopping motors!")
    mirte.setMotorSpeed("left", 0)
    mirte.setMotorSpeed("right", 0)
    setEyeImageLeft(sadEyeLeftImagePath) # instead of making a new "eyebrow raised" image, just have one eye look "sad" gives the impression of a raised eyebrow
    os.system("aplay -D plughw:2,0 /home/mirte/hello.wav &") # acknowledges he heard his name :)
    
print("i'm exploring, mam!")

# opens his eyes once on boot ##
setEyeImageBoth(openEyeImagePath)


try:
    while True:

    
        pcm = recorder.read()
        voiceDetected = porcupine.process(pcm) >= 0
        distanceLeft = mirte.getDistance("left")
        distanceRight = mirte.getDistance("right")


        if distanceLeft < 15 or distanceRight < 15:
            print(f"\nobstacle detected! what are you?")
            
            stopRobotObstacle()
        
        if voiceDetected !=0:
            print("\ni heard you!")
            stopRobotName()

            startTime = time.time()
            while (time.time() - startTime) < 4.0:
                pcm = recorder.read()
                isFinalized = rhino.process(pcm)

                if isFinalized:

                    inference = rhino.get_inference()
                    if inference.is_understood:
                        print(f"i understood! intent: {inference.intent}")
                        intent = inference.intent # "MovementDirection"
                        slots = inference.slots   # {"direction": "forward"}

                        if intent == "MovementDirection":
                            direction = slots.get("direction")
        
                            if direction == "forward":
                                os.system("aplay -D plughw:2,0 /home/mirte/forward.wav &")
                                print("driving forward!")
                                mirte.setMotorSpeed("left", -50)
                                mirte.setMotorSpeed("right", -50)
                                time.sleep(1)
                                mirte.setMotorSpeed("left", 0)
                                mirte.setMotorSpeed("right", 0)
                                setEyeImageBoth(openEyeImagePath)

                            
                            elif direction == "backward":
                                print("backing up!")
                                mirte.setMotorSpeed("left", 50)
                                mirte.setMotorSpeed("right", 50)
                                time.sleep(1)
                                mirte.setMotorSpeed("left", 0)
                                mirte.setMotorSpeed("right", 0)
                                setEyeImageBoth(openEyeImagePath)

                           
                            elif direction == "left":
                                os.system("aplay -D plughw:2,0 /home/mirte/direction.wav &")
                                setEyeImageBoth(lookLeftImagePath)
                                mirte.setMotorSpeed("left", 30)
                                mirte.setMotorSpeed("right", -30)
                                time.sleep(0.7)
                                mirte.setMotorSpeed("left", 0)
                                mirte.setMotorSpeed("right", 0)
                                setEyeImageBoth(openEyeImagePath)


                            elif direction == "right":
                                os.system("aplay -D plughw:2,0 /home/mirte/direction.wav &")
                                setEyeImageBoth(lookRightImagePath)
                                mirte.setMotorSpeed("left", -30)
                                mirte.setMotorSpeed("right", 30)
                                time.sleep(0.75)
                                mirte.setMotorSpeed("left", 0)
                                mirte.setMotorSpeed("right", 0)
                                setEyeImageBoth(openEyeImagePath)


                        elif intent == "EmergencyStop":
                            os.system("aplay -D plughw:2,0 /home/mirte/stopV2.wav &")
                            print("emergency stop!")
                            stopRobot()
                            time.sleep(5)
                            setEyeImageBoth(openEyeImagePath)


                        elif intent == "DanceBreak":
                            print("party time!")
                            os.system("amixer -c 2 sset 'PCM' 60%")
                            os.system("aplay -D plughw:2,0 song path &") # use any song clip you like but be careful w volume
                            startTime = time.time()
                                
                            while time.time()- startTime < 26:
                                
                                setEyeImageBoth(eyeClosedImagePath)

                                
                                mirte.setMotorSpeed("left", 60)
                                mirte.setMotorSpeed("right", -60)
                                time.sleep(0.5)
                                mirte.setMotorSpeed("left", -60)
                                mirte.setMotorSpeed("right", 60)
                                time.sleep(0.5)

                            os.system("sudo killall -9 aplay")
                            os.system("amixer -c 2 sset 'PCM' 100%") 
                            mirte.setMotorSpeed("left", 0)
                            mirte.setMotorSpeed("right", 0)
                            setEyeImageBoth(openEyeImagePath)

                    else:
                        setEyeImageBoth(openEyeImagePath)

        else:
            # random walk logic
            # every loop, there's a small chance to change direction or "blink"
            if random.random() > 0.95: 
                leftSpeed = random.randint(-60, -20)
                rightSpeed = random.randint(-60, -20)
                mirte.setMotorSpeed("left", leftSpeed)
                mirte.setMotorSpeed("right", rightSpeed)
            if random.random() > 0.99: 
                setEyeImageBoth(eyeClosedImagePath)
                setEyeImageBoth(openEyeImagePath)


            
except KeyboardInterrupt:
    stopRobot()
finally:
    recorder.stop()
    recorder.delete()
    porcupine.delete()