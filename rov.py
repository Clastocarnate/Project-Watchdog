from evdev import InputDevice, categorize, ecodes
import RPi.GPIO as GPIO

# Pin Definition
ENA = 8
IN1 = 10
IN2 = 12
IN3 = 11
IN4 = 13
ENB = 15

GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)
GPIO.setup(ENA, GPIO.OUT)
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(IN3, GPIO.OUT)
GPIO.setup(IN4, GPIO.OUT)
GPIO.setup(ENB, GPIO.OUT)

pwm_a = GPIO.PWM(ENA, 1000)
pwm_b = GPIO.PWM(ENB, 1000)
pwm_a.start(0)  # Start with motors stopped
pwm_b.start(0)

# Your DualSense controller is at event11
gamepad = InputDevice('/dev/input/event16')

print(f"Connected to: {gamepad.name}")
print(f"Device path: {gamepad.path}")
print("Car controller active - Use D-pad to control:")
print("UP = Forward, DOWN = Backward, LEFT = Turn Left, RIGHT = Turn Right")
print("Press Ctrl+C to stop")
print()

# State tracking variables
dpad_x = 0  # -1=left, 0=center, 1=right
dpad_y = 0  # -1=up, 0=center, 1=down

def stop_motors():
    """Stop both motors"""
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.LOW)
    pwm_a.ChangeDutyCycle(0)
    pwm_b.ChangeDutyCycle(0)
    print("STOP")

def move_forward():
    """Both motors forward"""
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    pwm_a.ChangeDutyCycle(100)
    pwm_b.ChangeDutyCycle(100)
    print("FORWARD")

def move_backward():
    """Both motors backward"""
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    pwm_a.ChangeDutyCycle(100)
    pwm_b.ChangeDutyCycle(100)
    print("BACKWARD")

def turn_left():
    """Left motor backward, right motor forward (anticlockwise)"""
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    pwm_a.ChangeDutyCycle(100)
    pwm_b.ChangeDutyCycle(100)
    print("TURN LEFT (ANTICLOCKWISE)")

def turn_right():
    """Left motor forward, right motor backward (clockwise)"""
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    pwm_a.ChangeDutyCycle(100)
    pwm_b.ChangeDutyCycle(100)
    print("TURN RIGHT (CLOCKWISE)")

def control_motors():
    """Control motors based on current D-pad state"""
    if dpad_y == -1:  # UP pressed
        move_forward()
    elif dpad_y == 1:  # DOWN pressed
        move_backward()
    elif dpad_x == -1:  # LEFT pressed
        turn_left()
    elif dpad_x == 1:  # RIGHT pressed
        turn_right()
    else:  # Nothing pressed
        stop_motors()

try:
    # Initial state
    stop_motors()
    
    while True:
        try:
            events = gamepad.read()  # Returns list of events since last read
            for event in events:
                if event.type == ecodes.EV_ABS:  # D-pad only
                    if event.code == ecodes.ABS_HAT0X:
                        dpad_x = event.value  # -1, 0, or 1
                        control_motors()  # Update motors immediately
                    elif event.code == ecodes.ABS_HAT0Y:
                        dpad_y = event.value  # -1, 0, or 1
                        control_motors()  # Update motors immediately
                        
        except BlockingIOError:
            # No events available right now
            pass

except KeyboardInterrupt:
    print("\nStopping car...")
    stop_motors()
    pwm_a.stop()
    pwm_b.stop()
    GPIO.cleanup()
    print("GPIO cleanup completed")
except PermissionError:
    print("Permission denied. Try running with sudo or fix device permissions.")
    print("Run: sudo chmod 644 /dev/input/event11")
except FileNotFoundError:
    print("Device not found. Make sure your controller is connected.")
    print("Check available devices with: ls -la /dev/input/event*")
except Exception as e:
    print(f"Error: {e}")
    stop_motors()
    pwm_a.stop()
    pwm_b.stop()
    GPIO.cleanup()
