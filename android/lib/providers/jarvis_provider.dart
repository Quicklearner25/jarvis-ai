import 'package:flutter/material.dart';
import 'package:speech_to_text/speech_to_text.dart';
import 'package:flutter_tts/flutter_tts.dart';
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

/// Main state provider for JARVIS
class JarvisProvider extends ChangeNotifier {
  // State
  final List<ChatMessage> _messages = [];
  bool _isListening = false;
  bool _isProcessing = false;
  bool _isConnected = false;
  String _aiMode = 'checking...';
  String _currentTranscript = '';
  int _commandCount = 0;

  // Services
  final SpeechToText _speech = SpeechToText();
  final FlutterTts _tts = FlutterTts();
  bool _speechAvailable = false;

  // Getters
  List<ChatMessage> get messages => _messages;
  bool get isListening => _isListening;
  bool get isProcessing => _isProcessing;
  bool get isConnected => _isConnected;
  String get aiMode => _aiMode;
  String get currentTranscript => _currentTranscript;
  int get commandCount => _commandCount;

  JarvisProvider() {
    _initSpeech();
    _initTts();
    checkConnection();
  }

  /// Initialize speech recognition
  Future<void> _initSpeech() async {
    _speechAvailable = await _speech.initialize(
      onError: (error) {
        _isListening = false;
        notifyListeners();
      },
      onStatus: (status) {
        if (status == 'notListening') {
          _isListening = false;
          notifyListeners();
        }
      },
    );
    notifyListeners();
  }

  /// Initialize text-to-speech
  Future<void> _initTts() async {
    await _tts.setLanguage('en-US');
    await _tts.setPitch(0.9);
    await _tts.setSpeechRate(0.5);
    await _tts.setVolume(0.8);
    
    // Try to find a good English voice
    List<dynamic> voices = await _tts.getVoices;
    for (var voice in voices) {
      if (voice['locale']?.toString().startsWith('en') == true) {
        await _tts.setVoice({'name': voice['name'], 'locale': voice['locale']});
        break;
      }
    }
  }

  /// Check backend connection
  Future<void> checkConnection() async {
    final status = await ApiService.getStatus();
    _isConnected = status['status'] == 'online';
    _aiMode = status['ai_engine'] ?? 'offline';
    notifyListeners();
  }

  /// Start voice listening
  Future<void> startListening() async {
    if (!_speechAvailable) return;
    
    _isListening = true;
    _currentTranscript = '';
    notifyListeners();

    await _speech.listen(
      onResult: (result) {
        _currentTranscript = result.recognizedWords;
        notifyListeners();
        
        if (result.finalResult) {
          _isListening = false;
          notifyListeners();
          if (_currentTranscript.isNotEmpty) {
            sendMessage(_currentTranscript);
          }
        }
      },
      listenFor: const Duration(seconds: 10),
      pauseFor: const Duration(seconds: 3),
      listenMode: ListenMode.dictation,
    );
  }

  /// Stop voice listening
  Future<void> stopListening() async {
    await _speech.stop();
    _isListening = false;
    notifyListeners();
  }

  /// Send a text/voice message to JARVIS
  Future<void> sendMessage(String text) async {
    if (text.trim().isEmpty) return;

    // Add user message
    _messages.add(ChatMessage(text: text, isUser: true));
    _isProcessing = true;
    _commandCount++;
    notifyListeners();

    try {
      final response = await ApiService.sendCommand(text);
      final result = response['result'] ?? {};
      final message = result['message'] ?? 'Command processed.';
      final type = result['type'] ?? 'chat';

      _messages.add(ChatMessage(text: message, isUser: false, type: type));
      
      // Speak the response (strip markdown)
      final cleanText = message
          .replaceAll(RegExp(r'\*\*'), '')
          .replaceAll(RegExp(r'\*'), '')
          .replaceAll(RegExp(r'[#`]'), '')
          .replaceAll(RegExp(r'https?://\S+'), 'link');
      
      if (cleanText.length < 300) {
        await _tts.speak(cleanText);
      } else {
        await _tts.speak(cleanText.substring(0, 300));
      }
    } catch (e) {
      _messages.add(ChatMessage(
        text: 'I\'m having trouble connecting to the backend server.',
        isUser: false,
        type: 'error',
      ));
    }

    _isProcessing = false;
    notifyListeners();
  }

  /// Clear all messages
  void clearMessages() {
    _messages.clear();
    notifyListeners();
  }

  /// Stop TTS
  Future<void> stopSpeaking() async {
    await _tts.stop();
  }

  @override
  void dispose() {
    _speech.stop();
    _tts.stop();
    super.dispose();
  }
}
