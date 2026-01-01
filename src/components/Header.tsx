import React from 'react';
import './Header.css';

const Header: React.FC = () => {
    return (
        <header className="site-header">
            <div className="container-fluid header-container">
                <div className="logo-section">
                    <h1 className="logo-main">ICU Early Warning <span className="text-gradient">System</span></h1>
                </div>

                <div className="header-center">
                    <div className="hero-badge header-badge">
                        <span className="pulse-dot"></span>
                        AI-Powered ICU Monitoring
                    </div>
                </div>

                <div className="system-time">
                    {new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </div>
            </div>
        </header>
    );
};

export default Header;
