import React, { useState } from 'react';
import { Search, X } from 'lucide-react';

/**
 * SearchBar component - Search contacts and transactions
 * @param {function} onSearch - Search handler
 * @param {string} placeholder - Placeholder text
 */
const SearchBar = ({ onSearch, placeholder = 'Pay by name, phone or UPI' }) => {
    const [searchValue, setSearchValue] = useState('');
    const [isFocused, setIsFocused] = useState(false);

    const handleChange = (e) => {
        const value = e.target.value;
        setSearchValue(value);
        onSearch?.(value);
    };

    const handleClear = () => {
        setSearchValue('');
        onSearch?.('');
    };

    return (
        <div className="px-5 py-2">
            <div
                className={`flex items-center gap-3.5 bg-white/5 backdrop-blur-md rounded-2xl h-14 px-5 transition-all duration-300 border border-white/5 ${isFocused ? 'bg-white/10 border-rage-orange/30 shadow-glow' : ''
                    }`}
            >
                <Search size={18} strokeWidth={2} className={`transition-colors duration-300 ${isFocused ? 'text-rage-orange' : 'text-white/20'}`} />

                <input
                    type="text"
                    value={searchValue}
                    onChange={handleChange}
                    onFocus={() => setIsFocused(true)}
                    onBlur={() => setIsFocused(false)}
                    placeholder={placeholder}
                    className="flex-1 bg-transparent text-[15px] font-sans font-medium text-white placeholder-white/20 outline-none"
                />

                {searchValue && (
                    <button
                        onClick={handleClear}
                        className="p-1.5 rounded-xl bg-white/5 hover:bg-white/10 active:scale-95 transition-all"
                        aria-label="Clear search"
                    >
                        <X size={16} strokeWidth={2} className="text-white/40" />
                    </button>
                )}
            </div>
        </div>
    );
};

export default SearchBar;