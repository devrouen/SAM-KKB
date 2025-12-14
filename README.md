# KKB - Smart Expense Splitting System

A complete expense splitting solution with desktop and mobile apps using bidirectional QR code sync.

## System Architecture

- **Desktop App (PyQt5)**: Create groups, add members, generate QR codes, scan expenses from mobile
- **Mobile App (React Native/Expo)**: Scan group QR, add expenses on-the-go, generate QR codes for desktop

## Features

- **Two Modes**:
  - **Over Mode**: Allows overpayment with change tracking
  - **Exact Mode**: Requires exact payment amounts

- **Bidirectional QR Sync**:
  - Desktop generates QR with group data → Mobile scans to import
  - Mobile generates QR with expense data → Desktop scans to import

- **Smart Calculations**:
  - Personal items tracking
  - Split expenses among participants
  - Change holder management
  - Minimized settlement transactions

## Desktop App Setup

### Prerequisites
- Python 3.8 or higher
- Webcam (for scanning QR codes from mobile)

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python kkb.py
```

### Usage Flow

1. **Create a Group**:
   - Click "Create New Group"
   - Choose mode (Over or Exact)
   - Add group name

2. **Add Members**:
   - Go to Members tab
   - Add members manually or import from file

3. **Generate QR Code**:
   - Click "📱 Show QR Code" button
   - Scan with mobile app to transfer group data

4. **Add Expenses** (Two Options):
   - Option A: Add directly in desktop (Add Expense tab)
   - Option B: Add in mobile app, then scan QR back

5. **Scan Expenses from Mobile**:
   - Click "📷 Scan QR Code" button
   - Point camera at mobile app's expense QR code
   - Expense automatically imported

6. **View Summary**:
   - Check Breakdown tab for expense details
   - Check Summary tab for balances and settlements

## Mobile App Setup

See [kkb-mobile/README.md](./kkb-mobile/README.md) for mobile app setup instructions.

## Data Flow

```
Desktop App                           Mobile App
    │                                     │
    │  1. Create Group & Add Members     │
    │                                     │
    │  2. Generate Group QR Code ─────►  │
    │                                     │
    │                               3. Scan QR
    │                                     │
    │                               4. Add Expense
    │                                     │
    │                               5. Generate
    │                                  Expense QR
    │                                     │
    │  6. Scan Expense QR  ◄─────────────│
    │                                     │
    │  7. Calculate & Settle              │
    │                                     │
```

## Project Structure

```
KKB/
├── kkb.py                    # Desktop app (PyQt5)
├── requirements.txt          # Python dependencies
├── kkb_data.json            # Data storage
├── README.md                # This file
└── kkb-mobile/              # Mobile app
    ├── App.js
    ├── package.json
    ├── screens/
    │   ├── HomeScreen.js
    │   ├── QRScannerScreen.js
    │   ├── ExpenseFormScreen.js
    │   └── ShowQRScreen.js
    └── README.md
```

## Troubleshooting

### Desktop App

**Camera not working:**
- Ensure webcam is connected and not being used by another application
- Check camera permissions in system settings

**QR code not scanning:**
- Ensure good lighting
- Hold phone steady with QR code centered
- Try adjusting distance from camera

### Mobile App

**QR scanner not working:**
- Grant camera permissions when prompted
- Ensure QR code is clearly visible and well-lit
- Make sure you're scanning the correct QR type (group vs expense)

**Expense QR not generating:**
- Ensure all required fields are filled
- For Exact mode, verify payments equal total cost

## License

Educational project for SADM course.
