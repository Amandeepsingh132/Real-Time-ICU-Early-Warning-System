from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import uuid, os
import cv2
import numpy as np
import json
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# --- internal modules ---
import processor
import model
from alert_engine import RiskSmoother, risk_level, rule_based_override
from shap_explain import explain_frame
from drift_detector import DriftDetector
from retrain_trigger import RetrainTrigger
from metrics_store import MetricsStore

app = FastAPI()

# Add CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Groq client for AI recommendations
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# smoother for ML probabilities
smoother = RiskSmoother()

# retrain readiness (human-in-loop)
retrain_trigger = RetrainTrigger()

# metrics store for graphs
metrics_store = MetricsStore(max_points=300)

# drift detector (baseline from training data)
ref_df = pd.read_csv("synthetic_icu_data.csv")
DRIFT_FEATURES = ["heart_rate", "spo2", "resp_rate"]
drift_detector = DriftDetector(ref_df, DRIFT_FEATURES)

# =====================================================
# MAIN ANALYSIS ENDPOINT
# =====================================================

@app.post("/analyze_video")
async def analyze_video(file: UploadFile = File(...)):
    video_id = f"{uuid.uuid4()}.mp4"
    path = f"/tmp/{video_id}"

    # save uploaded video
    with open(path, "wb") as f:
        f.write(await file.read())

    # -------------------------------------------------
    # 1️⃣ OCR → vitals
    # -------------------------------------------------
    vitals = processor.process_video(path)
    df = pd.DataFrame(vitals)
    df["timestamp"] = range(len(df))
    df = df.dropna().reset_index(drop=True)

    if len(df) < 15:
        return {"error": "Not enough valid OCR frames"}

    # -------------------------------------------------
    # 2️⃣ Feature engineering
    # -------------------------------------------------
    df_feat = model.build_features(df.copy())

    # -------------------------------------------------
    # 3️⃣ Window-based data drift
    # -------------------------------------------------
    drift_events = drift_detector.detect(df_feat.tail(50))

    # -------------------------------------------------
    # 4️⃣ ML predictions
    # -------------------------------------------------
    probs = model.predict_risk(df_feat)

    alerts = []
    last_level = "NONE"

    # -------------------------------------------------
    # 5️⃣ Frame-by-frame analysis
    # -------------------------------------------------
    for i, p in enumerate(probs):
        current_frame = df.iloc[i]

        # frame-wise drift score (diagnostic only)
        frame_drift = drift_detector.frame_drift_score(df_feat.iloc[i])

        # -----------------------------
        # 🔴 RULE-BASED SAFETY OVERRIDE
        # -----------------------------
        override_level, reason = rule_based_override(current_frame)

        if override_level:
            alerts.append({
                "frame": int(i),
                "risk_score": 1.0,
                "level": override_level,
                "reason": reason,
                "source": "rule_based",
                "drift_score": frame_drift
            })

            retrain_trigger.update(
                data_drift=bool(drift_events),
                alert=True
            )

            metrics_store.add({
                "ts": int(i),
                "avg_risk": 1.0,
                "alert": True,
                "drift": frame_drift
            })

            last_level = override_level
            continue

        # -----------------------------
        # 🧠 ML-BASED ALERT
        # -----------------------------
        smoothed = smoother.smooth(p)
        level = risk_level(smoothed)

        if level != last_level and level != "NONE":
            explanation = explain_frame(i)

            alerts.append({
                "frame": int(i),
                "risk_score": round(smoothed, 3),
                "level": level,
                "explanation": explanation,
                "source": "ml_model",
                "drift_score": frame_drift
            })

            retrain_trigger.update(
                data_drift=bool(drift_events),
                alert=True
            )

            metrics_store.add({
                "ts": int(i),
                "avg_risk": round(smoothed, 3),
                "alert": True,
                "drift": frame_drift
            })

            last_level = level
        else:
            # even if no alert, log metrics
            metrics_store.add({
                "ts": int(i),
                "avg_risk": round(smoothed, 3),
                "alert": False,
                "drift": frame_drift
            })

    # -------------------------------------------------
    # 6️⃣ Retrain readiness (HUMAN DECIDES)
    # -------------------------------------------------
    retrain_status = retrain_trigger.status()

    return {
        "video_id": video_id,
        "frames_processed": len(df_feat),
        "alerts": alerts,
        "drift": drift_events,
        "retrain_status": {
            "ready": retrain_status["ready"],
            "reasons": retrain_status["reasons"],
            "message": (
                "Model shows degradation. Retraining recommended."
                if retrain_status["ready"]
                else "Model healthy."
            )
        }
    }

