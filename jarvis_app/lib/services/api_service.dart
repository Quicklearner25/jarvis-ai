import 'dart:convert';
import 'package:http/http.dart' as http;

/// Service to communicate with the JARVIS Python backend
class ApiService {
  // Change this to your computer's local IP when testing on a real phone
  // Use 10.0.2.2 for Android emulator (maps to host localhost)
  static const String _baseUrl = 'http://10.0.2.2:8000';

  /// Send a text command to the backend
  static Future<Map<String, dynamic>> sendCommand(String command) async {
    try {
      final response = await http
          .post(
            Uri.parse('$_baseUrl/command'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({'command': command}),
          )
          .timeout(const Duration(seconds: 15));

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {
          'response': 'Server error: ${response.statusCode}',
          'type': 'error',
        };
      }
    } catch (e) {
      return {
        'response':
            'Cannot reach JARVIS backend. Make sure the Python server is running on port 8000.',
        'type': 'error',
      };
    }
  }

  /// Chat with AI
  static Future<Map<String, dynamic>> chat(String message) async {
    try {
      final response = await http
          .post(
            Uri.parse('$_baseUrl/chat'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({'message': message}),
          )
          .timeout(const Duration(seconds: 20));

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {'response': 'AI service error', 'type': 'error'};
      }
    } catch (e) {
      return {
        'response': 'Cannot reach AI engine. Is the backend running?',
        'type': 'error',
      };
    }
  }

  /// Get system status
  static Future<Map<String, dynamic>> getStatus() async {
    try {
      final response = await http
          .get(Uri.parse('$_baseUrl/status'))
          .timeout(const Duration(seconds: 5));

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      }
      return {'status': 'offline'};
    } catch (e) {
      return {'status': 'offline'};
    }
  }

  /// Check if backend is reachable
  static Future<bool> isBackendOnline() async {
    try {
      final response = await http
          .get(Uri.parse('$_baseUrl/status'))
          .timeout(const Duration(seconds: 3));
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }
}
