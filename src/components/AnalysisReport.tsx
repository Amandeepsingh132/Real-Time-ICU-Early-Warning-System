import React from 'react';
import './AnalysisReport.css';

interface AnalysisResult {
    video_id: string;
    frames_processed: number;
    drift: { feature: string; z_score: number; status: string }[];
    retrain_status: {
        ready: boolean;
        reasons: string[];
        message: string;
    };
    alerts: any[];
}

interface AnalysisReportProps {
    result: AnalysisResult;
}

const AnalysisReport: React.FC<AnalysisReportProps> = ({ result }) => {
    return (
        <div className="analysis-report glass-card">
            <div className="report-header">
                <div className="header-title">
                    <span className="icon">📄</span>
                    <h3>Analysis Summary</h3>
                </div>
                <div className="report-id">ID: {result.video_id.split('-')[0]}</div>
            </div>

            <div className="report-grid">
                <div className="stat-box">
                    <div className="stat-label">Frames Processed</div>
                    <div className="stat-value">{result.frames_processed}</div>
                </div>

                <div className="stat-box">
                    <div className="stat-label">Risk Alerts</div>
                    <div className="stat-value">{result.alerts.length}</div>
                </div>

                <div className="stat-box">
                    <div className="stat-label">Data Drift</div>
                    <div className={`stat-value ${result.drift.length > 0 ? 'warning' : 'success'}`}>
                        {result.drift.length > 0 ? 'Detected' : 'Normal'}
                    </div>
                </div>

                <div className="stat-box">
                    <div className="stat-label">Model Health</div>
                    <div className={`stat-value ${result.retrain_status.ready ? 'danger' : 'success'}`}>
                        {result.retrain_status.ready ? 'Retrain Req' : 'Stable'}
                    </div>
                </div>
            </div>

            {result.drift.length > 0 && (
                <div className="drift-details">
                    <h4>Detected Drift Features</h4>
                    <div className="drift-pills">
                        {result.drift.map((d, i) => (
                            <div key={i} className="drift-pill">
                                <span className="feat">{d.feature.replace('_', ' ')}</span>
                                <span className="val">Z: {d.z_score}</span>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            <div className="health-message">
                <span className="icon">ℹ️</span>
                <p>{result.retrain_status.message}</p>
            </div>
        </div>
    );
};

export default AnalysisReport;
