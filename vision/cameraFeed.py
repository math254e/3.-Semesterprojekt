import cv2 as cv
import numpy as np


# Initialize the QR detector 
detector = cv.QRCodeDetector()

# load in the image
img =  cv.imread('input.jpg')

# find the qr codes in the image
retval, decoded_info, points, straight_qrcode = detector.detectAndDecodeMulti(img)

if retval:
    # how many qr codes found
    qrCodes = len(points)
    print(f"Detected {qrCodes} QR codes.")

    Cornors = []
    obsticals = []

    for i, text in enumerate(decoded_info):
        if not text: 
            continue  # Skip unreadable QR scans

        
        
        
        
        
        
        
        
        qr_corners = points[i]
        center_x = int(np.mean(qr_corners[:, 0]))
        center_y = int(np.mean(qr_corners[:, 1]))
        center_pt = (center_x, center_y)

else: 
    print("No QR codes detected in the image.")


