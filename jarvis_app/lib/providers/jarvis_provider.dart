import 'package:flutter/material.dart';
import 'package:speech_to_text/speech_to_text.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:permission_handler/permission_handler.dart';
import '../services/api_service.dart';

/// Chat message model
class ChatMessage {
  final String text;
  final bool isUser;
  final DateTime timestamp;
  final String? type;

  ChatMessage({
    required this.text,
    required this.isUser,
    DateTime? timestamp,
    this.type,
  }) : timestamp = timestamp ?? DateTime.now();
}

/// Central state management for JARVIS
class JarvisProvider extends ChangeNotifier {
  // Services
  final SpeechToText _speech = SpeechToText();
  final FlutterTts _tts = FlutterTts();

  // State
  final List<ChatMessage> _messages = [];
  bool _isListening = false;
  bool _isSpeaking = false;
  bool _isProcessing = false;
  bool _speechAvailable = false;
  bool _backendOnline = false;
  String _lastRecognized = '';
  String _statusText = 'Initializing...';

  // Permission status
  bool _micPermissionGranted = false;
  bool _allPermissionsChecked = false;

  // Getters
  List<ChatMessage> get messages => _messages;
  bool get isListening => _isListening;
  bool get isSpeaking => _isSpeaking;
  bool get isProcessing => _isProcessing;
  bool get speechAvailable => _speechAvailable;
  bool get backendOnline => _backendOnline;
  String get lastRecognized => _lastRecognized;
  String get statusText => _statusText;
  bool get micPermissionGranted => _micPermissionGranted;
  bool get allPermissionsChecked => _allPermissionsChecked;

  JarvisProvider() {
    _init();
  }

  Future<void> _init() async {
    await _initTts();
    await checkBackendStatus();
    notifyListeners();
  }

  // ============================================================
  // Permission Handling
  // ============================================================

  Future<Map<Permission, PermissionStatus>> requestAllPermissions() async {
    final permissions = [
      Permission.microphone,
      Permission.camera,
      Permission.phone,
      Permission.sms,
      Permission.contacts,
      Permission.storage,
      Permission.notification,
      Permission.location,
    ];

    final statuses = await permissions.request();

    _micPermissionGranted =
        statuses[Permission.microphone]?.isGranted ?? false;
    _allPermissionsChecked = true;

    if (_micPermissionGranted) {
      await _initSpeech();
    }

    notifyListeners();
    return statuses;
  }

  Future<bool> requestMicPermission() async {
    final status = await Permission.microphone.request();
    _micPermissionGranted = status.isGranted;

    if (_micPermissionGranted) {
      await _initSpeech();
    }

    notifyListeners();
    return _micPermissionGranted;
  }

  // ============================================================
  // Speech-to-Text
  // ============================================================

  Future<void> _initSpeech() async {
    try {
      _speechAvailable = await _speech.initialize(
        onError: (error) {
          _isListening = false;
          _statusText = 'Voice error: ${error.errorMsg}';
          notifyListeners();
        },
        onStatus: (status) {
          if (status == 'done' || status == 'notListening') {
            _isListening = false;
            notifyListeners();
          }
        },
      );
      if (_speechAvailable) {
        _statusText = 'Voice ready';
      }
    } catch (e) {
      _speechAvailable = false;
      _statusText = 'Voice init failed';
    }
    notifyListeners();
  }

  Future<void> startListening() async {
    if (!_micPermissionGranted) {
      final granted = await requestMicPermission();
      if (!granted) {
        _statusText = 'Microphone permission denied';
        notifyListeners();
        return;
      }
    }

    if (!_speechAvailable) {
      await _initSpeech();
      if (!_speechAvailable) {
        _statusText = 'Voice recognition not available';
        notifyListeners();
        return;
      }
    }

    _isListening = true;
    _lastRecognized = '';
    _statusText = 'Listening...';
    notifyListeners();

    await _speech.listen(
      onResult: (result) {
        _lastRecognized = result.recognizedWords;
        notifyListeners();

        if (result.finalResult && result.recognizedWords.isNotEmpty) {
          _isListening = false;
          sendMessage(result.recognizedWords);
        }
      },
      listenFor: const Duration(seconds: 10),
      pauseFor: const Duration(seconds: 3),
      localeId: 'en_US',
    );
  }

  Future<void> stopListening() async {
    await _speech.stop();
    _isListening = false;
    _statusText = backendOnline ? 'Online' : 'Offline';
    notifyListeners();
  }

  // ============================================================
  // Text-to-Speech
  // ============================================================

  Future<void> _initTts() async {
    await _tts.setLanguage('en-US');
    await _tts.setSpeechRate(0.5);
    await _tts.setPitch(1.0);
    await _tts.setVolume(1.0);

    _tts.setCompletionHandler(() {
      _isSpeaking = false;
      notifyListeners();
    });
  }

  Future<void> speak(String text) async {
    if (text.isEmpty) return;
    _isSpeaking = true;
    notifyListeners();
    // Clean text for speech (remove markdown etc)
    final cleanText =
        text.replaceAll(RegExp(r'[*_`#]'), '').replaceAll('\n', '. ');
    await _tts.speak(cleanText);
  }

  Future<void> stopSpeaking() async {
    await _tts.stop();
    _isSpeaking = false;
    notifyListeners();
  }

  // ============================================================
  // Messaging
  // ============================================================

  Future<void> sendMessage(String text) async {
    if (text.trim().isEmpty) return;

    // Add user message
    _messages.add(ChatMessage(text: text, isUser: true));
    _isProcessing = true;
    _statusText = 'Processing...';
    notifyListeners();

    try {
      // Try command endpoint first
      final result = await ApiService.sendCommand(text);
      final response = result['response'] ?? 'No response from JARVIS';
      final type = result['type'] ?? 'text';

      _messages.add(ChatMessage(
        text: response.toString(),
        isUser: false,
        type: type.toString(),
      ));

      // Speak the response
      speak(response.toString());
    } catch (e) {
      _messages.add(ChatMessage(
        text: 'Connection error. Is the backend running?',
        isUser: false,
        type: 'error',
      ));
    }

    _isProcessing = false;
    _statusText = _backendOnline ? 'Online' : 'Offline';
    notifyListeners();
  }

  void sendQuickAction(String action) {
    sendMessage(action);
  }

  // ============================================================
  // Backend Status
  // ============================================================

  Future<void> checkBackendStatus() async {
    _backendOnline = await ApiService.isBackendOnline();
    _statusText = _backendOnline ? 'Online' : 'Backend Offline';
    notifyListeners();
  }

  void clearChat() {
    _messages.clear();
    notifyListeners();
  }

  @override
  void dispose() {
    _speech.cancel();
    _tts.stop();
    super.dispose();
  }
}
