from evdev import InputDevice, categorize, ecodes
import time

# Your DualSense controller is at event11
gamepad = InputDevice('/dev/input/event16')

print(f"Connected to: {gamepad.name}")
print(f"Device path: {gamepad.path}")
print("Continuous state monitoring... (Ctrl+C to stop)")
print()

# State tracking variables
button_states = {}  # Track all button states
dpad_x = 0  # -1=left, 0=center, 1=right
dpad_y = 0  # -1=up, 0=center, 1=down

last_print_time = time.time()
PRINT_INTERVAL = 0.0  # Print state every 1 second

try:
    while True:
        try:
            events = gamepad.read()  # Returns list of events since last read
            for event in events:
                if event.type == ecodes.EV_KEY:  # Button press/release
                    button_name = ecodes.KEY[event.code] if event.code in ecodes.KEY else f"Unknown({event.code})"
                    button_states[button_name] = bool(event.value)  # True=pressed, False=released
                    
                elif event.type == ecodes.EV_ABS:  # D-pad only
                    if event.code == ecodes.ABS_HAT0X:
                        dpad_x = event.value  # -1, 0, or 1
                    elif event.code == ecodes.ABS_HAT0Y:
                        dpad_y = event.value  # -1, 0, or 1
                        
        except BlockingIOError:
            # No events available right now
            pass
        
        # Print current state every second
        current_time = time.time()
        if current_time - last_print_time >= PRINT_INTERVAL:
            print(f"\n--- Current State (Time: {current_time:.1f}) ---")
            
            # Print pressed buttons
            pressed_buttons = [name for name, pressed in button_states.items() if pressed]
            if pressed_buttons:
                print(f"Pressed buttons: {', '.join(pressed_buttons)}")
            else:
                print("No buttons pressed")
            
            # Print D-pad state
            dpad_state = []
            if dpad_y == -1:
                dpad_state.append("UP")
            elif dpad_y == 1:
                dpad_state.append("DOWN")
            
            if dpad_x == -1:
                dpad_state.append("LEFT")
            elif dpad_x == 1:
                dpad_state.append("RIGHT")
            
            if dpad_state:
                print(f"D-pad: {' + '.join(dpad_state)}")
            else:
                print("D-pad: CENTER")
            
            last_print_time = current_time
        
        # Small delay to prevent busy waiting
        time.sleep(0.01)

except KeyboardInterrupt:
    print("\nStopping...")
except PermissionError:
    print("Permission denied. Try running with sudo or fix device permissions.")
    print("Run: sudo chmod 644 /dev/input/event11")
except FileNotFoundError:
    print("Device not found. Make sure your controller is connected.")
    print("Check available devices with: ls -la /dev/input/event*")
