from mirte_robot import robot
import time

mirte = robot.createRobot()

print("reading sensors")

try:
    while True:
        distLeft = mirte.getDistance('left')
        distRight = mirte.getDistance('right')

        print(f"distance -> left: {distLeft} | right: {distRight}", end="\r")
        
        time.sleep(0.01)  # take readings 10 times per second

except KeyboardInterrupt:
    print("\nstopping sensor stream.")