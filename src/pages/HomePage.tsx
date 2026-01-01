import { useState, useEffect, useRef } from 'react';
import Header from '../components/Header';
import VideoPlayer from '../components/VideoPlayer';
import VitalsPanel from '../components/VitalsPanel';
import AIRecommendation from '../components/AIRecommendation';
import VideoSelector from '../components/VideoSelector';
import AlertsPanel from '../components/AlertsPanel';
import AnalysisReport from '../components/AnalysisReport';
import './HomePage.css';

const API_BASE = 'http://localhost:8000';

interface VitalReading {
    heart_rate: number | null;
    spo2: number | null;
    resp_rate: number | null;
    pulse: number | null;
    temperature: number | null;
    bp_sys: number | null;
    bp_dia: number | null;
}

interface Alert {
    frame: number;
    risk_score: number;
    level: string;
    reason?: string;
    explanation?: { feature: string; impact: number; direction: string }[];
    source: string;
    drift_score?: Record<string, number>;
}

interface AnalysisResult {
    video_id: string;
    frames_processed: number;
    vitals_data: VitalReading[];
    alerts: Alert[];
    drift: { feature: string; z_score: number; status: string }[];
    retrain_status: {
        ready: boolean;
        reasons: string[];
        message: string;
    };
    ai_recommendation?: {
        recommendation: string;
        model_used: string | null;
        generated: boolean;
    };
    error?: string;
}

