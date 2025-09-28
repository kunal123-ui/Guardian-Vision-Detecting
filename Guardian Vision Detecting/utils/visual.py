import cv2

def draw_detections(frame, detections):
    out = frame.copy()
    for d in detections:
        x1,y1,x2,y2 = d['bbox']
        label = f"{d['label']} {d['confidence']:.2f}"
        cv2.rectangle(out, (x1,y1), (x2,y2), (0,255,0), 2)
        cv2.putText(out, label, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
    return out
