import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { QrCode } from 'lucide-react';
import TopNavBar from './components/layout/TopNavBar';
import BottomNavBar from './components/layout/BottomNavBar';
import SearchBar from './components/layout/SearchBar';
import BalanceCard from './components/home/BalanceCard';
import QuickActions from './components/home/QuickActions';
import PeopleCarousel from './components/home/PeopleCarousel';
import TransactionList from './components/home/TransactionList';
import PaymentInput from './components/payment/PaymentInput';
import MobileNumberInput from './components/payment/MobileNumberInput';
import UPIInput from './components/payment/UPIInput';
import BankTransferInput from './components/payment/BankTransferInput';
import SelfTransferPage from './components/payment/SelfTransferPage';
import PINEntry from './components/payment/PINEntry';
import TransactionReceipt from './components/success/TransactionReceipt';
import QRScanner from './components/qr/QRScanner';
import QRGenerator from './components/qr/QRGenerator';
import ManagePage from './components/pages/ManagePage';
import AccountPage from './components/pages/AccountPage';
import HistoryPage from './components/pages/HistoryPage';
import AddContactModal from './components/shared/AddContactModal';
import MITMAlert from './components/security/MITMAlert';
import LoginPage from './components/auth/LoginPage';
import SignupPage from './components/auth/SignupPage';
import FraudDashboard from './components/dashboard/FraudDashboard';
import * as authService from './utils/authService';
import { registerDevice } from './utils/api';

