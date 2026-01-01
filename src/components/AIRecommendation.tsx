import React from 'react';
import './AIRecommendation.css';

interface AIRecommendationProps {
    recommendation: {
        recommendation: string;
        model_used: string | null;
        generated: boolean;
    };
}

const AIRecommendation: React.FC<AIRecommendationProps> = ({ recommendation }) => {
    return (
        <div className="ai-recommendation">
            <div className="ai-header">
                <div className="header-left">
                    <h3>Clinical AI Recommendations</h3>
                </div>
                <div className="model-badge">
                    {recommendation.model_used || 'Groq AI'}
                </div>
            </div>

            <div className="ai-content">
                <pre>{recommendation.recommendation}</pre>
            </div>

            <div className="ai-disclaimer">
                <span>⚠️</span>
                This is an AI-generated clinical suggestion. Always verify with primary hospital monitoring data and physician judgment.
            </div>
        </div>
    );
};

export default AIRecommendation;
