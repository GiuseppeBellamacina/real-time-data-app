# Flutter Real-Time Data App

Mobile frontend for real-time data visualization.

## What it does

- Displays live chart of aggregated metrics from Spark
- Shows detailed aggregation history
- Allows configuration of backend URL
- Sends events to backend via HTTP POST
- Receives real-time updates via WebSocket

## Prerequisites

- Flutter SDK 3.0+
- Android Studio / Xcode (for mobile builds)
- Backend running (localhost:8000 or EC2)

## How to run locally

```bash
flutter pub get
flutter run
```

Default configuration points to `http://localhost:8000`.

## Configuration

Edit `lib/config/app_config.dart`:

```dart
// Development
static const String _devBackendUrl = 'http://localhost:8000';

// Production
static const String _prodBackendUrl = 'http://<YOUR_EC2_PUBLIC_IP>:8000';
```

Or use the Settings screen in the app to change the backend URL at runtime.

## Build APK

```bash
flutter build apk --release
```

APK will be at `build/app/outputs/flutter-apk/app-release.apk`.

## Screens

1. **Home**: Live line chart of average values from aggregations
2. **Detail**: List of recent aggregations with timestamps
3. **Settings**: Configure backend URL

## Dependencies

- `riverpod`: State management
- `dio`: HTTP client
- `fl_chart`: Charting library
- `web_socket_channel`: WebSocket support
- `intl`: Date formatting

## Troubleshooting

### WebSocket connection fails
- Check backend URL is correct
- Ensure backend WebSocket endpoint is running on `/ws`
- Check CORS settings in backend

### No data displayed
- Verify backend is running and accessible
- Check that Spark processor is producing aggregations
- Use Settings to confirm backend URL

### Build errors
- Run `flutter clean` then `flutter pub get`
- Ensure Flutter SDK version is 3.0+
- Check Android SDK / Xcode setup

## Production deployment

1. Update `app_config.dart` with EC2 public IP
2. Build APK: `flutter build apk --release`
3. Distribute APK to users (or upload to Google Play Store)

For iOS, build with Xcode after updating config.
