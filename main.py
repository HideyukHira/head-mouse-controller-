import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import sys

# PyAutoGUI settings
pyautogui.FAILSAFE = True  # Safety feature: moves mouse to corners to stop the program
pyautogui.PAUSE = 0        # Remove processing delay for smooth tracking

def main():
    # Initialize MediaPipe Face Mesh
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    # 1. Initialization: Start camera, get screen size
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open camera. Please ensure a USB camera is connected.")
        sys.exit(1)

    screen_w, screen_h = pyautogui.size()
    
    # Read the first frame to get camera resolution
    ret, frame = cap.read()
    if not ret:
        print("Error: Could not read video from camera.")
        sys.exit(1)
    cam_h, cam_w, _ = frame.shape

    # Parameter settings
    alpha = 0.3              # Exponential Moving Average (EMA) coefficient (0.2~0.5 recommended)
    sensitivity = 2.0        # Sensitivity multiplier 
    
    # Initialize mouse cursor position (center of screen)
    p_current_x, p_current_y = screen_w / 2, screen_h / 2
    p_old_x, p_old_y = p_current_x, p_current_y
    
    # Previous nose coordinates
    prev_nose_x, prev_nose_y = None, None

    print("=========================================")
    print("Project 'Antigravity' (v0.1) Startup Complete")
    print("=========================================")
    print("- Press the 'q' key on the camera video window to exit.")
    print("- To trigger an emergency stop, move your mouse to any of the four corners of the screen.")

    # 2. Start loop
    while cap.isOpened():
        success, image = cap.read()
        if not success:
            print("Failed to capture video.")
            break

        # ① Read frame ➡ flip horizontally (mirror effect)
        image = cv2.flip(image, 1)

        # Convert to RGB as required by MediaPipe
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # ② Detect face landmarks using MediaPipe
        results = face_mesh.process(image_rgb)

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # ③ Get coordinates of the "nose tip" (Index 1)
                nose_landmark = face_landmarks.landmark[1]
                
                # Convert normalized coordinates (0.0~1.0) to pixel coordinates
                nose_x = nose_landmark.x * cam_w
                nose_y = nose_landmark.y * cam_h

                # For drawing: Show a green marker on the nose tip
                cv2.circle(image, (int(nose_x), int(nose_y)), 5, (0, 255, 0), -1)

                if prev_nose_x is not None and prev_nose_y is not None:
                    # ④ Compare with previous coordinates and calculate displacement
                    dx = nose_x - prev_nose_x
                    dy = nose_y - prev_nose_y

                    # Adjust sensitivity and scale for displacement
                    # Multiply by ratio of camera and screen resolution to match screen standard
                    move_x = dx * sensitivity * (screen_w / cam_w)
                    move_y = dy * sensitivity * (screen_h / cam_h)

                    # Update current accumulated coordinates (virtual cursor coordinates)
                    p_current_x += move_x
                    p_current_y += move_y

                    # Clamp constraints so it doesn't go off-screen
                    p_current_x = max(0, min(screen_w, p_current_x))
                    p_current_y = max(0, min(screen_h, p_current_y))

                    # ⑤ Apply smoothing (Exponential Moving Average EMA)
                    p_new_x = alpha * p_current_x + (1 - alpha) * p_old_x
                    p_new_y = alpha * p_current_y + (1 - alpha) * p_old_y

                    # ⑥ Move cursor via pyautogui.moveTo()
                    try:
                        # Cast floats to integers before passing
                        pyautogui.moveTo(int(p_new_x), int(p_new_y))
                    except pyautogui.FailSafeException:
                        print("\nFailSafe triggered. Shutting down program.")
                        cap.release()
                        cv2.destroyAllWindows()
                        sys.exit(0)

                    # Update old coordinates for the next frame
                    p_old_x, p_old_y = p_new_x, p_new_y

                # Save current nose coordinates as "previous"
                prev_nose_x, prev_nose_y = nose_x, nose_y

        # Display camera video in a window
        cv2.imshow('Project "Antigravity"', image)

        # ⑦ Exit if 'q' is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Exit command received.")
            break

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
