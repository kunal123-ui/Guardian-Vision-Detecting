import time
import cv2
import torch
import numpy as np
from utils.db import DetectionDB
from utils.alert import play_alert
from utils.visual import draw_detections

MODEL_NAME = "yolov5s"  # change to yolov5m/yolov5l if you want larger models

def load_model():
    # Loads yolov5 from torch.hub (will download on first run)
    model = torch.hub.load('ultralytics/yolov5', MODEL_NAME, pretrained=True)
    model.conf = 0.4  # confidence threshold
    return model

def main():
    print("[INFO] Loading model...")
    model = load_model()
    print("[INFO] Model loaded.")

    cap = cv2.VideoCapture(0)  # default webcam; change to video file path or RTSP URL
    if not cap.isOpened():
        print("[ERROR] Cannot open camera.")
        return

    db = DetectionDB("database/detections.db")
    db.create_table()

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("[INFO] End of stream or can't read frame.")
                break

            # YOLOv5 expects RGB
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = model(img, size=640)  # inference

            # results.xyxy[0] contains boxes with (x1,y1,x2,y2,conf,cls)
            detections = []
            for *box, conf, cls in results.xyxy[0].tolist():
                x1, y1, x2, y2 = map(int, box)
                label = model.names[int(cls)]
                detections.append({
                    "label": label,
                    "confidence": float(conf),
                    "bbox": (x1, y1, x2, y2)
                })

            # Log detections and play alerts for weapons / phone
            critical_labels = ["knife", "gun", "cell phone", "phone", "handgun"]  # sample
            for d in detections:
                x1,y1,x2,y2 = d['bbox']
                db.insert_detection(d['label'], d['confidence'], x1, y1, x2, y2)
                if any(k.lower() in d['label'].lower() for k in critical_labels):
                    play_alert("critical")
                elif d['label'].lower() in ["person"] and d['confidence'] > 0.75:
                    # example: high-confidence person may be noteworthy
                    play_alert("note")

            # Visualize
            out_frame = draw_detections(frame, detections)
            cv2.imshow('Guardian Vision - Live', out_frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("[INFO] Quit signal received.")
                break

    except KeyboardInterrupt:
        print("[INFO] Interrupted by user.")

    cap.release()
    cv2.destroyAllWindows()
    db.close()
    print("[INFO] Exiting.")

if __name__ == '__main__':
    main()
