# Hand Gesture Mouse Control

A real-time hand tracking application that allows you to control your computer mouse using hand gestures captured through your webcam. Built with OpenCV, MediaPipe, and AutoPy.

## Features

- **Mouse Movement**: Control cursor movement using your index finger
- **Left Click**: Perform left clicks by bringing index and middle fingers together
- **Right Click**: Perform right clicks by bringing thumb and index finger together
- **Real-time Processing**: Smooth mouse movement with customizable smoothening
- **Visual Feedback**: See hand landmarks and gesture recognition in real-time
- **FPS Display**: Monitor application performance

## Requirements

### Dependencies

```bash
pip install opencv-python
pip install mediapipe
pip install autopy
pip install numpy
```

### System Requirements

- Python 3.7+
- Webcam/Camera
- Windows, macOS, or Linux
- Sufficient lighting for hand detection

## Installation

1. Clone or download the project files
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python hand_mouse_control.py
   ```

## Usage

### Gestures

| Gesture | Action | Description |
|---------|--------|-------------|
| **Index Finger Only** | Mouse Movement | Point with your index finger to move the cursor |
| **Index + Middle Finger** | Left Click | Raise both fingers and bring them close together |
| **Thumb + Index Finger** | Right Click | Bring thumb and index finger close together |

### Controls

- **ESC**: Exit the application
- **R**: Reset mouse position to center of screen

### Setup

1. Launch the application
2. Position your hand within the purple rectangle frame
3. Ensure good lighting for optimal hand detection
4. Start using gestures to control your mouse

## Configuration

You can modify these parameters at the top of the script:

```python
wCam, hCam = 640, 480      # Camera resolution
frameR = 100               # Frame reduction (detection area)
smoothening = 20           # Mouse movement smoothening (higher = smoother)
```

### Hand Detection Settings

```python
maxHands = 1               # Maximum number of hands to detect
detectionCon = 0.7         # Detection confidence threshold
trackCon = 0.5            # Tracking confidence threshold
```

## How It Works

1. **Hand Detection**: Uses MediaPipe to detect and track hand landmarks
2. **Gesture Recognition**: Analyzes finger positions to determine gestures
3. **Coordinate Mapping**: Maps hand position to screen coordinates
4. **Mouse Control**: Uses AutoPy to move cursor and perform clicks
5. **Smoothening**: Applies smoothening algorithm for natural mouse movement

## Features Details

### Mouse Movement
- Uses index finger tip position for cursor control
- Direct mapping: where you point, the cursor goes
- Smoothening applied to prevent jittery movement
- Bounded to screen dimensions

### Click Detection
- **Left Click**: Distance between index and middle finger tips < 40 pixels
- **Right Click**: Distance between thumb and index finger tips < 30 pixels
- Click delay prevents multiple rapid clicks

### Visual Interface
- Real-time FPS counter
- Hand landmark visualization
- Gesture instruction display
- Current finger state indicator
- Detection frame boundary

## Troubleshooting

### Common Issues

**Hand not detected:**
- Ensure good lighting
- Keep hand within the purple frame
- Check camera permissions

**Mouse movement too fast/slow:**
- Adjust the `smoothening` parameter
- Modify `frameR` for detection area size

**Clicks not registering:**
- Adjust distance thresholds in click detection
- Ensure fingers are clearly separated when not clicking

**Performance issues:**
- Close other camera applications
- Reduce camera resolution
- Check CPU usage

## Customization

### Adding New Gestures

To add new gestures, modify the finger detection logic:

```python
# Example: Peace sign detection
if fingers == [0, 1, 1, 0, 0]:  # Index and middle up
    # Custom action here
    pass
```

### Adjusting Sensitivity

```python
# Mouse movement sensitivity
smoothening = 15  # Lower = more sensitive

# Click sensitivity
click_threshold = 35  # Adjust click detection distance
```

## Technical Details

- **Hand Tracking**: MediaPipe Hands solution
- **Computer Vision**: OpenCV for image processing
- **Mouse Control**: AutoPy for system mouse control
- **Coordinate Mapping**: NumPy interpolation for smooth mapping

## Limitations

- Works best with single hand
- Requires good lighting conditions
- May have latency on slower systems
- AutoPy compatibility varies by system

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

This project is open source and available under the [MIT License](LICENSE).

## Acknowledgments

- MediaPipe team for hand tracking technology
- OpenCV community for computer vision tools
- AutoPy developers for mouse control functionality