function HomePage() {
    const [videos, setVideos] = useState<string[]>([]);
    const [selectedVideo, setSelectedVideo] = useState<string | null>(null);
    const [isAnalyzing, setIsAnalyzing] = useState(false);
    const [isStreaming, setIsStreaming] = useState(false);
    const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
    const [currentVitals, setCurrentVitals] = useState<VitalReading | null>(null);
    const [currentFrame, setCurrentFrame] = useState(0);
    const [error, setError] = useState<string | null>(null);
    const [analysisComplete, setAnalysisComplete] = useState(false);
    const [showReportModal, setShowReportModal] = useState(false);
    const [recentAlerts, setRecentAlerts] = useState<Alert[]>([]);
    const [sidebarTab, setSidebarTab] = useState<'vitals' | 'alerts'>('vitals');

    const vitalsIntervalRef = useRef<any | null>(null);
    const alertsIntervalRef = useRef<any | null>(null);

    // Fetch available videos on mount
    useEffect(() => {
        fetchVideos();
    }, []);

    const fetchVideos = async () => {
        try {
            const response = await fetch(`${API_BASE}/videos`);
            const data = await response.json();
            setVideos(data.videos || []);
        } catch (err) {
            console.error('Failed to fetch videos:', err);
            setError('Failed to connect to backend. Make sure the server is running.');
        }
    };

    const handleVideoSelect = (videoName: string) => {
        setSelectedVideo(videoName);
        setAnalysisResult(null);
        setAnalysisComplete(false);
        setCurrentVitals(null);
        setCurrentFrame(0);
        setRecentAlerts([]);
        setError(null);
    };

    const startAnalysis = async () => {
        if (!selectedVideo) return;

        setIsAnalyzing(true);
        setIsStreaming(true);
        setError(null);
        setAnalysisComplete(false);
        setRecentAlerts([]);
        setCurrentFrame(0);

        try {
            // Start the streaming display polling
            startVitalsPolling();
            startAlertsPolling();

            // Directly call the backend to process the file it already has on disk
            const response = await fetch(`${API_BASE}/analyze_local/${selectedVideo}`);
            const result: AnalysisResult = await response.json();

            if (result.error) {
                setError(result.error);
            } else {
                setAnalysisResult(result);
                setAnalysisComplete(true);

                // Final update to vitals to show latest state
                if (result.vitals_data && result.vitals_data.length > 0) {
                    setCurrentVitals(result.vitals_data[result.vitals_data.length - 1]);
                }

                if (result.alerts) {
                    setRecentAlerts(result.alerts);
                }
            }
        } catch (err) {
            console.error('Analysis failed:', err);
            setError('Analysis failed. Connection to server lost or timeout.');
        } finally {
            setIsAnalyzing(false);
            setIsStreaming(false);
            stopVitalsPolling();
            stopAlertsPolling();
        }
    };

    const startVitalsPolling = () => {
        vitalsIntervalRef.current = setInterval(async () => {
            try {
                const response = await fetch(`${API_BASE}/vitals`);
                const data = await response.json();

                if (data.vitals && data.vitals.length > 0) {
                    // Use the last element as current live vitals
                    const latest = data.vitals[data.vitals.length - 1];
                    setCurrentVitals(latest);
                    setCurrentFrame(data.vitals.length);
                }
            } catch (err) {
                // Silent error for polling
            }
        }, 800); // Slightly faster than 1s for smoother updates
    };

    const stopVitalsPolling = () => {
        if (vitalsIntervalRef.current) {
            clearInterval(vitalsIntervalRef.current);
            vitalsIntervalRef.current = null;
        }
    };

    const startAlertsPolling = () => {
        alertsIntervalRef.current = setInterval(async () => {
            try {
                const response = await fetch(`${API_BASE}/vitals`);
                const data = await response.json();
                if (data.alerts) {
                    setRecentAlerts(data.alerts);
                }
            } catch (err) {
                // Silent error for polling
            }
        }, 1000);
    };

    const stopAlertsPolling = () => {
        if (alertsIntervalRef.current) {
            clearInterval(alertsIntervalRef.current);
            alertsIntervalRef.current = null;
        }
    };

    const resetAnalysis = () => {
        setSelectedVideo(null);
        setAnalysisResult(null);
        setAnalysisComplete(false);
        setCurrentVitals(null);
        setCurrentFrame(0);
        setError(null);
        setIsStreaming(false);
    };

    return (
        <div className="home-page single-page">
            <Header />

            <main className="main-content dashboard-optimized">
                <div className="container-fluid dashboard-container">

                    {/* New 2-Column Layout */}
                    <div className="dashboard-layout-v2 custom-2col">

                        {/* Left Column: Feed (Main) */}
                        <div className="layout-col main-content-col">
                            {/* Top: Live Feed Area */}
                            <div className="component-box video-box">
                                <div className="video-section-header stats-integrated">
                                    <span className="box-tag">Live Feed Monitoring</span>

                                    {analysisResult && (
                                        <div className="compact-stats-bar">
                                            <div className="stat-item">
                                                <span className="label">Frames:</span>
                                                <span className="value">{analysisResult.frames_processed}</span>
                                            </div>
                                            <div className="stat-item">
                                                <span className="label">Alerts:</span>
                                                <span className="value">{analysisResult.alerts.length}</span>
                                            </div>
                                            <div className="stat-item">
                                                <span className="label">Drift:</span>
                                                <span className={`value ${analysisResult.drift.length > 0 ? 'warning' : 'success'}`}>
                                                    {analysisResult.drift.length > 0 ? 'Detected' : 'Normal'}
                                                </span>
                                            </div>
                                            <div className="stat-item">
                                                <span className="label">Health:</span>
                                                <span className={`value ${analysisResult.retrain_status.ready ? 'danger' : 'success'}`}>
                                                    {analysisResult.retrain_status.ready ? 'Retrain Req' : 'Stable'}
                                                </span>
                                            </div>
                                        </div>
                                    )}
                                </div>
                                {!selectedVideo ? (
                                    <div className="video-selector-container">
                                        <div className="selector-main">
                                            <VideoSelector
                                                videos={videos}
                                                onSelect={handleVideoSelect}
                                                onRefresh={fetchVideos}
                                            />
                                        </div>

                                        <div className="selector-info-footer">
                                            <div className="project-brief">
                                                <h4>ICU Early Warning System</h4>
                                                <p className="one-breath">
                                                    A real-time early warning system extracting vitals via CV+OCR, detecting deterioration with hybrid ML logic, and ensuring clinical reliability through continuous drift monitoring.
                                                </p>
                                                <ul className="feature-list-compact">
                                                    <li><span>Vision-Based:</span> OCR vitals extraction from live monitor feeds.</li>
                                                    <li><span>Hybrid Alerts:</span> ML trends + Rule-based safety overrides.</li>
                                                    <li><span>Live Sync:</span> SSE-powered streaming for zero-latency monitoring.</li>
                                                </ul>
                                            </div>
                                        </div>
                                    </div>
                                ) : (
                                    <div className="video-section-compact">
                                        <div className="section-header-compact">
                                            <span className="video-title">Monitoring: {selectedVideo}</span>
                                            <button className="btn btn-secondary btn-xs" onClick={resetAnalysis}>← Back</button>
                                        </div>

                                        <VideoPlayer
                                            videoName={selectedVideo}
                                            isStreaming={isStreaming}
                                            apiBase={API_BASE}
                                        />

                                        <div className="analysis-controls-compact">
                                            {!isAnalyzing && !analysisComplete && (
                                                <button className="btn btn-primary btn-sm" onClick={startAnalysis}>
                                                    ▶ Start
                                                </button>
                                            )}
                                            {isAnalyzing && (
                                                <div className="status-mini">
                                                    <div className="loader-xs"></div>
                                                    <span>Frame {currentFrame}</span>
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* Right Column: Vitals & AI Report (Sidebar) */}
                        <div className="layout-col sidebar-col">
                            {/* Combined Vitals & Alerts Tab System */}
                            <div className="component-box vitals-alerts-box sidebar-sync">
                                <div className="sidebar-tabs">
                                    <button
                                        className={`tab-item ${sidebarTab === 'vitals' ? 'active' : ''}`}
                                        onClick={() => setSidebarTab('vitals')}
                                    >
                                        Vitals
                                    </button>
                                    <button
                                        className={`tab-item ${sidebarTab === 'alerts' ? 'active' : ''}`}
                                        onClick={() => setSidebarTab('alerts')}
                                    >
                                        Alerts {recentAlerts.length > 0 && <span className="tab-badge">{recentAlerts.length}</span>}
                                    </button>

                                    {analysisComplete && (
                                        <button className="btn btn-secondary btn-xs ms-auto" onClick={() => setShowReportModal(true)}>
                                            View Summary
                                        </button>
                                    )}
                                </div>

                                <div className="tab-viewport scrollable">
                                    {sidebarTab === 'vitals' ? (
                                        <VitalsPanel
                                            vitals={currentVitals}
                                            isLive={isStreaming}
                                            frameNumber={currentFrame}
                                            embedded={true}
                                        />
                                    ) : (
                                        <AlertsPanel alerts={recentAlerts} embedded={true} />
                                    )}
                                </div>
                            </div>

                            {/* Bottom: AI Generated Report (Full AI Suggestion Area) */}
                            <div className="component-box reports-container-box scrollable">
                                <div className="video-section-header">
                                    <span className="box-tag">AI GENERATED REPORT</span>
                                </div>
                                <div className="ai-rec-full-container">
                                    {analysisResult?.ai_recommendation ? (
                                        <AIRecommendation recommendation={analysisResult.ai_recommendation} />
                                    ) : (
                                        <div className="placeholder-box">Clinical AI suggestions will appear here</div>
                                    )}
                                </div>
                            </div>
                        </div>

                    </div>
                </div>

                {/* Analysis Report Modal */}
                {showReportModal && analysisResult && (
                    <div className="modal-overlay" onClick={() => setShowReportModal(false)}>
                        <div className="modal-content" onClick={e => e.stopPropagation()}>
                            <button className="close-btn" onClick={() => setShowReportModal(false)}>×</button>
                            <AnalysisReport result={analysisResult} />
                        </div>
                    </div>
                )}

                {/* Error Display */}
                {error && (
                    <div className="error-banner floating">
                        <span className="error-icon">⚠️</span>
                        {error}
                    </div>
                )}
            </main>
        </div>
    );
}

export default HomePage;
