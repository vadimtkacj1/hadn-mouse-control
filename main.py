import cv2
import numpy as np
import mediapipe as mp
import time
import autopy
import math

##########################
wCam, hCam = 640, 480
frameR = 100  # Frame Reduction
smoothening = 20
#########################

class HandDetector:
    def __init__(self, mode=False, maxHands=1, detectionCon=0.8, trackCon=0.5):
        self.mode = mode
        self.maxHands = maxHands
        self.detectionCon = detectionCon
        self.trackCon = trackCon
        
        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.maxHands,
            min_detection_confidence=self.detectionCon,
            min_tracking_confidence=self.trackCon
        )
        self.mpDraw = mp.solutions.drawing_utils
        self.tipIds = [4, 8, 12, 16, 20]
    
    def findHands(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(imgRGB)
        
        if self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
                if draw:
                    self.mpDraw.draw_landmarks(img, handLms, self.mpHands.HAND_CONNECTIONS)
        return img
    
    def findPosition(self, img, handNo=0, draw=True):
        self.lmList = []
        if self.results.multi_hand_landmarks:
            myHand = self.results.multi_hand_landmarks[handNo]
            for id, lm in enumerate(myHand.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                self.lmList.append([id, cx, cy])
                if draw and id in self.tipIds:
                    cv2.circle(img, (cx, cy), 8, (255, 0, 255), cv2.FILLED)
        return self.lmList
    
    def fingersUp(self):
        fingers = []
        
        if len(self.lmList) == 0:
            return fingers
            
        # Thumb (right hand)
        if self.lmList[self.tipIds[0]][1] > self.lmList[self.tipIds[0] - 1][1]:
            fingers.append(1)
        else:
            fingers.append(0)
        
        # 4 Fingers
        for id in range(1, 5):
            if self.lmList[self.tipIds[id]][2] < self.lmList[self.tipIds[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)
        return fingers
    
    def findDistance(self, p1, p2, img, draw=True):
        if len(self.lmList) < max(p1, p2) + 1:
            return 0, img, [0, 0, 0, 0, 0, 0]
            
        x1, y1 = self.lmList[p1][1], self.lmList[p1][2]
        x2, y2 = self.lmList[p2][1], self.lmList[p2][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        
        if draw:
            cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
            cv2.circle(img, (x1, y1), 12, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (x2, y2), 12, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (cx, cy), 10, (0, 255, 0), cv2.FILLED)
        
        length = math.hypot(x2 - x1, y2 - y1)
        return length, img, [x1, y1, x2, y2, cx, cy]

pTime = 0
plocX, plocY = 0, 0
clocX, clocY = 0, 0

cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
detector = HandDetector(maxHands=1, detectionCon=0.7)
wScr, hScr = autopy.screen.size()
print(f"Screen size: {wScr}x{hScr}")

# Mouse movement boundaries
min_x, max_x = 0, wScr
min_y, max_y = 0, hScr

while True:
    # 1. Find hand Landmarks
    success, img = cap.read()
    if not success:
        continue
    
    img = cv2.flip(img, 1)  # Mirror image
    img = detector.findHands(img)
    lmList = detector.findPosition(img, draw=True)
    
    fingers = []
    if len(lmList) != 0:
        fingers = detector.fingersUp()
    
    cv2.rectangle(img, (frameR, frameR), (wCam - frameR, hCam - frameR),
                  (255, 0, 255), 2)
    
    # 4. Only Index Finger : Moving Mode
    if len(fingers) >= 3 and fingers[1] == 1 and fingers[2] == 0:
        if len(lmList) > 8:
            x1, y1 = lmList[8][1], lmList[8][2]  # Index finger tip
            
            # Convert Coordinates (direct mapping - where finger points, mouse goes)
            x3 = np.interp(x1, (frameR, wCam - frameR), (0, wScr))
            y3 = np.interp(y1, (frameR, hCam - frameR), (0, hScr))
            
            # Smoothen Values
            clocX = plocX + (x3 - plocX) / smoothening
            clocY = plocY + (y3 - plocY) / smoothening
            
            # Ensure within screen bounds
            clocX = max(min_x, min(max_x, clocX))
            clocY = max(min_y, min(max_y, clocY))
            
            # Move Mouse (direct mapping)
            try:
                autopy.mouse.move(clocX, clocY)
                cv2.circle(img, (x1, y1), 15, (0, 255, 255), cv2.FILLED)
                plocX, plocY = clocX, clocY
            except Exception as e:
                print(f"Mouse move error: {e}")
    
    # 8. Both Index and middle fingers are up : Clicking Mode
    if len(fingers) >= 3 and fingers[1] == 1 and fingers[2] == 1:
        length, img, lineInfo = detector.findDistance(8, 12, img)
        
        # Click mouse if distance short
        if length < 40:
            cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0, 255, 0), cv2.FILLED)
            try:
                autopy.mouse.click()
                time.sleep(0.2)  # Prevent multiple clicks
            except Exception as e:
                print(f"Mouse click error: {e}")
    
    # Right click with thumb and index
    if len(fingers) >= 3 and fingers[0] == 1 and fingers[1] == 1 and fingers[2] == 0:
        length, img, lineInfo = detector.findDistance(4, 8, img)
        if length < 30:
            try:
                autopy.mouse.click(autopy.mouse.RIGHT_BUTTON)
                time.sleep(0.3)
            except:
                pass
    
    # Frame Rate
    cTime = time.time()
    fps = 1 / (cTime - pTime) if (cTime - pTime) > 0 else 0
    pTime = cTime
    
    # Display info in English
    cv2.putText(img, f"FPS: {int(fps)}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
    cv2.putText(img, "Index finger: Move mouse", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
    cv2.putText(img, "Index+Middle: Left click", (20, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
    cv2.putText(img, "Thumb+Index: Right click", (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
    cv2.putText(img, "ESC: Exit", (20, 145), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1)
    
    # Show current finger state
    if fingers:
        finger_text = f"Fingers: {fingers}"
        cv2.putText(img, finger_text, (20, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
    
    # Display
    cv2.imshow("Hand Mouse Control", img)
    key = cv2.waitKey(1)
    if key == 27:  # ESC key
        break
    elif key == ord('r'):  # Reset mouse position
        plocX, plocY = wScr/2, hScr/2

cap.release()
cv2.destroyAllWindows()