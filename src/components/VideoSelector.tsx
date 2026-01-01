import React from 'react';
import './VideoSelector.css';

interface VideoSelectorProps {
    videos: string[];
    onSelect: (videoName: string) => void;
    onRefresh: () => void;
}

const VideoSelector: React.FC<VideoSelectorProps> = ({ videos, onSelect, onRefresh }) => {
    return (
        <div className="video-selector glass-card">
            <div className="selector-header">
                <h3>Select Patient Video</h3>
                <button className="refresh-btn" onClick={onRefresh} title="Refresh video list">
                    🔄
                </button>
            </div>

            <div className="video-grid">
                {videos.length > 0 ? (
                    videos.map((video) => (
                        <div key={video} className="video-card" onClick={() => onSelect(video)}>
                            <div className="video-thumb">
                                <span className="play-icon">▶</span>
                            </div>
                            <div className="video-info">
                                <span className="video-filename">{video}</span>
                                <span className="video-label">ICU Mon Stream</span>
                            </div>
                        </div>
                    ))
                ) : (
                    <div className="no-videos">
                        <p>No videos found in backend folder.</p>
                        <p className="hint">Place .webm or .mp4 files in the backend directory.</p>
                    </div>
                )}
            </div>
        </div>
    );
};

export default VideoSelector;
