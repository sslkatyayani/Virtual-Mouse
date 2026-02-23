import cv2
import mediapipe as mp
import pyautogui
import math
import time
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbcontrol

pyautogui.FAILSAFE = False

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils


# ---------------- CONTROLLER ---------------- #

class Controller:

    dragging = False
    last_click_time = 0
    prev_x, prev_y = 0, 0

    @staticmethod
    def move_mouse(lm):
        sx, sy = pyautogui.size()
        x = int(lm[9].x * sx)
        y = int(lm[9].y * sy)

        # smoothing
        x = Controller.prev_x + (x - Controller.prev_x) * 0.3
        y = Controller.prev_y + (y - Controller.prev_y) * 0.3
        Controller.prev_x, Controller.prev_y = x, y

        pyautogui.moveTo(x, y)

    @staticmethod
    def left_click():
        now = time.time()
        if now - Controller.last_click_time < 0.4:
            pyautogui.doubleClick()
        else:
            pyautogui.click()
        Controller.last_click_time = now

    @staticmethod
    def right_click():
        pyautogui.click(button='right')

    @staticmethod
    def drag(gesture):
        if gesture == "FIST" and not Controller.dragging:
            pyautogui.mouseDown()
            Controller.dragging = True
        elif gesture != "FIST" and Controller.dragging:
            pyautogui.mouseUp()
            Controller.dragging = False

    @staticmethod
    def scroll(amount):
        pyautogui.scroll(int(amount))

    @staticmethod
    def change_volume(delta):
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        current = volume.GetMasterVolumeLevelScalar()
        current = min(1.0, max(0.0, current + delta))
        volume.SetMasterVolumeLevelScalar(current, None)

    @staticmethod
    def change_brightness(delta):
        current = sbcontrol.get_brightness(display=0)[0] / 100
        current = min(1.0, max(0.0, current + delta))
        sbcontrol.set_brightness(int(current * 100))

    @staticmethod
    def screenshot():
        pyautogui.screenshot("screenshot.png")


# ---------------- GESTURE DETECTION ---------------- #

def fingers_up(lm):
    fingers = []

    # thumb
    fingers.append(1 if lm[4].x < lm[3].x else 0)

    # other fingers
    tips = [8, 12, 16, 20]
    for tip in tips:
        fingers.append(1 if lm[tip].y < lm[tip - 2].y else 0)

    return fingers


def pinch_distance(lm):
    return math.sqrt(
        (lm[4].x - lm[8].x) ** 2 +
        (lm[4].y - lm[8].y) ** 2
    )


# ---------------- MAIN ---------------- #

def main():

    cap = cv2.VideoCapture(0)
    prev_time = 0

    with mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    ) as hands:

        while True:

            success, frame = cap.read()
            if not success:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            gesture = None

            if results.multi_hand_landmarks:
                lm = results.multi_hand_landmarks[0].landmark
                mp_draw.draw_landmarks(frame, results.multi_hand_landmarks[0], mp_hands.HAND_CONNECTIONS)

                fingers = fingers_up(lm)
                total = sum(fingers)

                Controller.move_mouse(lm)

                # Detect gestures
                if total == 0:
                    gesture = "FIST"

                elif fingers[1] == 1 and total == 1:
                    gesture = "INDEX"
                    Controller.left_click()

                elif fingers[2] == 1 and total == 1:
                    gesture = "MIDDLE"
                    Controller.right_click()

                elif total == 2 and fingers[1] == 1 and fingers[2] == 1:
                    gesture = "V_SIGN"
                    Controller.scroll(100 if lm[9].y < 0.5 else -100)

                elif total == 5:
                    gesture = "OPEN"
                    Controller.screenshot()

                # Drag control
                Controller.drag(gesture)

                # Pinch control
                dist = pinch_distance(lm)

                if dist < 0.03:
                    Controller.change_volume(0.02)

                elif 0.03 < dist < 0.06:
                    Controller.change_brightness(0.02)

            # FPS counter
            current_time = time.time()
            fps = 1 / (current_time - prev_time) if prev_time != 0 else 0
            prev_time = current_time

            cv2.putText(frame, f"FPS: {int(fps)}", (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.imshow("Advanced Gesture Controller", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
