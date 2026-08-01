/**
 * Session Monitor Module - rageGuard SDK
 * ==========================================
 * Collects behavioral data for ML-based fraud detection.
 */

export class SessionMonitor {
    constructor() {
        this.startTime = null;
        this.data = {
            keystrokes: [],
            mouseMoves: [],
            touches: [],
            scrolls: [],
            focusChanges: []
        };
        this._active = false;
        this._handlers = {};
    }

    /**
     * Start monitoring user behavior
     */
    start() {
        if (this._active) return;

        this.startTime = Date.now();
        this._active = true;

        // Keystroke timing
        this._handlers.keydown = (e) => {
            this.data.keystrokes.push({
                time: Date.now() - this.startTime,
                key: e.key.length === 1 ? 'char' : e.key  // Don't log actual characters
            });
        };

        // Mouse movement patterns
        this._handlers.mousemove = this.throttle((e) => {
            this.data.mouseMoves.push({
                time: Date.now() - this.startTime,
                x: e.clientX,
                y: e.clientY
            });
        }, 100);

        // Touch patterns (mobile)
        this._handlers.touchstart = (e) => {
            const touch = e.touches[0];
            this.data.touches.push({
                time: Date.now() - this.startTime,
                x: touch?.clientX,
                y: touch?.clientY
            });
        };

        // Scroll behavior
        this._handlers.scroll = this.throttle(() => {
            this.data.scrolls.push({
                time: Date.now() - this.startTime,
                y: window.scrollY
            });
        }, 200);

        // Focus changes (tab switching)
        this._handlers.visibilitychange = () => {
            this.data.focusChanges.push({
                time: Date.now() - this.startTime,
                hidden: document.hidden
            });
        };

        // Register handlers
        document.addEventListener('keydown', this._handlers.keydown);
        document.addEventListener('mousemove', this._handlers.mousemove);
        document.addEventListener('touchstart', this._handlers.touchstart);
        document.addEventListener('scroll', this._handlers.scroll);
        document.addEventListener('visibilitychange', this._handlers.visibilitychange);
    }

    /**
     * Stop monitoring
     */
    stop() {
        if (!this._active) return;

        document.removeEventListener('keydown', this._handlers.keydown);
        document.removeEventListener('mousemove', this._handlers.mousemove);
        document.removeEventListener('touchstart', this._handlers.touchstart);
        document.removeEventListener('scroll', this._handlers.scroll);
        document.removeEventListener('visibilitychange', this._handlers.visibilitychange);

        this._active = false;
    }

    /**
     * Reset collected data
     */
    reset() {
        this.startTime = Date.now();
        this.data = {
            keystrokes: [],
            mouseMoves: [],
            touches: [],
            scrolls: [],
            focusChanges: []
        };
    }

    /**
     * Get aggregated session data for ML scoring
     */
    getData() {
        const now = Date.now();
        const duration = now - (this.startTime || now);

        // Calculate typing speed (chars per second)
        const charKeys = this.data.keystrokes.filter(k => k.key === 'char');
        const typingSpeed = duration > 0 ? (charKeys.length / (duration / 1000)) : 0;

        // Calculate mouse movement entropy
        const mouseEntropy = this.calculateEntropy(this.data.mouseMoves);

        // Detect potential automation
        const isAutomatic = this.detectAutomation();

        return {
            session_duration_ms: duration,
            keystroke_count: this.data.keystrokes.length,
            typing_speed: typingSpeed,
            mouse_moves: this.data.mouseMoves.length,
            mouse_entropy: mouseEntropy,
            touch_count: this.data.touches.length,
            scroll_count: this.data.scrolls.length,
            focus_changes: this.data.focusChanges.length,
            suspected_automation: isAutomatic,
            is_mobile: this.data.touches.length > 0,
            hour_of_day: new Date().getHours()
        };
    }

    /**
     * Calculate entropy of movement data
     */
    calculateEntropy(moves) {
        if (moves.length < 2) return 0;

        const deltas = [];
        for (let i = 1; i < moves.length; i++) {
            const dx = moves[i].x - moves[i - 1].x;
            const dy = moves[i].y - moves[i - 1].y;
            deltas.push(Math.sqrt(dx * dx + dy * dy));
        }

        const mean = deltas.reduce((a, b) => a + b, 0) / deltas.length;
        const variance = deltas.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / deltas.length;

        return Math.sqrt(variance);  // Standard deviation as entropy proxy
    }

    /**
     * Detect potential automation/bot behavior
     */
    detectAutomation() {
        // Too consistent timing between keystrokes
        if (this.data.keystrokes.length > 10) {
            const intervals = [];
            for (let i = 1; i < this.data.keystrokes.length; i++) {
                intervals.push(this.data.keystrokes[i].time - this.data.keystrokes[i - 1].time);
            }
            const mean = intervals.reduce((a, b) => a + b, 0) / intervals.length;
            const variance = intervals.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / intervals.length;

            // Very low variance suggests automation
            if (variance < 100) return true;
        }

        // No mouse movement at all on desktop
        if (!this.isMobile() && this.data.mouseMoves.length === 0 && this.data.keystrokes.length > 5) {
            return true;
        }

        return false;
    }

    isMobile() {
        return 'ontouchstart' in window || navigator.maxTouchPoints > 0;
    }

    isActive() {
        return this._active;
    }

    /**
     * Throttle helper
     */
    throttle(func, limit) {
        let lastCall = 0;
        return function (...args) {
            const now = Date.now();
            if (now - lastCall >= limit) {
                lastCall = now;
                func.apply(this, args);
            }
        };
    }
}

export default SessionMonitor;
