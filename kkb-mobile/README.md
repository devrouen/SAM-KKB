# KKB Mobile App

React Native mobile app for KKB expense splitting system with QR code integration.

## Prerequisites

- Node.js 16+ and npm
- Expo CLI
- Android device/emulator or iOS device/simulator
- Physical device recommended for camera features

## Installation

1. Install dependencies:
```bash
npm install
```

2. Install Expo CLI globally (if not already installed):
```bash
npm install -g expo-cli
```

## Running the App

### Development with Expo Go

1. Start the development server:
```bash
npm start
```

2. Scan the QR code with:
   - **Android**: Expo Go app
   - **iOS**: Camera app (opens in Expo Go)

### Running on Emulator

**Android:**
```bash
npm run android
```

**iOS (Mac only):**
```bash
npm run ios
```

## Usage Instructions

### 1. Initial Setup

1. **Open the app** on your mobile device
2. **Scan Group QR Code**:
   - Tap "📷 Scan Group QR Code"
   - Point camera at QR code from desktop app
   - Wait for confirmation
   - Group data is now loaded

### 2. Adding an Expense

1. **From home screen**, tap "Add Expense"
2. **Fill in expense details**:
   - Title (e.g., "Dinner at Restaurant")
   - Total Cost (e.g., 500.00)

3. **Select who paid**:
   - Toggle switches for payers
   - Enter amounts paid by each person
   - For **Exact mode**: Total must match expense cost
   - For **Over mode**: Can pay more (change tracked)

4. **Choose change holder** (Over mode with multiple payers):
   - Select who will hold the change

5. **Select participants**:
   - Toggle who should split the expense

6. **Add personal items** (optional):
   - Select member
   - Enter item name and cost
   - Tap "Add Item"
   - Personal items are deducted before splitting

7. **Generate QR Code**:
   - Tap "Generate QR Code"
   - QR code is displayed

### 3. Transferring Expense to Desktop

1. **Keep QR code screen open**
2. **On desktop app**:
   - Click "📷 Scan QR Code"
   - Point camera at mobile screen
   - Expense automatically imported

### 4. Managing Groups

- **Clear Group**: Removes current group data
- **Scan New Group**: Replaces current group with new one

## Features

### QR Code Scanner
- Scans group setup QR codes from desktop
- Validates QR code format
- Stores group data locally

### Expense Form
- **All desktop features available**:
  - Multiple payers support
  - Personal items tracking
  - Participant selection
  - Change holder (Over mode)
  - Real-time balance calculation (Exact mode)

### QR Code Generation
- Generates expense QR codes
- Displays expense summary
- Ready for desktop scanning

### Data Storage
- Uses AsyncStorage for persistence
- Group data survives app restarts
- Can clear data when needed

## Screens

### Home Screen
- View current group info
- Access expense form
- Scan new group QR
- Clear current group

### QR Scanner Screen
- Camera view with overlay
- Real-time QR detection
- Validation and error handling

### Expense Form Screen
- Comprehensive expense input
- Dynamic form based on mode
- Validation and balance checking

### Show QR Screen
- Large QR code display
- Expense details summary
- Easy return to home

## Troubleshooting

### Camera Permission Issues
- Go to device Settings → Apps → KKB Mobile → Permissions
- Enable Camera permission

### QR Code Not Scanning
- Ensure good lighting
- Hold device steady
- Check if scanning correct QR type
- Try moving closer/farther

### Expense Not Validating
- **Exact mode**: Check total paid equals expense cost
- Verify at least one payer selected
- Ensure at least one participant selected
- Check all amounts are valid numbers

### App Crashes
- Clear app data and restart
- Reinstall: `expo start --clear`
- Check Expo Go is updated

## Development Notes

### Project Structure
```
kkb-mobile/
├── App.js                      # Navigation setup
├── package.json                # Dependencies
├── app.json                    # Expo config
└── screens/
    ├── HomeScreen.js           # Main screen
    ├── QRScannerScreen.js      # QR scanning
    ├── ExpenseFormScreen.js    # Expense input
    └── ShowQRScreen.js         # QR display
```

### Key Dependencies
- **expo-barcode-scanner**: QR code scanning
- **react-native-qrcode-svg**: QR code generation
- **@react-navigation/stack**: Screen navigation
- **@react-native-async-storage/async-storage**: Local storage

### Data Format

**Group QR Code:**
```json
{
  "type": "group_setup",
  "group_id": "uuid",
  "group_name": "Trip to Baguio",
  "mode": "Over",
  "members": [
    {"id": "uuid", "name": "John"},
    {"id": "uuid", "name": "Jane"}
  ]
}
```

**Expense QR Code:**
```json
{
  "type": "expense",
  "group_id": "uuid",
  "expense": {
    "id": "uuid",
    "title": "Dinner",
    "total_cost": 500.00,
    "paid_by": [{"member_id": "uuid", "amount": 500.00}],
    "shared_among": ["uuid", "uuid"],
    "personal_items": [],
    "change_returns": [],
    "change_holder": null
  }
}
```

## Building for Production

### Android APK
```bash
expo build:android
```

### iOS IPA
```bash
expo build:ios
```

## Support

For issues or questions, refer to main README.md or contact the development team.
