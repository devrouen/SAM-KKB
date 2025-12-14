# KKB Quick Start Guide

Get both desktop and mobile apps running in minutes!

## Step 1: Desktop App Setup (5 minutes)

1. **Install Python dependencies:**
```bash
cd C:\Users\User\Documents\4th-Year-FirstSem\SADM\KKB
pip install -r requirements.txt
```

2. **Run the desktop app:**
```bash
python kkb.py
```

3. **Create your first group:**
   - Click "Create New Group"
   - Name it (e.g., "Weekend Trip")
   - Choose mode (Over or Exact)
   - Click OK

4. **Add members:**
   - Go to "Members" tab
   - Add members one by one, or
   - Click "Import from Text/File" for bulk import

## Step 2: Mobile App Setup (5 minutes)

1. **Navigate to mobile folder:**
```bash
cd kkb-mobile
```

2. **Install dependencies:**
```bash
npm install
```

3. **Install Expo Go on your phone:**
   - Android: [Play Store](https://play.google.com/store/apps/details?id=host.exp.exponent)
   - iOS: [App Store](https://apps.apple.com/app/expo-go/id982107779)

4. **Start the development server:**
```bash
npm start
```

5. **Open on your phone:**
   - Scan the QR code displayed in terminal/browser
   - App will open in Expo Go

## Step 3: Connect Desktop & Mobile (2 minutes)

### Transfer Group to Mobile

1. **On Desktop:**
   - Make sure members are added
   - Click "📱 Show QR Code" button
   - QR code will display

2. **On Mobile:**
   - Tap "📷 Scan Group QR Code"
   - Point camera at desktop QR code
   - Wait for "Success" message

✅ **Your mobile app now has the group data!**

## Step 4: Add Expense on Mobile (3 minutes)

1. **On Mobile:**
   - Tap "Add Expense"
   - Fill in details:
     - Title: "Lunch"
     - Total Cost: 500
   - Select who paid (toggle switches)
   - Enter amounts
   - Toggle participants
   - Add personal items if needed
   - Tap "Generate QR Code"

2. **Keep the QR code screen open**

## Step 5: Import Expense to Desktop (1 minute)

1. **On Desktop:**
   - Click "📷 Scan QR Code" button
   - Point webcam at mobile screen
   - Expense automatically imports!

2. **View the expense:**
   - Go to "Breakdown" tab (see details)
   - Go to "Summary" tab (see balances and settlements)

## Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    DESKTOP APP (PyQt5)                       │
│                                                              │
│  1. Create Group                                            │
│  2. Add Members                                             │
│  3. Click "📱 Show QR Code"                                 │
│     ┌──────────────┐                                        │
│     │  [QR CODE]   │                                        │
│     │  Group Data  │                                        │
│     └──────────────┘                                        │
│            │                                                 │
│            │ Scan with mobile                               │
│            ▼                                                 │
└────────────┼─────────────────────────────────────────────────┘
             │
             │
┌────────────┼─────────────────────────────────────────────────┐
│            │         MOBILE APP (React Native)              │
│            ▼                                                 │
│  4. Scan Group QR Code                                      │
│  5. Group loaded! Add Expense:                              │
│     - Title, Cost                                           │
│     - Who paid, amounts                                     │
│     - Participants                                          │
│     - Personal items                                        │
│  6. Generate Expense QR Code                                │
│     ┌──────────────┐                                        │
│     │  [QR CODE]   │                                        │
│     │ Expense Data │                                        │
│     └──────────────┘                                        │
│            │                                                 │
│            │ Scan with desktop                              │
│            ▼                                                 │
└────────────┼─────────────────────────────────────────────────┘
             │
             │
┌────────────┼─────────────────────────────────────────────────┐
│            ▼         DESKTOP APP (PyQt5)                    │
│                                                              │
│  7. Click "📷 Scan QR Code"                                 │
│  8. Expense imported!                                       │
│  9. View Breakdown & Summary                                │
│     - See all expenses                                      │
│     - Check balances                                        │
│     - Get settlement suggestions                            │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Testing Checklist

- [ ] Desktop app launches
- [ ] Can create a group
- [ ] Can add members
- [ ] Desktop shows group QR code
- [ ] Mobile app launches in Expo Go
- [ ] Mobile can scan group QR
- [ ] Mobile shows group data correctly
- [ ] Can add expense on mobile
- [ ] Mobile generates expense QR
- [ ] Desktop can scan expense QR
- [ ] Expense appears in Breakdown tab
- [ ] Summary shows correct balances
- [ ] Settlements calculated correctly

## Common Issues & Solutions

### Desktop App

**"ModuleNotFoundError: No module named 'qrcode'"**
```bash
pip install qrcode Pillow opencv-python PyQt5
```

**Camera not working:**
- Check if webcam is connected
- Close other apps using camera (Zoom, Teams, etc.)
- Try running as administrator

### Mobile App

**"Command not found: expo"**
```bash
npm install -g expo-cli
```

**QR code in terminal not displaying:**
- Open browser: http://localhost:19002
- Or run: `npm start --tunnel`

**"Camera permission denied"**
- Go to phone Settings → Apps → Expo Go → Permissions
- Enable Camera

**Mobile can't connect:**
- Ensure phone and computer on same WiFi
- Try: `npm start --tunnel`

## Next Steps

1. **Add more expenses** on mobile
2. **Track change returns** (Over mode)
3. **Export data** from desktop
4. **Settle up** based on suggestions

## Tips for Best Experience

- Use **good lighting** for QR scanning
- Hold devices **steady** when scanning
- For **Exact mode**: Double-check amounts match total
- For **Over mode**: Track who holds change
- **Personal items** reduce shared cost automatically
- Desktop **Breakdown tab** shows change returns
- **Summary tab** minimizes transactions

## Need Help?

- Check main README.md for detailed documentation
- Check mobile README.md for mobile-specific info
- Review troubleshooting sections
- Check console/terminal for error messages

---

**Happy Splitting! 💰📱💻**
