# AILEX — Android App Development Guide

## 3 App Platforms Generated

All apps target the **Guardie Anti Usura** use case as a reference implementation.
Replace content/design tokens for any other project.

---

## 1. PWA (Progressive Web App)

**Files:** `guardie-anti-usura-pwa/`

The fastest path to an Android app. The existing website becomes installable.

### Setup
```bash
# 1. Copy files to your web server root
cp manifest.json /your/server/
cp service-worker.js /your/server/
# Create icons (see below)

# 2. Add to <head> of HTML
#    Copy content from pwa-integration.html into your HTML

# 3. For HTTPS (required for PWA):
vercel --prod   # already deployed at https://websites-ten-phi.vercel.app
```

### Create icons
```bash
# Using ImageMagick (or any image editor)
# Start with a 512×512 PNG
convert icon-512.png -resize 192x192 icon-192.png
convert icon-512.png -resize 128x128 icon-128.png
convert icon-512.png -resize 96x96  icon-96.png
convert icon-512.png -resize 72x72  icon-72.png
```

### Install on Android
1. Open Chrome → visit the URL
2. Tap ⋮ menu → "Add to Home Screen" OR wait for install banner
3. Tap "Install" → app appears on home screen

### Features
- ✓ Offline mode (service worker caches pages)
- ✓ Push notifications
- ✓ Home screen icon
- ✓ Fullscreen mode (no browser chrome)
- ✓ Shortcuts (Emergency call, Report form)
- ✓ Install banner with custom UI

---

## 2. React Native / Expo

**Files:** `guardie-anti-usura-expo/`

Cross-platform native app for Android + iOS.

### Setup
```bash
cd guardie-anti-usura-expo

# Install dependencies
npm install
# or: npx expo install

# Start development
npx expo start

# Run on Android (emulator or device)
npx expo start --android

# Build APK (debug, for testing)
npx expo build:android --type apk

# Build AAB (production, for Play Store)
# First: npx eas login
# Then:  npx eas build --platform android
```

### Screens
- **Home** — Dashboard with stats, quick actions, service preview
- **Emergenza** — SOS button with pulse animation, haptic feedback, WhatsApp link
- **Denuncia** — Anonymous report form with dropdowns, GDPR checkbox
- **Servizi** — Services cards with icons and colors
- **FAQ** — Accordion with 6 questions about legal rights

### Design
- Dark navy theme matching web portal
- Gold accent (#D4AF37) throughout
- Red emergency (#CC3300) for SOS elements
- Playfair Display via Google Fonts for headings
- Inter for body text
- Glassmorphism cards with borders

### Key Features
- Native haptic feedback on emergency button
- Vibration on SOS tap
- Animated pulsing SOS button
- Smooth fade-in animations via `flutter_animate`
- KeyboardAvoidingView on form screen
- Offline-friendly (no API calls needed for demo)

---

## 3. Flutter

**Files:** `guardie-anti-usura-flutter/`

Best native Android performance. Material 3 dark theme.

### Setup
```bash
# Install Flutter SDK (if not installed)
# https://flutter.dev/docs/get-started/install

cd guardie-anti-usura-flutter

# Get dependencies
flutter pub get

# Run on connected device or emulator
flutter run

# Build APK
flutter build apk --release

# Build App Bundle (Play Store)
flutter build appbundle --release
```

### Architecture
```
lib/
├── main.dart              — App + theme + navigation
└── screens/
    ├── home_screen.dart   — Dashboard with SliverAppBar
    ├── emergency_screen.dart — SOS + report + services + FAQ (combined)
    └── ...re-exports
```

### Theme Tokens
```dart
const kNavy  = Color(0xFF0A1628);  // background
const kNavy2 = Color(0xFF0D1E3A);  // surface
const kGold  = Color(0xFFD4AF37);  // primary accent
const kRed   = Color(0xFFCC3300);  // emergency
const kText  = Color(0xFFE8EAF2);  // text
const kMuted = Color(0xFF8A9AB5);  // muted text
```

### Key Features
- Material 3 dark theme with custom color scheme
- `google_fonts` for Playfair Display + Inter
- `flutter_animate` for smooth animations
- `url_launcher` for tel: and https: links
- Animated pulse on SOS button (AnimationController)
- Bottom NavigationBar with badge on Emergency tab
- SliverAppBar for hero effect on HomeScreen
- Accessible: semantic labels, sufficient contrast

---

## Comparison

| Feature           | PWA    | React Native | Flutter |
|-------------------|--------|-------------|---------|
| Time to ship      | 1h     | 1 day       | 1 day   |
| iOS support       | ✓      | ✓           | ✓       |
| Android support   | ✓      | ✓           | ✓       |
| Native feel       | Partial| Good        | Excellent|
| Offline           | ✓      | ✓           | ✓       |
| Push notifications| ✓      | ✓           | ✓       |
| Play Store        | ✗      | ✓           | ✓       |
| Bundle size       | 0 KB   | ~40 MB      | ~20 MB  |
| Learning curve    | Low    | Medium      | Medium  |

**Recommendation:**
- Ship fast → PWA (already live on Vercel)
- Cross-platform quality → React Native / Expo
- Best native Android UX → Flutter
