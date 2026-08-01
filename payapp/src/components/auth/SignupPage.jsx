import React, { useState } from 'react';
import { ArrowRight, Eye, EyeOff, Mail, Lock, User, Phone, KeyRound } from 'lucide-react';
import Button from '../shared/Button';

/**
 * SignupPage component
 */
const SignupPage = ({ onSignup, onSwitchToLogin }) => {
    const [formData, setFormData] = useState({
        email: '',
        phone: '',
        full_name: '',
        password: '',
        pin: ''
    });
    const [showPassword, setShowPassword] = useState(false);
    const [showPin, setShowPin] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleChange = (field) => (e) => {
        setFormData({ ...formData, [field]: e.target.value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');

        // Validate PIN
        if (formData.pin.length < 4 || formData.pin.length > 6) {
            setError('PIN must be 4-6 digits');
            return;
        }

        setLoading(true);

        try {
            await onSignup(formData);
        } catch (err) {
            setError(err.message || 'Signup failed');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-rage-gradient flex flex-col items-center justify-center p-6 relative overflow-hidden">
            {/* Background Ambient Glow */}
            <div className="absolute bottom-1/4 right-1/2 translate-x-1/2 w-96 h-96 bg-rage-orange/20 rounded-full blur-[100px] pointer-events-none" />

            {/* Logo Section */}
            <div className="mb-8 flex flex-col items-center relative z-10">
                <div className="w-20 h-20 rounded-full flex items-center justify-center border border-rage-orange/50 bg-[radial-gradient(circle_at_center,_#1A1A1A_0%,_#0A0A0A_100%)] shadow-[0_8px_24px_rgba(255,107,53,0.15),0_0_20px_rgba(255,107,53,0.2),0_0_40px_rgba(255,107,53,0.1)] backdrop-blur-md mb-4 animate-glow-pulse">
                    <span className="bg-gradient-to-b from-[#FF6B35] to-[#FF8C42] bg-clip-text text-transparent font-sans font-black text-[44px] tracking-[-0.02em] drop-shadow-[0_2px_8px_rgba(255,107,53,0.3)] translate-y-[1px]">
                        M
                    </span>
                </div>
                <h1 className="text-white font-sans text-[32px] font-bold tracking-tight mb-1">rage</h1>
                <p className="text-white/50 text-[15px] font-sans font-normal">Next Gen Payments</p>
            </div>

            {/* Signup Card */}
            <div className="w-full max-w-md glass-card rounded-3xl p-8 relative z-10 border border-white/5 mt-6">
                <h2 className="text-[24px] font-semibold text-white mb-8 text-center font-sans tracking-tight">Create Account</h2>

                <form onSubmit={handleSubmit} className="space-y-4">
                    {/* Full Name */}
                    <div className="relative group">
                        <User size={18} strokeWidth={2} className="text-white/20 absolute left-4 top-1/2 -translate-y-1/2 group-focus-within:text-rage-orange transition-colors" />
                        <input
                            type="text"
                            placeholder="Full Name"
                            value={formData.full_name}
                            onChange={handleChange('full_name')}
                            className="w-full pl-12 pr-4 py-3 bg-white/5 border border-white/10 rounded-xl focus:outline-none focus:ring-1 focus:ring-rage-orange/50 focus:border-rage-orange/50 text-white placeholder-white/20 text-[15px] transition-all font-sans"
                            required
                        />
                    </div>

                    {/* Email */}
                    <div className="relative group">
                        <Mail size={18} strokeWidth={2} className="text-white/20 absolute left-4 top-1/2 -translate-y-1/2 group-focus-within:text-rage-orange transition-colors" />
                        <input
                            type="email"
                            placeholder="Email address"
                            value={formData.email}
                            onChange={handleChange('email')}
                            className="w-full pl-12 pr-4 py-3 bg-white/5 border border-white/10 rounded-xl focus:outline-none focus:ring-1 focus:ring-rage-orange/50 focus:border-rage-orange/50 text-white placeholder-white/20 text-[15px] transition-all font-sans"
                            required
                        />
                    </div>

                    {/* Phone */}
                    <div className="relative group">
                        <Phone size={18} strokeWidth={2} className="text-white/20 absolute left-4 top-1/2 -translate-y-1/2 group-focus-within:text-rage-orange transition-colors" />
                        <input
                            type="tel"
                            placeholder="Phone Number"
                            value={formData.phone}
                            onChange={handleChange('phone')}
                            className="w-full pl-12 pr-4 py-3 bg-white/5 border border-white/10 rounded-xl focus:outline-none focus:ring-1 focus:ring-rage-orange/50 focus:border-rage-orange/50 text-white placeholder-white/20 text-[15px] transition-all font-sans"
                            pattern="[0-9]{10}"
                            required
                        />
                    </div>

                    {/* Password */}
                    <div className="relative group">
                        <Lock size={18} strokeWidth={2} className="text-white/20 absolute left-4 top-1/2 -translate-y-1/2 group-focus-within:text-rage-orange transition-colors" />
                        <input
                            type={showPassword ? 'text' : 'password'}
                            placeholder="Password"
                            value={formData.password}
                            onChange={handleChange('password')}
                            className="w-full pl-12 pr-12 py-3 bg-white/5 border border-white/10 rounded-xl focus:outline-none focus:ring-1 focus:ring-rage-orange/50 focus:border-rage-orange/50 text-white placeholder-white/20 text-[15px] transition-all font-sans"
                            minLength={8}
                            required
                        />
                        <button
                            type="button"
                            onClick={() => setShowPassword(!showPassword)}
                            className="absolute right-4 top-1/2 -translate-y-1/2 text-white/20 hover:text-white transition-colors"
                        >
                            {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                        </button>
                    </div>

                    {/* UPI PIN */}
                    <div className="relative group">
                        <KeyRound size={18} strokeWidth={2} className="text-white/20 absolute left-4 top-1/2 -translate-y-1/2 group-focus-within:text-rage-orange transition-colors" />
                        <input
                            type={showPin ? 'text' : 'password'}
                            placeholder="UPI PIN (4-6 digits)"
                            value={formData.pin}
                            onChange={handleChange('pin')}
                            className="w-full pl-12 pr-12 py-3 bg-white/5 border border-white/10 rounded-xl focus:outline-none focus:ring-1 focus:ring-rage-orange/50 focus:border-rage-orange/50 text-white placeholder-white/20 text-[15px] transition-all font-sans"
                            pattern="[0-9]{4,6}"
                            maxLength={6}
                            required
                        />
                        <button
                            type="button"
                            onClick={() => setShowPin(!showPin)}
                            className="absolute right-4 top-1/2 -translate-y-1/2 text-white/20 hover:text-white transition-colors"
                        >
                            {showPin ? <EyeOff size={18} /> : <Eye size={18} />}
                        </button>
                    </div>

                    {/* Error Message */}
                    {error && (
                        <div className="bg-rage-error/10 border border-rage-error/20 text-rage-error text-[14px] p-4 rounded-xl flex items-center justify-center font-sans font-medium">
                            {error}
                        </div>
                    )}

                    {/* Signup Button */}
                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full h-14 bg-orange-gradient text-white font-sans font-semibold text-[16px] rounded-xl hover:shadow-glow hover:scale-[1.02] active:scale-[0.98] transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 mt-4"
                    >
                        {loading ? 'Creating Account...' : 'Create Account'}
                        {!loading && <ArrowRight size={18} strokeWidth={2.5} />}
                    </button>
                </form>

                {/* Login Link */}
                <div className="mt-8 text-center border-t border-white/5 pt-6">
                    <p className="text-white/40 font-sans text-[15px]">
                        Already have an account?{' '}
                        <button
                            onClick={onSwitchToLogin}
                            className="text-rage-orange font-semibold hover:text-rage-orange2 transition-colors ml-1"
                        >
                            Sign In
                        </button>
                    </p>
                </div>
            </div>
        </div>
    );
};

export default SignupPage;