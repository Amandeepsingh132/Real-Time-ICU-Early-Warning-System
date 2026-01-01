import React from 'react';
import './VitalsPanel.css';

interface VitalReading {
    heart_rate: number | null;
    spo2: number | null;
    resp_rate: number | null;
    pulse: number | null;
    temperature: number | null;
    bp_sys: number | null;
    bp_dia: number | null;
}

interface VitalsPanelProps {
    vitals: VitalReading | null;
    isLive: boolean;
    frameNumber: number;
    onShowReport?: () => void;
    embedded?: boolean;
}

const VitalsPanel: React.FC<VitalsPanelProps> = ({ vitals, isLive, frameNumber, onShowReport, embedded }) => {
    const formatVal = (val: number | null | undefined, unit: string = '') => {
        if (val === null || val === undefined) return '--';
        return `${val}${unit}`;
    };

    return (
        <div className={`vitals-panel glass-card ${embedded ? 'embedded' : ''}`}>
            {!embedded && (
                <div className="panel-header">
                    <div className="header-title">
                        <h3>Patient Vitals</h3>
                    </div>
                    <div className="header-actions">
                        {onShowReport && (
                            <button className="btn btn-secondary btn-xs" onClick={onShowReport}>
                                View Summary
                            </button>
                        )}
                        {isLive && (
                            <div className="tracking-label">
                                FRAME {frameNumber}
                            </div>
                        )}
                    </div>
                </div>
            )}

            <div className="vitals-grid">
                <div className="vital-card hr">
                    <div className="vital-label">Heart Rate</div>
                    <div className="vital-value">{formatVal(vitals?.heart_rate)}</div>
                    <div className="vital-unit">BPM</div>
                </div>

                <div className="vital-card spo2">
                    <div className="vital-label">SpO2</div>
                    <div className="vital-value">{formatVal(vitals?.spo2)}</div>
                    <div className="vital-unit">%</div>
                </div>

                <div className="vital-card rr">
                    <div className="vital-label">Resp Rate</div>
                    <div className="vital-value">{formatVal(vitals?.resp_rate)}</div>
                    <div className="vital-unit">BR/M</div>
                </div>

                <div className="vital-card bp">
                    <div className="vital-label">Blood Pressure</div>
                    <div className="vital-value bp-val">
                        {vitals?.bp_sys ? `${vitals.bp_sys}/${vitals.bp_dia}` : '--/--'}
                    </div>
                    <div className="vital-unit">mmHg</div>
                </div>

                <div className="vital-card temp">
                    <div className="vital-label">Temperature</div>
                    <div className="vital-value">{formatVal(vitals?.temperature)}</div>
                    <div className="vital-unit">°C</div>
                </div>

                <div className="vital-card pulse">
                    <div className="vital-label">Pulse</div>
                    <div className="vital-value">{formatVal(vitals?.pulse)}</div>
                    <div className="vital-unit">BPM</div>
                </div>
            </div>
        </div>
    );
};

export default VitalsPanel;
