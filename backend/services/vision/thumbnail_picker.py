import cv2
import os

def pick_best_thumbnail(video_path, output_dir="outputs"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    cap = cv2.VideoCapture(video_path)
    best_score = -1
    best_frame = None
    best_frame_idx = 0
    
    frame_idx = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        # Simple aesthetic score: Laplacian variance (sharpness)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        score = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        if score > best_score:
            best_score = score
            best_frame = frame
            best_frame_idx = frame_idx
            
        frame_idx += 1
        
    cap.release()
    
    if best_frame is not None:
        output_path = os.path.join(output_dir, "thumbnail.jpg")
        cv2.imwrite(output_path, best_frame)
        return {"frame_idx": best_frame_idx, "score": round(best_score, 2), "path": output_path}
    return None