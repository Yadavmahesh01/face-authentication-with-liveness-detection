# test_image.py

import cv2

path = r"C:\Users\mahesh yadav\OneDrive\Desktop\face_auth_system\storage\models\anti_spoof_models\silent_face_anti_spoofing\images\sample\image_T1_result.jpg"

img = cv2.imread(path)

print(img)
print(type(img))