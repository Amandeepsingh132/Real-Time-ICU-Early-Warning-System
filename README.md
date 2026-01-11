# ICU Early Warning System
![2026-01-1118-11-45online-video-cutter com-ezgif com-video-to-gif-converter](https://github.com/user-attachments/assets/8086844b-79aa-4c95-b4a9-aa5a05591ed6)


An AI-powered ICU monitoring system that analyzes patient vital signs from video feeds using OCR and computer vision, machine learning risk prediction, and real-time alerting to provide early warnings for critical conditions.

## Project Overview

This system processes video recordings of ICU patient monitors to extract vital signs data through optical character recognition (OCR) computer vision. It then applies machine learning models to predict patient risk levels, generates intelligent alerts, detects data drift, and provides AI-powered clinical recommendations using Groq's language models.

The system consists of:
- **Backend**: FastAPI-based REST API for video processing, ML inference, and data management
- **Frontend**: React-based dashboard for visualization and monitoring

## Features

### Core Functionality
- **Video Analysis**: Processes uploaded or local video files of ICU monitors
- **OCR Extraction**: Extracts vital signs (heart rate, SpO2, respiratory rate, temperature, blood pressure, pulse) using EasyOCR
- **Risk Prediction**: Machine learning model predicts patient deterioration risk
- **Real-time Alerts**: Generates alerts based on risk thresholds and rule-based overrides
- **Data Drift Detection**: Monitors for changes in data distribution that may affect model performance
- **AI Recommendations**: Provides clinical decision support using Groq AI
- **Live Streaming**: Real-time video streaming with ROI visualization during processing

### Advanced Features
- **Risk Smoothing**: Temporal smoothing of predictions to reduce false positives
- **Retraining Triggers**: Automated detection of model degradation requiring retraining
- **Metrics Monitoring**: Stores and provides access to system performance metrics
- **CORS Support**: Cross-origin resource sharing for frontend integration

## Architecture

### Backend (FastAPI)
- `main.py`: Main FastAPI application with endpoints for analysis, streaming, and monitoring
- `processor.py`: OCR processing engine with ROI-based text extraction
- `model.py`: Machine learning pipeline for feature engineering and risk prediction
- `alert_engine.py`: Alert generation with smoothing and rule-based overrides
- `drift_detector.py`: Statistical drift detection using reference data
- `retrain_trigger.py`: Model health monitoring and retraining recommendations
- `metrics_store.py`: Time-series data storage for monitoring dashboards
- `shap_explain.py`: Model explainability using SHAP values

### Frontend (React/Vite)
- Dashboard for uploading videos and viewing analysis results
- Real-time vitals display and alert panels
- Video streaming with bounding box overlays
- AI recommendation display
- Monitoring metrics visualization

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- Groq API key (for AI recommendations)

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install Python dependencies:
   ```bash
   pip install fastapi uvicorn python-multipart opencv-python easyocr pandas scikit-learn joblib shap alibi-detect python-dotenv groq
   ```

3. Set up environment variables:
   Create a `.env` file with:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. Ensure model file is present:
   - `icu_risk_model.joblib` (trained ML model)
   - `synthetic_icu_data.csv` (reference data for drift detection)

### Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install Node dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

### Running the Application
1. Start the backend server:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

2. The backend will be available at `http://localhost:8000`
3. The frontend will be available at `http://localhost:5173` (default Vite port)

## Usage

### Video Analysis
1. Upload a video file through the frontend or use the `/analyze_video` endpoint
2. The system will:
   - Extract vitals data frame-by-frame using OCR
   - Apply feature engineering (rolling statistics)
   - Run ML risk predictions
   - Generate alerts based on thresholds and rules
   - Detect data drift
   - Provide AI clinical recommendations

### Real-time Monitoring
- Use `/stream_video/{video_name}` for live video streaming during processing
- Access `/vitals` for current extracted vitals data
- Monitor system health via `/health` and `/monitoring/metrics`

### API Usage
See API Endpoints section below for detailed usage examples.

## API Endpoints

### Core Analysis
- `POST /analyze_video`: Upload and analyze a video file
- `POST /analyze_with_ai`: Enhanced analysis with AI recommendations
- `GET /analyze_local/{video_name}`: Analyze a local video file

### Streaming & Monitoring
- `GET /stream_video/{video_name}`: Stream processed video with ROIs
- `GET /vitals`: Get current extracted vitals data
- `GET /processing_status`: Get current processing status
- `GET /videos`: List available video files

### System Monitoring
- `GET /health`: Health check endpoint
- `GET /monitoring/metrics`: Get system metrics for dashboard

### Request/Response Examples

#### Analyze Video
```bash
curl -X POST "http://localhost:8000/analyze_video" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@video.mp4"
```

Response:
```json
{
  "video_id": "uuid.mp4",
  "frames_processed": 150,
  "alerts": [
    {
      "frame": 45,
      "risk_score": 0.85,
      "level": "HIGH",
      "reason": "Severe tachycardia (HR ≥ 140)",
      "source": "rule_based",
      "drift_score": 0.12
    }
  ],
  "drift": ["heart_rate"],
  "retrain_status": {
    "ready": false,
    "reasons": [],
    "message": "Model healthy."
  }
}
```

#### AI Analysis
```bash
curl -X POST "http://localhost:8000/analyze_with_ai" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@video.mp4"
```

Response includes additional `ai_recommendation` field with clinical insights.

## Configuration

### OCR Regions of Interest (ROI)
Defined in `processor.py`:
- Heart Rate: Top-left region
- SpO2: Middle-left region
- Respiratory Rate: Bottom-left region
- Pulse: Top-right region
- Temperature: Middle-right region
- Blood Pressure: Large bottom region

### Risk Thresholds
Configured in `alert_engine.py`:
- LOW: 0.45
- MEDIUM: 0.65
- HIGH: 0.80

### Model Parameters
- Window size: 10 frames for feature engineering
- Smoothing window: 5 predictions
- Drift detection: Based on last 50 frames

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and test thoroughly
4. Commit your changes: `git commit -am 'Add feature'`
5. Push to the branch: `git push origin feature-name`
6. Submit a pull request

### Development Guidelines
- Follow PEP 8 for Python code
- Use TypeScript for frontend components
- Add tests for new features
- Update documentation for API changes
- Ensure CORS compatibility for frontend integration

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This system is for research and demonstration purposes only. It should not be used in clinical settings without proper validation, regulatory approval, and medical supervision. Always consult qualified healthcare professionals for patient care decisions.
