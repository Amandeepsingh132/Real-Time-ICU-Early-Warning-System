import React from 'react';
import './AlertsPanel.css';

interface Alert {
    frame: number;
    risk_score: number;
    level: string;
    reason?: string;
    explanation?: { feature: string; impact: number; direction: string }[];
    source: string;
}

interface AlertsPanelProps {
    alerts: Alert[];
    embedded?: boolean;
}

const AlertsPanel: React.FC<AlertsPanelProps> = ({ alerts, embedded }) => {
    return (
        <div className={`alerts-panel glass-card ${embedded ? 'embedded' : ''}`}>
            {!embedded && (
                <div className="panel-header">
                    <div className="header-title">
                        <h3>Real-time Alerts</h3>
                    </div>
                    <span className="alert-count">{alerts.length}</span>
                </div>
            )}

            <div className="alerts-list">
                {alerts.length > 0 ? (
                    alerts.map((alert, index) => (
                        <div key={index} className={`alert-item ${alert.level.toLowerCase()}`}>
                            <div className="alert-meta">
                                <span className={`alert-badge ${alert.level.toLowerCase()}`}>{alert.level}</span>
                                <span className="alert-frame">Frame {alert.frame}</span>
                            </div>

                            <div className="alert-content">
                                <p className="alert-reason">{alert.reason || "Model prediction threshold reached."}</p>
                                <div className="alert-details">
                                    <span className="risk-score">Risk: {(alert.risk_score * 100).toFixed(1)}%</span>
                                    <span className="source-label">via {alert.source === 'ml_model' ? 'AI Model' : 'Safety Rule'}</span>
                                </div>
                            </div>

                            {alert.explanation && alert.explanation.length > 0 && (
                                <div className="alert-explanation">
                                    <div className="explanation-title">Top Contributing Factors:</div>
                                    <div className="factors-list">
                                        {alert.explanation.slice(0, 3).map((exp, i) => (
                                            <div key={i} className="factor-pill">
                                                {exp.feature.replace('_', ' ')}
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </div>
                    ))
                ) : (
                    <div className="no-alerts">
                        <span className="check-icon">🏥</span>
                        <p>No critical alerts detected</p>
                    </div>
                )}
            </div>
        </div>
    );
};

export default AlertsPanel;
