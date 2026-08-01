import React, { useState } from 'react';
import { ArrowRight, Eye, EyeOff, Mail, Lock } from 'lucide-react';
import Button from '../shared/Button';

/**
 * LoginPage component
 */
const LoginPage = ({ onLogin, onSwitchToSignup }) => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            await onLogin(email, password);
        } catch (err) {
            setError(err.message || 'Login failed');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-rage-gradient flex flex-col items-center justify-center p-6 relative overflow-hidden">
            {/* Background Ambient Glow */}
            <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-96 h-96 bg-rage-orange/20 rounded-full blur-[100px] pointer-events-none" />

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

            {/* Login Card */}
            <div className="w-full max-w-md glass-card rounded-3xl p-8 relative z-10 border border-white/5 mt-6">
                <h2 className="text-[24px] font-semibold text-white mb-8 text-center font-sans tracking-tight">Welcome Back</h2>

                <form onSubmit={handleSubmit} className="space-y-6">
                    {/* Email Field */}
                    <div className="relative group">
                        <Mail size={18} strokeWidth={2} className="text-white/20 absolute left-4 top-1/2 -translate-y-1/2 group-focus-within:text-rage-orange transition-colors" />
                        <input
                            type="email"
                            placeholder="Email address"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            className="w-full pl-12 pr-4 py-4 bg-white/5 border border-white/10 rounded-xl focus:outline-none focus:ring-1 focus:ring-rage-orange/50 focus:border-rage-orange/50 text-white placeholder-white/20 text-[15px] transition-all font-sans"
                            required
                        />
                    </div>

                    {/* Password Field */}
                    <div className="relative group">
                        <Lock size={18} strokeWidth={2} className="text-white/20 absolute left-4 top-1/2 -translate-y-1/2 group-focus-within:text-rage-orange transition-colors" />
                        <input
                            type={showPassword ? 'text' : 'password'}
                            placeholder="Password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            className="w-full pl-12 pr-12 py-4 bg-white/5 border border-white/10 rounded-xl focus:outline-none focus:ring-1 focus:ring-rage-orange/50 focus:border-rage-orange/50 text-white placeholder-white/20 text-[15px] transition-all font-sans"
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

                    {/* Error Message */}
                    {error && (
                        <div className="bg-rage-error/10 border border-rage-error/20 text-rage-error text-[14px] p-4 rounded-xl flex items-center justify-center font-sans font-medium">
                            {error}
                        </div>
                    )}

                    {/* Login Button */}
                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full h-14 bg-orange-gradient text-white font-sans font-semibold text-[16px] rounded-xl hover:shadow-glow hover:scale-[1.02] active:scale-[0.98] transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                    >
                        {loading ? 'Signing in...' : 'Sign In'}
                        {!loading && <ArrowRight size={18} strokeWidth={2.5} />}
                    </button>
                </form>

                {/* Sign Up Link */}
                <div className="mt-8 text-center border-t border-white/5 pt-6">
                    <p className="text-white/40 font-sans text-[15px]">
                        Don't have an account?{' '}
                        <button
                            onClick={onSwitchToSignup}
                            className="text-rage-orange font-semibold hover:text-rage-orange2 transition-colors ml-1"
                        >
                            Create Account
                        </button>
                    </p>
                </div>
            </div>
        </div>
    );
};

export default LoginPage;