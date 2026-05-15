import 'package:dio/dio.dart';
import '../config/app_config.dart';

class ApiService {
  late final Dio _dio;
  final AppConfig _config = AppConfig();

  ApiService() {
    _dio = Dio(
      BaseOptions(
        baseUrl: _config.backendUrl,
        connectTimeout: const Duration(seconds: 5),
        receiveTimeout: const Duration(seconds: 3),
      ),
    );
  }

  Future<List<Map<String, dynamic>>> getAggregatedData() async {
    try {
      final response = await _dio.get('/data');
      if (response.statusCode == 200) {
        final List<dynamic> data = response.data as List<dynamic>;
        return data.cast<Map<String, dynamic>>();
      }
      throw Exception('Failed to load data: ${response.statusCode}');
    } catch (e) {
      throw Exception('API Error: $e');
    }
  }

  Future<void> postEvent(Map<String, dynamic> event) async {
    try {
      final response = await _dio.post('/event', data: event);
      if (response.statusCode != 200 && response.statusCode != 201) {
        throw Exception('Failed to post event: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Event post error: $e');
    }
  }
}