# =====================================================
# MONITORING ENDPOINT (FOR GRAPHS)
# =====================================================

@app.get("/monitoring/metrics")
def get_monitoring_metrics():
    return {
        "metrics": metrics_store.get_all()
    }


# =====================================================
# GLOBAL STORAGE FOR STREAMING DATA
# =====================================================

# Store vitals and current frame for real-time sync
vitals_stream_data = []
latest_frame_buffer = None
current_processing_status = {"active": False, "current_frame": 0, "total_frames": 0}

# =====================================================
# VIDEO STREAMING ENDPOINT (WITH BOUNDING BOXES)
# =====================================================

def draw_roi_boxes(frame):
    """Draw ROI bounding boxes on frame for visualization"""
    colors = {
        "heart_rate": (0, 0, 255),      # Red
        "spo2": (0, 255, 0),             # Green
        "resp_rate": (255, 165, 0),      # Orange
        "pulse": (255, 0, 255),          # Magenta
        "temperature": (0, 255, 255),   # Yellow
        "bp": (255, 255, 0)             # Cyan
    }
    
    for name, pts in processor.ROI_COORDS.items():
        pts_array = np.array(pts, dtype=np.int32)
        color = colors.get(name, (255, 255, 255))
        cv2.polylines(frame, [pts_array], True, color, 2)
    return frame


async def generate_video_frames():
    """Generator to stream the LATEST frame being processed by the OCR engine"""
    global latest_frame_buffer, current_processing_status
    
    import asyncio
    
    # Wait for processing to start or first frame to arrive
    wait_count = 0
    while not current_processing_status["active"] and wait_count < 20:
        await asyncio.sleep(0.1)
        wait_count += 1

    while current_processing_status["active"] or latest_frame_buffer is not None:
        if latest_frame_buffer is not None:
            # Encode and yield
            try:
                _, buffer = cv2.imencode('.jpg', latest_frame_buffer)
                frame_bytes = buffer.tobytes()
                yield (
                    b'--frame\r\n'
                    b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n'
                )
            except Exception:
                pass
        
        # Sync with analysis speed (OCR is slow, so 0.1s is plenty fast for the stream)
        await asyncio.sleep(0.1)
        
        if not current_processing_status["active"]:
            # Give a small window to catch the final frames
            await asyncio.sleep(0.5)
            break


@app.get("/stream_video/{video_name}")
async def stream_video(video_name: str):
    """Mirror the current analysis progress visually"""
    return StreamingResponse(
        generate_video_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


# =====================================================
# LIST AVAILABLE VIDEOS
# =====================================================

@app.get("/videos")
async def list_videos():
    """List available videos in backend folder"""
    video_extensions = ['.webm', '.mp4', '.avi', '.mov']
    backend_dir = os.path.dirname(__file__)
    
    videos = []
    for f in os.listdir(backend_dir):
        if any(f.lower().endswith(ext) for ext in video_extensions):
            videos.append(f)
    
    return {"videos": videos}


# =====================================================
# AI RECOMMENDATION ENDPOINT (GROQ)
# =====================================================

def generate_ai_recommendation(analysis_result):
    """Generate AI recommendations based on analysis results using Groq"""
    try:
        # Build context from analysis results
        alerts = analysis_result.get("alerts", [])
        drift = analysis_result.get("drift", [])
        retrain_status = analysis_result.get("retrain_status", {})
        
        # Create summary for AI
        high_alerts = [a for a in alerts if a.get("level") == "HIGH"]
        med_alerts = [a for a in alerts if a.get("level") == "MEDIUM"]
        
        prompt = f"""You are an ICU clinical decision support AI. Based on the following patient monitoring analysis, provide:
1. A brief clinical summary (2-3 sentences)
2. Top 3 recommended actions for the medical team
3. Risk assessment (Low/Medium/High/Critical)
4. Key vital signs to monitor closely
5. Dont add ** in the response
Analysis Results:
- Total frames analyzed: {analysis_result.get('frames_processed', 0)}
- High-risk alerts: {len(high_alerts)}
- Medium-risk alerts: {len(med_alerts)}
- Data drift detected: {len(drift)} features
- Model health: {retrain_status.get('message', 'Unknown')}

Alert details:
{json.dumps(alerts[:5], indent=2) if alerts else 'No alerts'}

Drift details:
{json.dumps(drift, indent=2) if drift else 'No drift detected'}

Provide your response in a structured format suitable for display in a medical dashboard. Be concise but clinically relevant."""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a clinical decision support AI for ICU monitoring. Provide concise, actionable recommendations."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=800
        )
        
        return {
            "recommendation": response.choices[0].message.content,
            "model_used": "llama-3.3-70b-versatile",
            "generated": True
        }
    except Exception as e:
        return {
            "recommendation": f"Unable to generate AI recommendation: {str(e)}",
            "model_used": None,
            "generated": False
        }


