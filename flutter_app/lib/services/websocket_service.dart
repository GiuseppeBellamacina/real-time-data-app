import 'dart:convert';
import 'package:web_socket_channel/web_socket_channel.dart';
import '../config/app_config.dart';

class WebsocketService {
  late WebSocketChannel _channel;
  final AppConfig _config = AppConfig();
  bool _isConnected = false;

  bool get isConnected => _isConnected;

  void connect() {
    try {
      final wsUrl = _config.backendUrl.replaceFirst('http', 'ws') + '/ws';
      _channel = WebSocketChannel.connect(Uri.parse(wsUrl));
      _isConnected = true;
    } catch (e) {
      print('WebSocket connection error: $e');
      _isConnected = false;
    }
  }

  Stream<Map<String, dynamic>> get stream {
    return _channel.stream.map((data) {
      return jsonDecode(data) as Map<String, dynamic>;
    });
  }

  void disconnect() {
    if (_isConnected) {
      _channel.sink.close();
      _isConnected = false;
    }
  }
}