function App() {
    // Auth state
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [authScreen, setAuthScreen] = useState('login');

    // User data from API
    const [user, setUser] = useState(null);
    const [contacts, setContacts] = useState([]);
    const [transactions, setTransactions] = useState([]);
    const [loading, setLoading] = useState(true);

    // Screen routing
    const [screen, setScreen] = useState('home');
    const [activeTab, setActiveTab] = useState('home');
    const [selectedContact, setSelectedContact] = useState(null);
    const [searchQuery, setSearchQuery] = useState('');
    const [completedTransaction, setCompletedTransaction] = useState(null);
    const [mobilePaymentData, setMobilePaymentData] = useState(null);
    const [pinError, setPinError] = useState('');
    const [isProcessing, setIsProcessing] = useState(false);

    // Modal state
    const [showAddContact, setShowAddContact] = useState(false);

    // MITM Alert state
    const [mitmAlert, setMitmAlert] = useState({
        isOpen: false,
        attackerUpi: null,
        originalRecipient: null,
        blockedAmount: null
    });

    // Check auth on mount
    useEffect(() => {
        const checkAuth = async () => {
            if (authService.isAuthenticated()) {
                try {
                    await loadUserData();
                    setIsAuthenticated(true);
                } catch (err) {
                    console.error('Session expired:', err);
                    authService.logout();
                }
            }
            setLoading(false);
        };
        checkAuth();
    }, []);

    // Load user data from API
    const loadUserData = async () => {
        console.log('[rage] Loading user data...');
        const [userData, contactsData, transactionsData] = await Promise.all([
            authService.getMe(),
            authService.getContacts().catch(() => []),
            authService.getTransactionHistory().catch(() => [])
        ]);

        // Register device silently on load
        registerDevice().catch(err => console.warn('Device registration failed:', err));

        console.log('[rage] User:', userData.full_name);
        console.log('[rage] Contacts:', contactsData.length);
        console.log('[rage] Transactions:', transactionsData.length);

        setUser({
            id: userData.id,
            name: userData.full_name,
            email: userData.email,
            phone: userData.phone,
            upi: userData.wallet?.upi_id,
            balance: userData.wallet?.balance || 0,
            avatar: null
        });

        setContacts(contactsData.map(c => ({
            id: c.id,
            name: c.name,
            upi: c.upi_id,
            phone: c.phone,
            avatar: null,
            favorite: c.is_favorite
        })));

        setTransactions(transactionsData.map(tx => ({
            id: tx.id,
            contactName: tx.sender_upi === userData.wallet?.upi_id ?
                tx.receiver_upi : tx.sender_upi,
            upi: tx.sender_upi === userData.wallet?.upi_id ?
                tx.receiver_upi : tx.sender_upi,
            amount: tx.amount,
            type: tx.sender_upi === userData.wallet?.upi_id ? 'sent' : 'received',
            status: tx.status.toLowerCase(),
            note: tx.note || '',
            timestamp: tx.timestamp,
            upiRef: tx.reference_id
        })));
    };

    // Auth handlers
    const handleLogin = async (email, password) => {
        console.log('[rage] Logging in:', email);
        await authService.login(email, password);
        await loadUserData();
        setIsAuthenticated(true);
    };

    const handleSignup = async (formData) => {
        console.log('[rage] Signing up:', formData.email);
        await authService.signup(formData);
        await authService.login(formData.email, formData.password);
        await loadUserData();
        setIsAuthenticated(true);
    };

    const handleLogout = () => {
        console.log('[rage] Logging out');
        authService.logout();
        setIsAuthenticated(false);
        setUser(null);
        setContacts([]);
        setTransactions([]);
        setScreen('home');
    };

    // QR Scan Handler
    const handleQRScan = async (qrData) => {
        console.log('[rage] QR Scanned:', qrData);
        setSelectedContact({
            id: Date.now(),
            name: qrData.name || qrData.upi.split('@')[0],
            upi: qrData.upi,
            phone: '',
            avatar: null
        });
        setScreen('payment');
    };

    // Contact Click Handler
    const handleContactClick = (contact) => {
        console.log('[rage] Contact selected:', contact.name);
        setSelectedContact(contact);
        setScreen('payment');
    };

    // Quick Action Handler
    const handleQuickAction = (actionId) => {
        console.log('[rage] Quick action:', actionId);
        switch (actionId) {
            case 'mobile':
                setScreen('mobile-input');
                break;
            case 'upi':
                setScreen('upi-input');
                break;
            case 'bank':
                setScreen('bank-input');
                break;
            case 'self':
                setScreen('self-transfer');
                break;
            default:
                alert(`${actionId} feature coming soon!`);
        }
    };

    // Mobile Number Flow
    const handleMobileNumberNext = async (contactData) => {
        console.log('[rage] Mobile lookup:', contactData.phone);
        try {
            const wallet = await authService.lookupByPhone(contactData.phone.replace(/\D/g, ''));
            setSelectedContact({
                id: Date.now(),
                name: contactData.name || wallet.upi_id.split('@')[0],
                upi: wallet.upi_id,
                phone: contactData.phone,
                avatar: null
            });
            setScreen('payment');
        } catch (err) {
            alert('User not found with this phone number');
        }
    };

    // UPI Input Next
    const handleUPINext = (contactData) => {
        console.log('[rage] UPI verified:', contactData.upi);
        setSelectedContact({
            id: Date.now(),
            name: contactData.name,
            upi: contactData.upi,
            phone: contactData.phone,
            avatar: null
        });
        setScreen('payment');
    };

    // Bank Transfer Handler
    const handleBankTransfer = async (bankData) => {
        console.log('[rage] Bank transfer:', bankData);
        // Simulate bank transfer (create a transaction record)
        setCompletedTransaction({
            id: Date.now(),
            contactName: bankData.beneficiaryName,
            upi: `BANK-${bankData.ifsc}`,
            amount: bankData.amount,
            type: 'sent',
            status: 'success',
            note: `Bank transfer to ${bankData.accountNumber}`,
            timestamp: new Date().toISOString(),
            upiRef: `BANK${Date.now()}`
        });

        // Update balance locally (simulated)
        setUser(prev => ({
            ...prev,
            balance: prev.balance - bankData.amount
        }));

        setScreen('success');
    };

    // Payment Handler (triggers PIN entry)
    const handlePayment = (paymentData) => {
        console.log('[rage] Payment initiated:', paymentData.amount);
        setMobilePaymentData(paymentData);
        setScreen('pin-entry');
    };

    // PIN Submit Handler - Uses Protected Transfer with MITM Detection
    const handlePINSubmit = async (pin) => {
        setPinError('');
        setIsProcessing(true);
        console.log('[rage] Verifying PIN...');

        try {
            const pinResult = await authService.verifyPIN(pin);
            if (!pinResult.valid) {
                console.log('[rage] PIN invalid');
                setPinError('Incorrect PIN. Try again.');
                setIsProcessing(false);
                return;
            }

            console.log('[rage] PIN verified, initiating PROTECTED transfer...');

            // 🔮 Use protected transfer with phantom detection
            const result = await authService.protectedTransfer({
                amount: mobilePaymentData.amount,
                receiverUpiId: mobilePaymentData.recipient.upi,
                note: mobilePaymentData.note
            });
            console.log('[DEBUG] Full Result:', result);

            // 🚨 Check for MITM attack
            if (result.mitmDetected) {
                console.error('🔴 [rage] 🚨 MITM ATTACK DETECTED BY BACKEND!');
                console.warn('   Details:', {
                    attacker: result.attackerUpi,
                    intended: mobilePaymentData.recipient.upi,
                    amount: mobilePaymentData.amount
                });

                setMitmAlert({
                    isOpen: true,
                    attackerUpi: result.attackerUpi,
                    originalRecipient: mobilePaymentData.recipient.upi,
                    blockedAmount: mobilePaymentData.amount,
                    isBlockedTransaction: false // Not a blocked transaction, but an MITM
                });
                setScreen('home');
                setIsProcessing(false);
                return;
            }

            console.log('[rage] ✅ Protected transfer successful:', result.transaction?.reference_id);

            const newTransaction = {
                id: result.transaction.id,
                contactName: mobilePaymentData.recipient.name,
                upi: mobilePaymentData.recipient.upi,
                amount: result.transaction.amount,
                type: 'sent',
                status: 'success',
                note: mobilePaymentData.note,
                timestamp: result.transaction.timestamp,
                upiRef: result.transaction.reference_id
            };

            setTransactions([newTransaction, ...transactions]);
            setUser(prev => ({
                ...prev,
                balance: prev.balance - result.transaction.amount
            }));

            setCompletedTransaction({
                ...newTransaction,
                recipient: mobilePaymentData.recipient
            });

            setScreen('success');
        } catch (error) {
            console.error('[rage] Transfer failed:', error);

            // 🚨 Check if transaction was BLOCKED due to high fraud score
            if (error.blocked || error.detail?.blocked) {
                const blockDetails = error.detail || error;
                console.error('[rage] 🚨 TRANSACTION BLOCKED!', blockDetails);

                // Show fraud block alert (reuse MITM alert component with different message)
                setMitmAlert({
                    isOpen: true,
                    attackerUpi: null,
                    originalRecipient: mobilePaymentData.recipient.upi,
                    blockedAmount: mobilePaymentData.amount,
                    isBlockedTransaction: true,
                    fraudScore: blockDetails.fraud_score,
                    fraudCategory: blockDetails.category,
                    fraudReason: blockDetails.reason,
                    blockMessage: blockDetails.message || `Transaction blocked due to ${blockDetails.category} fraud risk (Score: ${blockDetails.fraud_score})`
                });
                setScreen('home');
                setIsProcessing(false);
                return;
            }

            setPinError(error.message || 'Payment failed. Please try again.');
        } finally {
            setIsProcessing(false);
        }
    };

    // PIN Cancel
    const handlePINCancel = () => {
        setScreen('payment');
        setPinError('');
    };

    // Add Contact Handler
    const handleAddContact = async (contactData) => {
        console.log('[rage] Adding contact:', contactData);
        await authService.addContact(contactData);
        await loadUserData(); // Refresh contacts
    };

    // Navigation Handlers
    const handleBackFromPayment = () => {
        setScreen('home');
        setSelectedContact(null);
    };

    const handleDone = async () => {
        setScreen('home');
        setSelectedContact(null);
        setCompletedTransaction(null);
        setMobilePaymentData(null);
        await loadUserData();
    };

    const handleSearch = (query) => {
        setSearchQuery(query);
    };

    // Tab Change Handler
    const handleTabChange = (tabId) => {
        setActiveTab(tabId);
        if (tabId === 'home') {
            setScreen('home');
        } else if (tabId === 'history') {
            setScreen('history');
        } else if (tabId === 'manage') {
            setScreen('manage');
        }
    };

    // Filter transactions
    const filteredTransactions = searchQuery
        ? transactions.filter(
            (t) =>
                t.contactName?.toLowerCase().includes(searchQuery.toLowerCase()) ||
                t.upi?.toLowerCase().includes(searchQuery.toLowerCase())
        )
        : transactions;

    // Loading state
    if (loading) {
        return (
            <div className="min-h-screen bg-rage-black flex items-center justify-center">
                <div className="text-center">
                    <div className="w-16 h-16 bg-rage-surface/80 backdrop-blur-xl border border-white/10 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-glow animate-pulse">
                        <span className="text-rage-orange font-bold text-2xl font-display">M</span>
                    </div>
                </div>
            </div>
        );
    }

    // Auth screens
    if (!isAuthenticated) {
        if (authScreen === 'signup') {
            return (
                <SignupPage
                    onSignup={handleSignup}
                    onSwitchToLogin={() => setAuthScreen('login')}
                />
            );
        }
        return (
            <LoginPage
                onLogin={handleLogin}
                onSwitchToSignup={() => setAuthScreen('signup')}
            />
        );
    }

    // Render screen
    const renderScreen = () => {
        let content;
        switch (screen) {
            case 'mobile-input':
                content = (
                    <MobileNumberInput
                        onBack={() => setScreen('home')}
                        onNext={handleMobileNumberNext}
                    />
                );
                break;

            case 'upi-input':
                content = (
                    <UPIInput
                        onBack={() => setScreen('home')}
                        onNext={handleUPINext}
                        onLookupUPI={authService.lookupByUPI}
                    />
                );
                break;

            case 'bank-input':
                content = (
                    <BankTransferInput
                        onBack={() => setScreen('home')}
                        onTransfer={handleBankTransfer}
                    />
                );
                break;

            case 'self-transfer':
                content = (
                    <SelfTransferPage
                        user={user}
                        onBack={() => setScreen('home')}
                    />
                );
                break;

            case 'payment':
                content = (
                    <PaymentInput
                        recipient={selectedContact}
                        onBack={handleBackFromPayment}
                        onPayment={handlePayment}
                        loading={false}
                    />
                );
                break;

            case 'pin-entry':
                content = (
                    <>
                        <PaymentInput
                            recipient={mobilePaymentData?.recipient}
                            onBack={handleBackFromPayment}
                            onPayment={handlePayment}
                            loading={isProcessing}
                        />
                        <PINEntry
                            onSubmit={handlePINSubmit}
                            onCancel={handlePINCancel}
                            error={pinError}
                        />
                    </>
                );
                break;

            case 'success':
                content = (
                    <TransactionReceipt
                        transaction={completedTransaction}
                        onDone={handleDone}
                    />
                );
                break;

            case 'qr-scan':
                content = (
                    <QRScanner
                        onClose={() => setScreen('home')}
                        onScan={handleQRScan}
                    />
                );
                break;

            case 'qr-generate':
                content = (
                    <QRGenerator
                        user={user}
                        onClose={() => setScreen(activeTab === 'manage' ? 'manage' : 'home')}
                    />
                );
                break;

            case 'account':
                content = (
                    <AccountPage
                        user={user}
                        transactions={transactions}
                        onBack={() => setScreen('home')}
                        onAddMoney={() => alert('Add Money feature coming soon!')}
                        onWithdraw={() => setScreen('bank-input')}
                    />
                );
                break;

            case 'history':
                content = (
                    <HistoryPage
                        transactions={transactions}
                        onBack={() => {
                            setScreen('home');
                            setActiveTab('home');
                        }}
                        onTransactionClick={(tx) => console.log('Transaction:', tx)}
                    />
                );
                break;

            case 'manage':
                content = (
                    <ManagePage
                        user={user}
                        onBack={() => {
                            setScreen('home');
                            setActiveTab('home');
                        }}
                        onShowQR={() => setScreen('qr-generate')}
                        onLogout={handleLogout}
                        onFraudDashboard={() => setScreen('fraud-dashboard')}
                    />
                );
                break;

            case 'fraud-dashboard':
                content = (
                    <FraudDashboard
                        onBack={() => setScreen('manage')}
                    />
                );
                break;

            case 'home':
            default:
                content = (
                    <div className="min-h-screen bg-rage-black">
                        <TopNavBar
                            user={user}
                            onProfileClick={() => handleTabChange('manage')}
                        />

                        <div className="rage-container pb-24 md:pb-4">
                            <BalanceCard
                                balance={user?.balance || 0}
                                onClick={() => setScreen('account')}
                            />
                            <QuickActions onActionClick={handleQuickAction} />

                            {/* QR Scanner Button */}
                            <div className="px-5 mb-4">
                                <button
                                    onClick={() => setScreen('qr-scan')}
                                    className="w-full bg-orange-gradient text-white rounded-2xl p-4 flex items-center justify-center gap-3 shadow-glow hover:scale-[1.02] active:scale-[0.98] transition-all touch-manipulation group overflow-hidden relative"
                                >
                                    <div className="absolute inset-0 bg-white/10 translate-y-full group-hover:translate-y-0 transition-transform duration-300" />
                                    <QrCode className="w-6 h-6 relative z-10" />
                                    <span className="font-bold font-display tracking-tight relative z-10">Scan any QR Code</span>
                                </button>
                            </div>

                            <SearchBar onSearch={handleSearch} />
                            <PeopleCarousel
                                contacts={contacts}
                                onContactClick={handleContactClick}
                                onAddContact={() => setShowAddContact(true)}
                            />
                            <TransactionList
                                transactions={filteredTransactions}
                                onTransactionClick={(t) => console.log('Transaction:', t)}
                            />
                        </div>

                        <BottomNavBar activeTab={activeTab} onTabChange={handleTabChange} />

                        {/* Add Contact Modal */}
                        <AddContactModal
                            isOpen={showAddContact}
                            onClose={() => setShowAddContact(false)}
                            onSubmit={handleAddContact}
                        />
                    </div>
                );
        }

        return (
            <motion.div
                key={screen}
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                transition={{ duration: 0.3, ease: 'easeOut' }}
                className="w-full h-full"
            >
                {content}
            </motion.div>
        );
    };

    return (
        <div className="bg-rage-black min-h-screen selection:bg-rage-orange/30">
            <AnimatePresence mode="wait">
                {renderScreen()}
            </AnimatePresence>
            {/* MITM Attack / Fraud Block Alert Modal */}
            <MITMAlert
                isOpen={mitmAlert.isOpen}
                onClose={() => setMitmAlert({ ...mitmAlert, isOpen: false })}
                attackerUpi={mitmAlert.attackerUpi}
                originalRecipient={mitmAlert.originalRecipient}
                blockedAmount={mitmAlert.blockedAmount}
                isBlockedTransaction={mitmAlert.isBlockedTransaction}
                fraudScore={mitmAlert.fraudScore}
                fraudCategory={mitmAlert.fraudCategory}
                fraudReason={mitmAlert.fraudReason}
                blockMessage={mitmAlert.blockMessage}
            />
        </div>
    );
}

export default App;