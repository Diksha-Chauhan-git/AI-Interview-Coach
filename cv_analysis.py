"""Basic optional computer-vision signal checks.

This starter version only checks whether a camera frame can be captured.
It does NOT infer confidence, emotions, honesty, personality, or job suitability.
"""
def summarize_camera_capture(frame_count):
    if frame_count <= 0:
        return {"camera_status": "No frame captured", "camera_score": None}
    return {"camera_status": f"Camera available ({frame_count} frames captured)",
            "camera_score": None}
