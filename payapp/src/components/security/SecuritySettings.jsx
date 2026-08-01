/**
 * Security Settings Component - Phase 2: Shadow Protection Toggle
 * ================================================================
 * Allows users to enable/disable shadow protection with proper consent.
 */

import { useState, useEffect } from 'react';
import { getUserSettings, updateUserSettings } from '../../utils/api';
import './SecuritySettings.css';

const SecuritySettings = ({ onClose }) => {
    const [settings, setSettings] = useState({
        shadow_protection_enabled: true,
        registered_devices: [],
        primary_device_id: null
    });
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [showConsentModal, setShowConsentModal] = useState(false);
    const [pendingToggle, setPendingToggle] = useState(null);

    useEffect(() => {
        loadSettings();
    }, []);

    const loadSettings = async () => {
        try {
            const data = await getUserSettings();
            setSettings(data);
        } catch (error) {
            console.error('Failed to load settings:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleToggle = (newValue) => {
        if (!newValue && settings.shadow_protection_enabled) {
            // Turning OFF protection - show consent warning
            setPendingToggle(false);
            setShowConsentModal(true);
        } else {
            // Turning ON protection - no warning needed
            saveSettings({ shadow_protection_enabled: true });
        }
    };

    const confirmDisable = () => {
        setShowConsentModal(false);
        saveSettings({ shadow_protection_enabled: false });
    };

    const saveSettings = async (updates) => {
        setSaving(true);
        try {
            const data = await updateUserSettings(updates);
            setSettings(prev => ({
                ...prev,
                shadow_protection_enabled: data.shadow_protection_enabled
            }));
        } catch (error) {
            console.error('Failed to save settings:', error);
        } finally {
            setSaving(false);
        }
    };

    if (loading) {
        return (
            <div className="security-settings">
                <div className="settings-loading">
                    <div className="spinner"></div>
                    <p>Loading security settings...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="security-settings">
            <div className="settings-header">
                <h2>🛡️ Security Settings</h2>
                {onClose && (
                    <button className="close-btn" onClick={onClose}>×</button>
                )}
            </div>

            <div className="settings-content">
                {/* Shadow Protection Toggle */}
                <div className="setting-item">
                    <div className="setting-info">
                        <h3>Shadow Protection</h3>
                        <p className="setting-description">
                            When enabled, rage creates phantom verification requests before
                            each transfer to detect Man-in-the-Middle attacks in real-time.
                        </p>
                        <div className={`protection-status ${settings.shadow_protection_enabled ? 'active' : 'inactive'}`}>
                            {settings.shadow_protection_enabled ? (
                                <>
                                    <span className="status-icon">✅</span>
                                    <span>Your transactions are protected</span>
                                </>
                            ) : (
                                <>
                                    <span className="status-icon">⚠️</span>
                                    <span>Protection disabled - transactions at risk</span>
                                </>
                            )}
                        </div>
                    </div>
                    <div className="setting-control">
                        <label className="toggle-switch">
                            <input
                                type="checkbox"
                                checked={settings.shadow_protection_enabled}
                                onChange={(e) => handleToggle(e.target.checked)}
                                disabled={saving}
                            />
                            <span className="toggle-slider"></span>
                        </label>
                    </div>
                </div>

                {/* Registered Devices */}
                <div className="setting-item devices-section">
                    <h3>Registered Devices</h3>
                    {settings.registered_devices.length === 0 ? (
                        <p className="no-devices">No devices registered yet.</p>
                    ) : (
                        <ul className="device-list">
                            {settings.registered_devices.map((device, index) => (
                                <li key={device.device_id || index} className="device-item">
                                    <span className="device-icon">📱</span>
                                    <div className="device-info">
                                        <span className="device-model">{device.device_model || 'Unknown Device'}</span>
                                        <span className="device-meta">
                                            {device.os_version} • {device.app_version}
                                        </span>
                                    </div>
                                    {device.device_id === settings.primary_device_id && (
                                        <span className="primary-badge">Primary</span>
                                    )}
                                </li>
                            ))}
                        </ul>
                    )}
                </div>

                {/* How It Works */}
                <div className="info-section">
                    <h4>How Shadow Protection Works</h4>
                    <ol className="how-it-works">
                        <li>
                            <span className="step-icon">1️⃣</span>
                            <span>Before each transfer, a phantom transaction is created</span>
                        </li>
                        <li>
                            <span className="step-icon">2️⃣</span>
                            <span>If an attacker intercepts, they modify the phantom</span>
                        </li>
                        <li>
                            <span className="step-icon">3️⃣</span>
                            <span>rage detects the tampering and blocks the real transfer</span>
                        </li>
                        <li>
                            <span className="step-icon">4️⃣</span>
                            <span>Your money stays safe, attacker is logged</span>
                        </li>
                    </ol>
                </div>
            </div>

            {/* Consent Modal */}
            {showConsentModal && (
                <div className="modal-overlay">
                    <div className="consent-modal">
                        <div className="modal-icon">⚠️</div>
                        <h3>Disable Protection?</h3>
                        <p>
                            Turning off Shadow Protection means your transactions will
                            <strong> not be verified</strong> for Man-in-the-Middle attacks.
                        </p>
                        <div className="risk-warning">
                            <strong>Risk:</strong> Attackers could redirect your payments
                            to their accounts without detection.
                        </div>
                        <p className="consent-confirm">
                            Are you sure you want to proceed?
                        </p>
                        <div className="modal-actions">
                            <button
                                className="btn-cancel"
                                onClick={() => setShowConsentModal(false)}
                            >
                                Keep Protected
                            </button>
                            <button
                                className="btn-danger"
                                onClick={confirmDisable}
                            >
                                Disable Anyway
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default SecuritySettings;
