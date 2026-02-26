# Project "Antigravity" 

A Python program for hands-free mouse cursor control by tracking human head movements through a standard USB camera.

## Features
- Real-time face landmark tracking (targeting the nose tip) using MediaPipe.
- The OS mouse cursor moves dynamically corresponding to the user's head movement.
- Built-in Exponential Moving Average (EMA) smoothing to prevent cursor jitter.
- Integrated safety feature (FailSafe) which lets you force-quit the program simply by moving your cursor to any screen corner.

## Requirements
- Recommended Python 3.9+
- A connected USB (Web) camera

## Installation & Usage

### Windows (Easy Run)
1. Download this repository (ZIP or `git clone`).
2. Double-click `run.bat` located inside the folder.
3. Required libraries will automatically install and launch the system.

### Manual Installation & Execution
Open your Command Prompt or Terminal and run the following sequentially:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the program
python main.py
```

## How to Control
1. When launched, a window displaying your camera feed will appear.
2. Keep your face within the frame and move your head. The cursor will follow your direction.
3. **To Exit/Stop**:
   - While the video window is focused, press the `q` key on your keyboard.
   - Alternatively, physically move your mouse cursor to any extreme corner of your display to trigger an emergency stop (FailSafe).

## Libraries Used
- opencv-python: Video capture and UI rendering 
- mediapipe (v0.10.14): Head point geometry & tracking
- pyautogui: Operating system level mouse commands
- numpy: Mathematical matrix & coordinate calculation

## Upcoming Features (TODO)
- Implementing "Clicks" through prolonged blinking or mouth opening.
- Enhancing cursor locking/micro-jitter cancellation during completely stationary states.

---
*Created by [Your Name / Organization]*
