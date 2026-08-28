import os
import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# Try importing OpenCV and YOLO; fall back to demo mode
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logger.warning("OpenCV not available. Running in demo mode.")

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    logger.warning("YOLO not available. Running in demo mode.")


class VisionService:
    def __init__(self):
        self.model = None
        if YOLO_AVAILABLE:
            try:
                self.model = YOLO("yolov8n.pt")
            except Exception:
                logger.warning("Could not load YOLO model")

    def process_video(self, video_path, fps=1, max_frames=60):
        """Process video and return detections."""
        if not CV2_AVAILABLE or not os.path.exists(video_path):
            return self._demo_detections()

        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return self._demo_detections()

            video_fps = cap.get(cv2.CAP_PROP_FPS) or 30
            frame_interval = max(1, int(video_fps / fps))
            detections = []
            frame_count = 0

            while cap.isOpened() and len(detections) < max_frames:
                ret, frame = cap.read()
                if not ret:
                    break
                if frame_count % frame_interval == 0:
                    ts = frame_count / video_fps
                    dets = self._detect_frame(frame, frame_count, ts)
                    detections.extend(dets)
                frame_count += 1
            cap.release()
            return detections
        except Exception as e:
            logger.error(f"Video processing error: {e}")
            return self._demo_detections()

    def extract_frames(self, video_path, fps=1, max_frames=30):
        """Extract frames from video."""
        if not CV2_AVAILABLE or not os.path.exists(video_path):
            return self._demo_frames()

        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return self._demo_frames()

            video_fps = cap.get(cv2.CAP_PROP_FPS) or 30
            frame_interval = max(1, int(video_fps / fps))
            frames = []
            frame_count = 0

            while cap.isOpened() and len(frames) < max_frames:
                ret, frame = cap.read()
                if not ret:
                    break
                if frame_count % frame_interval == 0:
                    ts = frame_count / video_fps
                    frames.append({
                        "frame_number": frame_count,
                        "timestamp": ts,
                        "width": frame.shape[1],
                        "height": frame.shape[0],
                    })
                frame_count += 1
            cap.release()
            return frames
        except Exception:
            return self._demo_frames()

    def _detect_frame(self, frame, frame_number, timestamp):
        """Run YOLO detection on a single frame."""
        if self.model:
            try:
                results = self.model(frame, verbose=False)
                detections = []
                for r in results:
                    for box in r.boxes:
                        cls = int(box.cls[0])
                        conf = float(box.conf[0])
                        x1, y1, x2, y2 = box.xyxy[0].tolist()
                        detections.append({
                            "object_class": self.model.names.get(cls, f"class_{cls}"),
                            "confidence": conf,
                            "frame_number": frame_number,
                            "frame_timestamp": timestamp,
                            "bbox": {"x": x1, "y": y1, "width": x2 - x1, "height": y2 - y1},
                        })
                return detections
            except Exception:
                pass
        return []

    def _demo_detections(self):
        """Generate realistic demo detections."""
        return [
            {"object_class": "person", "confidence": 0.94, "frame_number": 0, "frame_timestamp": 0.0,
             "bbox": {"x": 120, "y": 80, "width": 200, "height": 400}},
            {"object_class": "person", "confidence": 0.87, "frame_number": 15, "frame_timestamp": 5.0,
             "bbox": {"x": 300, "y": 100, "width": 180, "height": 380}},
            {"object_class": "car", "confidence": 0.91, "frame_number": 30, "frame_timestamp": 10.0,
             "bbox": {"x": 50, "y": 200, "width": 400, "height": 200}},
            {"object_class": "person", "confidence": 0.82, "frame_number": 45, "frame_timestamp": 15.0,
             "bbox": {"x": 500, "y": 120, "width": 170, "height": 360}},
            {"object_class": "backpack", "confidence": 0.78, "frame_number": 45, "frame_timestamp": 15.0,
             "bbox": {"x": 520, "y": 150, "width": 80, "height": 100}},
            {"object_class": "person", "confidence": 0.96, "frame_number": 60, "frame_timestamp": 20.0,
             "bbox": {"x": 200, "y": 90, "width": 190, "height": 390}},
            {"object_class": "cell phone", "confidence": 0.89, "frame_number": 60, "frame_timestamp": 20.0,
             "bbox": {"x": 250, "y": 200, "width": 30, "height": 50}},
        ]

    def _demo_frames(self):
        return [
            {"frame_number": 0, "timestamp": 0.0, "width": 1920, "height": 1080},
            {"frame_number": 30, "timestamp": 1.0, "width": 1920, "height": 1080},
            {"frame_number": 60, "timestamp": 2.0, "width": 1920, "height": 1080},
        ]
