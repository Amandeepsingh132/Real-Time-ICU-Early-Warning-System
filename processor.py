import cv2
import easyocr
import numpy as np
import re

# Initialize OCR ONCE
reader = easyocr.Reader(['en'], gpu=False)

ROI_COORDS = {
    "heart_rate": [(438, 57), (496, 54), (497, 123), (443, 122)],
    "spo2": [(443, 127), (496, 126), (496, 192), (445, 188)],
    "resp_rate": [(439, 195), (497, 196), (496, 264), (438, 263)],
    "pulse": [(549, 72), (584, 71), (583, 100), (546, 99)],
    "temperature": [(532, 142), (590, 143), (591, 166), (531, 167)],
    "bp": [(73, 252), (225, 254), (225, 530), (73, 331)]
}

def clean_numeric(text):
    nums = re.findall(r"\d+\.?\d*", text)
    return nums[0] if nums else None

def extract_bp(text):
    match = re.findall(r"(\d+)\s*/\s*(\d+)", text)
    return match[0] if match else (None, None)

def process_video(video_path, sample_rate=1):
    cap = cv2.VideoCapture(video_path)
    fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30

    frame_count = 0
    extracted = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # Sample 1 frame per second
        if frame_count % fps != 0:
            frame_count += 1
            continue

        frame_data = {}

        for name, pts in ROI_COORDS.items():
            pts_array = np.array(pts, dtype=np.int32)
            x, y, w, h = cv2.boundingRect(pts_array)
            roi = frame[y:y+h, x:x+w]

            ocr = reader.readtext(roi)
            text = ocr[0][1] if ocr else ""
            
            if name == "bp":
                sys, dia = extract_bp(text)
                frame_data["bp_sys"] = int(sys) if sys else None
                frame_data["bp_dia"] = int(dia) if dia else None
            else:
                val = clean_numeric(text)
                frame_data[name] = float(val) if val else None

        # YIELD the frame and data immediately for real-time streaming
        yield frame, frame_data
        
        frame_count += 1

    cap.release()
