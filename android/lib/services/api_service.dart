import 'dart:convert';
import 'package:http/http.dart' as http;

/// Service to communicate with the JARVIS Python backend
class ApiService {
  // Change this to your computer's IP when testing on a real phone
  // Use 10.0.2.2 for Android emulator (maps to host localhost)
  static const String baseUrl = 'http://10.0.2.2:8000';
  
  /// Send a command to JARVIS backend
  static Future<Map<String, dynamic>> sendCommand(String command) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/api/command'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'command': command}),
      ).timeout(const Duration(seconds: 15));

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'result': {
            'success': false,
            'message': 'Server error: ${response.statusCode}',
          }
        };
      }
    } catch (e) {
      return {
        'result': {
          'success': false,
          'message': 'Cannot connect to JARVIS backend. Make sure the server is running at $baseUrl',
        }
      };
    }
  }

  /// Send a chat message
  static Future<Map<String, dynamic>> chat(String message) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/api/chat'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'message': message}),
      ).timeout(const Duration(seconds: 15));

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      }
      return {'response': 'Server error', 'mode': 'error'};
    } catch (e) {
      return {'response': 'Cannot connect to backend', 'mode': 'error'};
    }
  }

  /// Get weather data
  static Future<Map<String, dynamic>> getWeather([String location = 'Delhi']) async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/api/weather?location=$location'),
      ).timeout(const Duration(seconds: 10));
      if (response.statusCode == 200) return jsonDecode(response.body);
      return {'data': {'success': false}};
    } catch (e) {
      return {'data': {'success': false, 'error': e.toString()}};
    }
  }

  /// Get news
  static Future<Map<String, dynamic>> getNews([String topic = 'general']) async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/api/news?topic=$topic'),
      ).timeout(const Duration(seconds: 10));
      if (response.statusCode == 200) return jsonDecode(response.body);
      return {'data': {'success': false}};
    } catch (e) {
      return {'data': {'success': false, 'error': e.toString()}};
    }
  }

  /// Check server status
  static Future<Map<String, dynamic>> getStatus() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/api/status'),
      ).timeout(const Duration(seconds: 5));
      if (response.statusCode == 200) return jsonDecode(response.body);
      return {'status': 'offline'};
    } catch (e) {
      return {'status': 'offline'};
    }
  }
}
