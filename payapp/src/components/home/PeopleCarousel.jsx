import React from 'react';
import { UserPlus } from 'lucide-react';
import Avatar from '../shared/Avatar';

/**
 * PeopleCarousel component - Horizontal scrolling contacts
 * Now with working "Add people" button
 */
const PeopleCarousel = ({ contacts = [], onContactClick, onAddContact }) => {
    return (
        <div className="py-6">
            {/* Section Header */}
            <div className="px-5 mb-4 flex items-center justify-between">
                <h2 className="text-xs uppercase text-rage-gray font-bold tracking-[0.2em]">
                    Contacts
                </h2>
                <div className="h-px flex-1 bg-white/5 ml-4" />
            </div>

            {/* Carousel */}
            <div className="overflow-x-auto no-scrollbar">
                <div className="flex gap-5 px-5 pb-2">
                    {/* Add People Button - First */}
                    <button
                        onClick={onAddContact}
                        className="flex flex-col items-center gap-3 flex-shrink-0 touch-manipulation group"
                    >
                        <div className="w-16 h-16 rounded-2xl border-2 border-dashed border-rage-orange/30 flex items-center justify-center bg-rage-orange/5 group-hover:bg-rage-orange/10 group-hover:border-rage-orange group-active:scale-95 transition-all duration-300">
                            <UserPlus className="w-6 h-6 text-rage-orange" />
                        </div>
                        <span className="text-xs text-center text-rage-orange font-bold uppercase tracking-wide">
                            Add
                        </span>
                    </button>

                    {/* Favorite Contacts */}
                    {contacts.filter(c => c.favorite).map((contact) => (
                        <button
                            key={contact.id}
                            onClick={() => onContactClick?.(contact)}
                            className="flex flex-col items-center gap-3 flex-shrink-0 touch-manipulation group"
                        >
                            <div className="relative">
                                <Avatar name={contact.name} avatar={contact.avatar} size="lg" className="ring-2 ring-rage-orange/20 group-hover:ring-rage-orange transition-all duration-300" />
                                <div className="absolute -top-1 -right-1 w-3 h-3 bg-rage-orange rounded-full border-2 border-rage-black shadow-glow" />
                            </div>
                            <span className="text-xs text-center text-rage-gray group-hover:text-white font-medium max-w-[64px] truncate transition-colors">
                                {contact.name.split(' ')[0]}
                            </span>
                        </button>
                    ))}

                    {/* Non-favorite Contacts */}
                    {contacts.filter(c => !c.favorite).map((contact) => (
                        <button
                            key={contact.id}
                            onClick={() => onContactClick?.(contact)}
                            className="flex flex-col items-center gap-3 flex-shrink-0 touch-manipulation group"
                        >
                            <Avatar name={contact.name} avatar={contact.avatar} size="lg" className="ring-2 ring-transparent group-hover:ring-white/20 transition-all duration-300" />
                            <span className="text-xs text-center text-rage-gray group-hover:text-white font-medium max-w-[64px] truncate transition-colors">
                                {contact.name.split(' ')[0]}
                            </span>
                        </button>
                    ))}

                    {/* Empty State */}
                    {contacts.length === 0 && (
                        <div className="flex items-center justify-center text-rage-gray/30 text-sm pl-4 font-medium italic">
                            No contacts found
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default PeopleCarousel;