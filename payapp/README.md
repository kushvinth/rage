# Google Pay Mock App 🎨

A pixel-perfect Google Pay clone built with React and Vite for hackathon fraud detection demos. This app replicates the authentic GPay UI/UX while functioning as a mock banking interface.

## ✨ Features

- **Authentic GPay UI**: Matches Google Pay's design system with exact colors, typography, and layouts
- **Complete Payment Flow**: From contact selection to success animation
- **Animated Components**: Smooth transitions, button animations, and success checkmark
- **Responsive Design**: Mobile-first with tablet and desktop support
- **Mock Data System**: Pre-populated contacts and transaction history
- **Android Emulator Ready**: Works seamlessly in WebView with proper proxy configuration

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ installed
- npm or yarn package manager

### Installation

```bash
# Navigate to project directory
cd gpay-mock-app

# Install dependencies (already done)
npm install

# Start development server
npm run dev
```

The app will be available at: **http://localhost:3000**

### For Android Emulator

1. **Configure Proxy** in emulator settings:
   - Host: `10.0.2.2`
   - Port: `5000` (your fraud detection proxy)

2. **Access the app**:
   - URL: `http://10.0.2.2:3000`

## 📱 User Flows

### Flow 1: Quick Send to Contact
1. Click a contact from the "People" carousel
2. Enter amount and optional note
3. Click "Pay" button
4. See animated success screen
5. Transaction appears in history

### Flow 2: Send via Quick Actions
1. Click "To mobile number" or "To UPI ID"
2. Follow payment flow as above

### Flow 3: Search Contact
1. Use search bar to find a contact
2. Click from results
3. Complete payment

## 🎨 Design System

### Colors
- **Primary Blue**: `#1A73E8` (GPay brand color)
- **Success Green**: `#1E8E3E`
- **Error Red**: `#D93025`
- **Background**: White with light gray cards

### Typography
- **Font**: Roboto (Google's standard)
- **Sizes**: 12px (labels) to 64px (amount input)

### Components
All components follow Material Design principles with:
- 48px minimum touch targets
- 8px grid system
- Subtle shadows and elevations
- Smooth 200-300ms transitions

## 🔌 API Integration

The app sends payment requests to your backend:

### Endpoint
```
POST http://localhost:8000/transfer
(or http://10.0.2.2:8000 for emulator)
```

### Payload Format
```json
{
  "amount": 5000,
  "payee": {
    "name": "Rahul Sharma",
    "upi": "rahul@paytm",
    "phone": "+91 98765 43210"
  },
  "sender": {
    "upi": "yourname@gpay",
    "device": "DEMO_DEVICE_001"
  },
  "note": "Lunch payment",
  "timestamp": "2026-01-09T14:30:00.000Z",
  "metadata": {
    "platform": "web",
    "version": "1.0.0",
    "ip": "192.168.1.100"
  }
}
```

### Headers
```json
{
  "Content-Type": "application/json",
  "X-GPay-Client-Version": "1.0.0",
  "X-Device-ID": "DEMO_DEVICE_001",
  "X-Platform": "web",
  "X-Session-Token": "mock-gpay-session-xyz"
}
```

### Demo Mode
If the backend is not running, the app gracefully falls back to demo mode and simulates successful payments locally.

## 📂 Project Structure

```
gpay-mock-app/
├── src/
│   ├── components/
│   │   ├── shared/          # Reusable components
│   │   │   ├── Avatar.jsx
│   │   │   ├── Button.jsx
│   │   │   ├── Card.jsx
│   │   │   └── StatusBadge.jsx
│   │   ├── layout/          # App layout
│   │   │   ├── TopNavBar.jsx
│   │   │   ├── BottomNavBar.jsx
│   │   │   └── SearchBar.jsx
│   │   ├── home/            # Home screen
│   │   │   ├── BalanceCard.jsx
│   │   │   ├── QuickActions.jsx
│   │   │   ├── PeopleCarousel.jsx
│   │   │   └── TransactionList.jsx
│   │   ├── payment/         # Payment flow
│   │   │   ├── PaymentInput.jsx
│   │   │   ├── RecipientHeader.jsx
│   │   │   ├── PaymentMethod.jsx
│   │   │   └── PayButton.jsx
│   │   └── success/         # Success screen
│   │       ├── SuccessAnimation.jsx
│   │       └── TransactionReceipt.jsx
│   ├── hooks/
│   │   └── usePayment.js    # Payment state management
│   ├── utils/
│   │   ├── mockData.js      # Mock contacts & transactions
│   │   ├── formatCurrency.js
│   │   ├── environment.js
│   │   └── api.js           # Backend communication
│   ├── styles/
│   │   ├── gpay-theme.css
│   │   └── animations.css
│   ├── App.jsx              # Main app component
│   ├── main.jsx             # Entry point
│   └── index.css            # Global styles
├── index.html
├── package.json
├── vite.config.js
└── tailwind.config.js
```

## 🛠️ Build Commands

```bash
# Development
npm run dev              # Start dev server on port 3000

# Production
npm run build            # Build for production
npm run preview          # Preview production build
```

## 🧪 Testing in Browser

1. Open `http://localhost:3000`
2. Click on any contact in the carousel
3. Enter an amount (e.g., 500)
4. Add an optional note
5. Click "Pay ₹500"
6. See the animated success screen
7. Check transaction appears in history

## 📱 Testing in Android Emulator

### Option 1: Simple HTML WebView

Create a basic Android app with WebView:

```kotlin
// MainActivity.kt
webView.settings.javaScriptEnabled = true
webView.loadUrl("http://10.0.2.2:3000")
```

### Option 2: Browser in Emulator

1. Open Chrome/Browser in emulator
2. Navigate to `http://10.0.2.2:3000`
3. Set proxy in emulator WiFi settings to `10.0.2.2:5000`

## 🎯 Demo Scenarios

### Scenario 1: Safe Transfer
- Contact: Rahul Sharma
- Amount: ₹500
- Expected: Success

### Scenario 2: Large Amount
- Contact: Any
- Amount: ₹50,000
- Expected: Proxy may flag/modify (if backend active)

### Scenario 3: Multiple Transactions
- Send multiple payments
- Verify all appear in transaction history
- Check timestamps and status badges

## ⚙️ Configuration

### Change API Endpoint
Edit `src/utils/environment.js`:
```js
export const getApiBaseUrl = () => {
  return 'http://your-backend:8000';
};
```

### Modify Mock Data
Edit `src/utils/mockData.js` to add more contacts or transactions.

### Customize Colors
Edit `tailwind.config.js` to change the GPay color scheme.

## 🐛 Troubleshooting

### App doesn't load in browser
- Check if port 3000 is available
- Try `npm run dev` again
- Check console for errors

### Can't access from emulator
- Verify emulator is running
- Use `10.0.2.2` instead of `localhost`
- Check emulator WiFi is enabled

### Payments not reaching backend
- Verify backend is running on port 8000
- Check CORS settings on backend
- Look at Network tab in DevTools

### Animations not smooth
- Clear browser cache
- Disable browser extensions
- Check if hardware acceleration is enabled

## 📄 License

MIT License - Built for hackathon demo purposes

## 🙏 Acknowledgments

- Google Pay for design inspiration
- Tailwind CSS for styling utilities
- Lucide React for beautiful icons
- Framer Motion for animations (optional enhancement)

---

**Made for Hackathon 🚀** - A pixel-perfect GPay clone demonstrating fraud detection workflows
