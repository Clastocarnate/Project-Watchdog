import RPi.GPIO as GPIO
import time

# Pin setup
ENA = 3
IN1 = 5
IN2 = 7
IN3 = 11
IN4 = 13
ENB = 15

GPIO.setmode(GPIO.BOARD)   # use physical pin numbering
GPIO.setwarnings(False)

# Set pins as outputs
GPIO.setup(ENA, GPIO.OUT)
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(IN3, GPIO.OUT)
GPIO.setup(IN4, GPIO.OUT)
GPIO.setup(ENB, GPIO.OUT)

# Enable pins as PWM for speed control
pwm_a = GPIO.PWM(ENA, 1000)  # 1 kHz
pwm_b = GPIO.PWM(ENB, 1000)

pwm_a.start(100)  # full speed
pwm_b.start(100)

try:
    while True:
        print("Motors forward...")
        # Motor A forward (IN1 HIGH, IN2 LOW)
        GPIO.output(IN1, GPIO.HIGH)
        GPIO.output(IN2, GPIO.LOW)
        
        # Motor B forward (IN3 HIGH, IN4 LOW)
        GPIO.output(IN3, GPIO.HIGH)
        GPIO.output(IN4, GPIO.LOW)
        
        time.sleep(5)

        print("Stop...")
        # Stop motors
        GPIO.output(IN1, GPIO.LOW)
        GPIO.output(IN2, GPIO.LOW)
        GPIO.output(IN3, GPIO.LOW)
        GPIO.output(IN4, GPIO.LOW)
        
        time.sleep(2)

except KeyboardInterrupt:
    print("Exiting...")
    pwm_a.stop()
    pwm_b.stop()
    GPIO.cleanup()

