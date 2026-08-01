import React, { useEffect, useState } from 'react';

/**
 * SuccessAnimation component - Animated checkmark
 */
const SuccessAnimation = () => {
    const [show, setShow] = useState(false);

    useEffect(() => {
        // Trigger animation after component mounts
        setTimeout(() => setShow(true), 100);
    }, []);

    return (
        <div className={`checkmark-container flex items-center justify-center w-24 h-24 rounded-full border border-rage-success/30 bg-[radial-gradient(circle_at_center,_#1A1A1A_0%,_#0A0A0A_100%)] shadow-[0_8px_24px_rgba(0,200,83,0.15)] animate-glow-pulse ${show ? 'opacity-100' : 'opacity-0'} transition-opacity duration-500`}>
            <svg
                width="48"
                height="48"
                viewBox="0 0 52 52"
                xmlns="http://www.w3.org/2000/svg"
            >
                {/* Checkmark */}
                <path
                    className="checkmark-check"
                    fill="none"
                    stroke="#00C853"
                    strokeWidth="4"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M14.1 27.2l7.1 7.2 16.7-16.8"
                    style={{
                        strokeDasharray: 48,
                        strokeDashoffset: show ? 0 : 48,
                        transition: 'stroke-dashoffset 0.6s ease-in-out 0.2s'
                    }}
                />
            </svg>
        </div>
    );
};

export default SuccessAnimation;