import React, { useState } from 'react';
import { X, User, Phone, AtSign, Star, AlertCircle } from 'lucide-react';
import Button from '../shared/Button';

/**
 * AddContactModal component - Modal to add a new contact
 */
const AddContactModal = ({ isOpen, onClose, onSubmit }) => {
    const [formData, setFormData] = useState({
        name: '',
        phone: '',
        upi_id: '',
        is_favorite: false
    });
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    if (!isOpen) return null;

    const handleChange = (field) => (e) => {
        let value = e.target.value;
        if (field === 'phone') {
            value = value.replace(/\D/g, '').slice(0, 10);
        }
        setFormData({ ...formData, [field]: value });
        setError('');
    };

    const handleSubmit = async () => {
        if (!formData.name.trim()) {
            setError('Name is required');
            return;
        }
        if (!formData.upi_id || !formData.upi_id.includes('@')) {
            setError('Valid UPI ID is required (e.g., user@rage)');
            return;
        }

        setLoading(true);
        try {
            await onSubmit(formData);
            setFormData({ name: '', phone: '', upi_id: '', is_favorite: false });
            onClose();
        } catch (err) {
            setError(err.message || 'Failed to add secure contact');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-[100] flex items-end sm:items-center justify-center p-4">
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-rage-black/60 backdrop-blur-md animate-fade-in"
                onClick={onClose}
            />

            {/* Modal */}
            <div className="relative glass-card w-full sm:w-[400px] rounded-[32px] max-h-[90vh] overflow-hidden animate-slide-up border border-white/10 flex flex-col">
                {/* Header */}
                <div className="bg-white/5 border-b border-white/5 p-6 flex items-center justify-between">
                    <h2 className="text-xl font-display font-bold text-white tracking-tight">Add Secure Contact</h2>
                    <button
                        onClick={onClose}
                        className="p-2 -mr-2 rounded-xl bg-white/5 hover:bg-white/10 transition-all"
                    >
                        <X className="w-5 h-5 text-rage-gray" />
                    </button>
                </div>

                {/* Form */}
                <div className="p-6 space-y-6 overflow-y-auto">
                    {/* Name */}
                    <div className="space-y-2">
                        <label className="flex items-center gap-2 text-[10px] font-bold text-rage-gray/50 uppercase tracking-[0.2em] ml-1">
                            <User className="w-3.5 h-3.5" />
                            Full Name
                        </label>
                        <input
                            type="text"
                            value={formData.name}
                            onChange={handleChange('name')}
                            placeholder="Enter contact name"
                            className="w-full px-5 py-4 bg-white/5 border border-white/5 rounded-2xl text-white font-medium placeholder-rage-gray/20 outline-none focus:border-rage-orange/30 transition-all"
                        />
                    </div>

                    {/* Phone (Optional) */}
                    <div className="space-y-2">
                        <label className="flex items-center gap-2 text-[10px] font-bold text-rage-gray/50 uppercase tracking-[0.2em] ml-1">
                            <Phone className="w-3.5 h-3.5" />
                            Phone Number
                        </label>
                        <input
                            type="tel"
                            value={formData.phone}
                            onChange={handleChange('phone')}
                            placeholder="10-digit mobile (optional)"
                            maxLength={10}
                            className="w-full px-5 py-4 bg-white/5 border border-white/5 rounded-2xl text-white font-medium placeholder-rage-gray/20 outline-none focus:border-rage-orange/30 transition-all"
                        />
                    </div>

                    {/* UPI ID */}
                    <div className="space-y-2">
                        <label className="flex items-center gap-2 text-[10px] font-bold text-rage-orange/50 uppercase tracking-[0.2em] ml-1">
                            <AtSign className="w-3.5 h-3.5" />
                            rage UPI ID
                        </label>
                        <input
                            type="text"
                            value={formData.upi_id}
                            onChange={handleChange('upi_id')}
                            placeholder="e.g. secure@rage"
                            className="w-full px-5 py-4 bg-white/5 border border-rage-orange/20 rounded-2xl text-white font-bold font-mono text-sm placeholder-rage-gray/20 outline-none focus:border-rage-orange/40 transition-all"
                        />
                    </div>

                    {/* Favorite Toggle */}
                    <button
                        type="button"
                        onClick={() => setFormData({ ...formData, is_favorite: !formData.is_favorite })}
                        className={`w-full p-4 rounded-2xl border flex items-center gap-4 transition-all duration-300 ${formData.is_favorite
                            ? 'bg-orange-gradient border-transparent shadow-glow'
                            : 'bg-white/5 border-white/5'
                            }`}
                    >
                        <div className={`w-10 h-10 rounded-xl flex items-center justify-center transition-all ${formData.is_favorite ? 'bg-white/20' : 'bg-white/5'}`}>
                            <Star
                                className={`w-5 h-5 transition-all ${formData.is_favorite ? 'text-white fill-white' : 'text-rage-gray/30'
                                    }`}
                            />
                        </div>
                        <span className={`text-sm font-bold tracking-tight ${formData.is_favorite ? 'text-white' : 'text-rage-gray'}`}>
                            {formData.is_favorite ? 'Trusted Favorite' : 'Mark as Trusted Contact'}
                        </span>
                    </button>

                    {/* Error */}
                    {error && (
                        <div className="bg-rage-error/10 text-rage-error px-5 py-4 rounded-2xl flex items-center gap-3 border border-rage-error/20 animate-shake">
                            <AlertCircle className="w-5 h-5" />
                            <span className="text-xs font-bold uppercase tracking-tight">{error}</span>
                        </div>
                    )}
                </div>

                {/* Actions */}
                <div className="p-6 bg-white/5 border-t border-white/5 flex gap-4">
                    <button
                        onClick={onClose}
                        className="flex-1 py-4 bg-white/5 hover:bg-white/10 text-rage-gray font-bold text-xs uppercase tracking-widest rounded-2xl transition-all"
                    >
                        Cancel
                    </button>
                    <button
                        onClick={handleSubmit}
                        disabled={loading}
                        className="flex-[1.5] py-4 bg-orange-gradient text-white font-bold text-xs uppercase tracking-widest rounded-2xl shadow-glow hover:scale-[1.02] active:scale-[0.98] transition-all disabled:opacity-50"
                    >
                        {loading ? 'Securing...' : 'Add Contact'}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default AddContactModal;