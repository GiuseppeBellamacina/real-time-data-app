class AppConfig {
  static final AppConfig _instance = AppConfig._internal();
  factory AppConfig() => _instance;
  AppConfig._internal();

  // Development: localhost
  static const String _devBackendUrl = 'http://localhost:8000';

  // Production: TODO: Replace with your EC2 public IP
  static const String _prodBackendUrl = 'http://<YOUR_EC2_PUBLIC_IP>:8000';

  String _backendUrl = _devBackendUrl;

  String get backendUrl => _backendUrl;

  void setBackendUrl(String url) {
    _backendUrl = url;
  }

  bool get isProduction => _backendUrl != _devBackendUrl;
}
