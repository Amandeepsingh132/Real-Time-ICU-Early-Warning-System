import React, { useState, useEffect } from 'react';
import './VideoPlayer.css';

interface VideoPlayerProps {
    videoName: string;
    isStreaming: boolean;
    apiBase: string;
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({ videoName, isStreaming, apiBase }) => {
    const [streamUrl, setStreamUrl] = useState<string | null>(null);

    useEffect(() => {
        if (isStreaming) {
            // Add a timestamp to force a fresh stream connection
            const timestamp = new Date().getTime();
            setStreamUrl(`${apiBase}/stream_video/${videoName}?t=${timestamp}`);
        } else {
            setStreamUrl(null);
        }
    }, [isStreaming, videoName, apiBase]);

    return (
        <div className="video-player-component">
            <div className="video-container gradient-border">
                {isStreaming && streamUrl ? (
                    <img
                        src={streamUrl}
                        alt="Real-time Monitoring Stream"
                        className="stream-image"
                    />
                ) : (
                    <div className="video-placeholder">
                        <div className="placeholder-content">
                            <p>{isStreaming ? 'Connecting to stream...' : 'Ready to analyze patient monitor'}</p>
                        </div>
                    </div>
                )}

                {isStreaming && (
                    <div className="stream-badge">
                        <span className="live-dot"></span>
                        LIVE ANALYSIS
                    </div>
                )}

                <div className="roi-legend">
                    <div className="legend-item"><span className="dot hr"></span>HR</div>
                    <div className="legend-item"><span className="dot spo2"></span>SpO2</div>
                    <div className="legend-item"><span className="dot rr"></span>RR</div>
                </div>
            </div>
        </div>
    );
};

export default VideoPlayer;
