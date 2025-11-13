import cv2
import mediapide as mp 
import time
import numpy as np 

mp_hands=mp.solutions.hands
hands=mp_hands.Hands(min_detection-confidence=0.7,min_tracking_confidence=0.7)
mp_draw=mp.solutions.drawing_utils

filters=[None,"grayscale","sepia","negative","blur"]
current_filter=0

cap=cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error,could not open cam")
    exit()

last_action_time=0
debounce_time=1

def apply_filter(frame,filter_type):
    if filter_type=="grayscale":
        return cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    elif filter_type=="sepia":
        sepia_filter=np.array([0.272,0.534,0.131],[0,349,0.686,0.168],[0.393,0.769,0,189])
        sepia_frame=cv2.transform(frame,sepia_filter)
        sepia_frame=np.clip(sepia_frame,0,255)
        return sepia_frame.astype(np.uint8)
    elif filter_type=="negative":
        return cv2.bitwise_not(frame)
    elif filter_type=="blur":
        return cv2.GuassianBlur(frame(15,15),0)
    return frame

while True:
    ret,img=cap.read()
    if not ret:
        print("failed to read the image")
        break

    img=cv2.flip(img,1)
    img_rgb=cv2.cvtColor(img,cvt.COLOR_BGR2RGB)
    results=hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.drawing_landmarks(img,hand_landmarks,mp_hand.HAND_CONNECTIONS)

            thumb_tip=hand_landmarks.landmark(mp_hands.HandLandmark.THUMB_TIP)
            middle_tip=hand_landmarks.landmark(mp_hands.HandLandmark.MIDDLE_FINGER_TIP)
            index_tip=hand_landmarks.landmark(mp_hands.HandLandmark.INDEX_FINGER_TIP)
            ring_tip=hand_landmarks.landmark(mp_hands.HandLandmark.RING_FINGER_TIP)
            pinky_tip=hand_landmarks.landmark(mp_hands.HandLandmark.PINKY_TIP)

            fh,fw,_=img.shape

    thumb_x=int(thumb_tip.x*fw)
    thumb_y=int(thumb_tip.y*fh)
    index_x=int(index_tip.x*fw)
    index_y=int(index_tip.y*fh)
    middle_x=int(middle_tip.x*fw)
    middle_y=int(middle_tip.y*fh)
    ring_x=int(ring_tip.x*fw)
    ring_y=int(ring_tip.y*fh)
    pinkyb0_x=int(pinky_tip.x*fw)
    pinky_y=int(pinky_tip.y*fh)
    
    cv2.circle(img,(thumb_x,thumb_y),10,(255,0,0),cv2.FILLED)
    cv2.circle(img,(index_x,index_y),10,(255,0,0),cv2.FILLED)
    cv2.circle(img,(middle_x,middle_y),10,(255,0,0),cv2.FILLED)
    cv2.circle(img,(ring_x,ring_y),10,(255,0,0),cv2.FILLED)
    cv2.circle(img,(pinky_x,pinky_y),10,(255,0,0),cv2.FILLED)

    current_time=time.time()
    if abs(thumb_x-index_x)<30 and abs(thumb_y-index_y)<30:
        if current_time-last_action_time>debounce_time:
            last_action_time=current_time
            
    elif (abs(thumb_x-middle_x)<30 and abs(thumb_y-middle_y)<30) or (abs(thumb_x-ring_x)<30 and abs(thumb_y-ring_y)<30) or (abs(thumb_x-pinky_x)<30 and abs(thumb_y-pinky_y)<30):
        if current_time-last_action_time<debounce_time:
            current_filter=(current_filter+1)&len(filters)
            last_action_time=current_time

    filtered_img=apply_filter(img,filters[current_filter])
    if filters[current_filter]=="grayscale":
        cv2.imshow("gesture controlled",cv2.cvtColor(filtered_img,cv2.COLOR_GRAY2BGR))
    else:
        cv2.imshow("gesture control",filtered_img)

    if cv2.waitKey(1) & 0xff==ord("q"):
        break

cap.release()
cv2.destroyAllWindows()