@app.post("/analyze_with_ai")
async def analyze_video_with_ai(file: UploadFile = File(...)):
    """Enhanced analysis endpoint that includes AI recommendations"""
    # First, run the standard analysis
    video_id = f"{uuid.uuid4()}.mp4"
    path = f"temp_video.mp4"
    
    # Save uploaded video locally for streaming access too
    with open(path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Reset file pointer and save for streaming
    global vitals_stream_data
    vitals_stream_data = []
    
    # -------------------------------------------------
    # 1️⃣ OCR → vitals
    # -------------------------------------------------
    vitals = processor.process_video(path)
    vitals_stream_data = vitals  # Store for live access
    
    df = pd.DataFrame(vitals)
    df["timestamp"] = range(len(df))
    df = df.dropna().reset_index(drop=True)
    
    if len(df) < 15:
        return {"error": "Not enough valid OCR frames", "ai_recommendation": None}
    
    # -------------------------------------------------
    # 2️⃣ Feature engineering
    # -------------------------------------------------
    df_feat = model.build_features(df.copy())
    
    # -------------------------------------------------
    # 3️⃣ Window-based data drift
    # -------------------------------------------------
    drift_events = drift_detector.detect(df_feat.tail(50))
    
    # -------------------------------------------------
    # 4️⃣ ML predictions
    # -------------------------------------------------
    probs = model.predict_risk(df_feat)
    
    alerts = []
    last_level = "NONE"
    
    # -------------------------------------------------
    # 5️⃣ Frame-by-frame analysis
    # -------------------------------------------------
    for i, p in enumerate(probs):
        current_frame = df.iloc[i]
        frame_drift = drift_detector.frame_drift_score(df_feat.iloc[i])
        
        override_level, reason = rule_based_override(current_frame)
        
        if override_level:
            alerts.append({
                "frame": int(i),
                "risk_score": 1.0,
                "level": override_level,
                "reason": reason,
                "source": "rule_based",
                "drift_score": frame_drift
            })
            retrain_trigger.update(data_drift=bool(drift_events), alert=True)
            metrics_store.add({"ts": int(i), "avg_risk": 1.0, "alert": True, "drift": frame_drift})
            last_level = override_level
            continue
        
        smoothed = smoother.smooth(p)
        level = risk_level(smoothed)
        
        if level != last_level and level != "NONE":
            explanation = explain_frame(i)
            alerts.append({
                "frame": int(i),
                "risk_score": round(smoothed, 3),
                "level": level,
                "explanation": explanation,
                "source": "ml_model",
                "drift_score": frame_drift
            })
            retrain_trigger.update(data_drift=bool(drift_events), alert=True)
            metrics_store.add({"ts": int(i), "avg_risk": round(smoothed, 3), "alert": True, "drift": frame_drift})
            last_level = level
        else:
            metrics_store.add({"ts": int(i), "avg_risk": round(smoothed, 3), "alert": False, "drift": frame_drift})
    
    retrain_status = retrain_trigger.status()
    
    # Build analysis result
    analysis_result = {
        "video_id": video_id,
        "frames_processed": len(df_feat),
        "vitals_data": vitals,
        "alerts": alerts,
        "drift": drift_events,
        "retrain_status": {
            "ready": retrain_status["ready"],
            "reasons": retrain_status["reasons"],
            "message": (
                "Model shows degradation. Retraining recommended."
                if retrain_status["ready"]
                else "Model healthy."
            )
        }
    }
    
    # -------------------------------------------------
    # 7️⃣ Generate AI Recommendation
    # -------------------------------------------------
    ai_recommendation = generate_ai_recommendation(analysis_result)
    analysis_result["ai_recommendation"] = ai_recommendation
    
    return analysis_result


@app.get("/analyze_local/{video_name}")
def analyze_local(video_name: str):
    """Process a video file - Run in a threadpool to avoid blocking the event loop"""
    video_path = os.path.join(os.path.dirname(__file__), video_name)
    
    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail=f"File not found: {video_name}")

    global vitals_stream_data, latest_frame_buffer, current_processing_status
    vitals_stream_data = [] 
    latest_frame_buffer = None
    current_processing_status["active"] = True
    
    all_vitals = []

    try:
        # 1️⃣ OCR → vitals (Iterative process for real-time update)
        for frame, frame_data in processor.process_video(video_path):
            all_vitals.append(frame_data)
            vitals_stream_data = all_vitals # Update global stream
            
            # Draw boxes and update buffer for visual stream
            processed_frame = draw_roi_boxes(frame.copy())
            latest_frame_buffer = processed_frame
            current_processing_status["current_frame"] = len(all_vitals)

        # Analysis continues with the full data set collected
        vitals = all_vitals
        df = pd.DataFrame(vitals)
        if df.empty or len(df) < 1:
             current_processing_status["active"] = False
             latest_frame_buffer = None
             return {"error": "OCR failed to extract any data", "ai_recommendation": None}
             
        df["timestamp"] = range(len(df))
        df = df.dropna().reset_index(drop=True)
        
        # 2️⃣ Feature engineering
        df_feat = model.build_features(df.copy())
        
        # 3️⃣ Drift / ML / Alerts
        drift_events = drift_detector.detect(df_feat.tail(50))
        probs = model.predict_risk(df_feat)
        
        alerts = []
        last_level = "NONE"
        
        for i, p in enumerate(probs):
            current_frame = df.iloc[i]
            frame_drift = drift_detector.frame_drift_score(df_feat.iloc[i])
            override_level, reason = rule_based_override(current_frame)
            
            if override_level:
                alerts.append({
                    "frame": int(i), "risk_score": 1.0, "level": override_level, 
                    "reason": reason, "source": "rule_based", "drift_score": frame_drift
                })
                retrain_trigger.update(data_drift=bool(drift_events), alert=True)
                metrics_store.add({"ts": int(i), "avg_risk": 1.0, "alert": True, "drift": frame_drift})
                last_level = override_level
                continue
            
            smoothed = smoother.smooth(p)
            level = risk_level(smoothed)
            
            if level != last_level and level != "NONE":
                explanation = explain_frame(i)
                alerts.append({
                    "frame": int(i), "risk_score": round(smoothed, 3), "level": level,
                    "explanation": explanation, "source": "ml_model", "drift_score": frame_drift
                })
                retrain_trigger.update(data_drift=bool(drift_events), alert=True)
                metrics_store.add({"ts": int(i), "avg_risk": round(smoothed, 3), "alert": True, "drift": frame_drift})
                last_level = level
            else:
                metrics_store.add({"ts": int(i), "avg_risk": round(smoothed, 3), "alert": False, "drift": frame_drift})
        
        analysis_result = {
            "video_id": video_name, "frames_processed": len(df_feat), "vitals_data": vitals,
            "alerts": alerts, "drift": drift_events,
            "retrain_status": retrain_trigger.status()
        }
        
        # AI Recommendation
        ai_rec = generate_ai_recommendation(analysis_result)
        analysis_result["ai_recommendation"] = ai_rec
        
        current_processing_status["active"] = False
        latest_frame_buffer = None
        return analysis_result

    except Exception as e:
        current_processing_status["active"] = False
        latest_frame_buffer = None
        import traceback
        print(traceback.format_exc())
        return {"error": f"Internal server error: {str(e)}", "ai_recommendation": None}


# =====================================================
# GET STORED VITALS (FOR LIVE DISPLAY)
# =====================================================

@app.get("/vitals")
async def get_vitals():
    """Get stored vitals data from latest processing"""
    return {"vitals": vitals_stream_data}


@app.get("/processing_status")
async def get_processing_status():
    """Get current video processing status"""
    return current_processing_status


# =====================================================
# HEALTH CHECK
# =====================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "ICU Early Warning System"}

