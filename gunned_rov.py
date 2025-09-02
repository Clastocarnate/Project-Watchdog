from evdev import InputDevice, categorize, ecodes
import RPi.GPIO as GPIO
import time

# ---------------- Motor Pins ----------------
ENA = 3
IN1 = 5
IN2 = 7
IN3 = 11
IN4 = 13
ENB = 15

# ---------------- Servo Pin -----------------
SERVO_PIN = 12  # BOARD pin 12

# ---------------- Setup ---------------------
GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)

# Motor pins
GPIO.setup(ENA, GPIO.OUT)
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(IN3, GPIO.OUT)
GPIO.setup(IN4, GPIO.OUT)
GPIO.setup(ENB, GPIO.OUT)

pwm_a = GPIO.PWM(ENA, 1000)
pwm_b = GPIO.PWM(ENB, 1000)
pwm_a.start(0)  # Motors stopped
pwm_b.start(0)

# Servo pin
GPIO.setup(SERVO_PIN, GPIO.OUT)
servo = GPIO.PWM(SERVO_PIN, 50)  # 50 Hz for standard servo
servo.start(0)

# ---------------- Servo Control -----------------
servo_angle = 90  # start at 90 degrees
servo_step = 5    # step size in degrees
servo_repeat_delay = 0.1  # seconds between repeats
servo_dec_pressed = False
servo_inc_pressed = False

def set_servo_angle(angle):
    """Convert angle (0–180) into duty cycle and set servo"""
    duty = 2 + (angle / 18)  # formula for SG90 / common servos
    GPIO.output(SERVO_PIN, True)
    servo.ChangeDutyCycle(duty)
    time.sleep(0.05)
    GPIO.output(SERVO_PIN, False)
    servo.ChangeDutyCycle(0)

# Initialize at 90°
set_servo_angle(servo_angle)

# ---------------- DualSense ----------------
gamepad = InputDevice('/dev/input/event11')

print(f"Connected to: {gamepad.name}")
print(f"Device path: {gamepad.path}")
print("Car + Servo controller active:")
print("D-pad: drive motors | Button 304 = Servo -5°, Button 307 = Servo +5°")
print("Hold buttons to auto-repeat")
print("Press Ctrl+C to stop\n")

# State tracking variables
dpad_x = 0
dpad_y = 0

# ---------------- Motor Functions ----------------
def stop_motors():
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.LOW)
    pwm_a.ChangeDutyCycle(0)
    pwm_b.ChangeDutyCycle(0)
    print("STOP")

def move_forward():
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    pwm_a.ChangeDutyCycle(100)
    pwm_b.ChangeDutyCycle(100)
    print("FORWARD")

def move_backward():
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    pwm_a.ChangeDutyCycle(100)
    pwm_b.ChangeDutyCycle(100)
    print("BACKWARD")

def turn_left():
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    pwm_a.ChangeDutyCycle(100)
    pwm_b.ChangeDutyCycle(100)
    print("TURN LEFT")

def turn_right():
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    pwm_a.ChangeDutyCycle(100)
    pwm_b.ChangeDutyCycle(100)
    print("TURN RIGHT")

def control_motors():
    if dpad_y == -1:
        move_forward()
    elif dpad_y == 1:
        move_backward()
    elif dpad_x == -1:
        turn_left()
    elif dpad_x == 1:
        turn_right()
    else:
        stop_motors()

# ---------------- Main Loop ----------------
try:
    stop_motors()
    
    last_servo_update = time.time()
    
    while True:
        try:
            events = gamepad.read()
            for event in events:
                # Handle D-pad
                if event.type == ecodes.EV_ABS:
                    if event.code == ecodes.ABS_HAT0X:
                        dpad_x = event.value
                        control_motors()
                    elif event.code == ecodes.ABS_HAT0Y:
                        dpad_y = event.value
                        control_motors()

                # Handle servo buttons (304 = decrease, 307 = increase)
                elif event.type == ecodes.EV_KEY:
                    if event.code == 304:  # Decrease servo angle
                        servo_dec_pressed = (event.value == 1)
                    elif event.code == 307:  # Increase servo angle
                        servo_inc_pressed = (event.value == 1)

            # Auto-repeat servo control
            now = time.time()
            if now - last_servo_update >= servo_repeat_delay:
                if servo_dec_pressed:
                    servo_angle = max(0, servo_angle - servo_step)
                    set_servo_angle(servo_angle)
                    print(f"Servo angle: {servo_angle}°")
                    last_servo_update = now
                elif servo_inc_pressed:
                    servo_angle = min(180, servo_angle + servo_step)
                    set_servo_angle(servo_angle)
                    print(f"Servo angle: {servo_angle}°")
                    last_servo_update = now

        except BlockingIOError:
            pass

except KeyboardInterrupt:
    print("\nStopping system...")
    stop_motors()
    pwm_a.stop()
    pwm_b.stop()
    servo.stop()
    GPIO.cleanup()
    print("GPIO cleanup complete")

except Exception as e:
    print(f"Error: {e}")
    stop_motors()
    pwm_a.stop()
    pwm_b.stop()
    servo.stop()
    GPIO.cleanup()

