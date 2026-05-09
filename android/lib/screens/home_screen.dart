import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/jarvis_provider.dart';
import '../theme/jarvis_theme.dart';
import '../widgets/chat_bubble.dart';
import '../widgets/voice_button.dart';
import '../widgets/quick_actions.dart';

/// Main home screen with chat interface
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final TextEditingController _textController = TextEditingController();
  final ScrollController _scrollController = ScrollController();

  void _sendMessage() {
    final text = _textController.text.trim();
    if (text.isEmpty) return;
    
    _textController.clear();
    context.read<JarvisProvider>().sendMessage(text);
    
    // Scroll to bottom
    Future.delayed(const Duration(milliseconds: 300), () {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  void dispose() {
    _textController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Consumer<JarvisProvider>(
      builder: (context, jarvis, _) {
        return Scaffold(
          backgroundColor: JarvisTheme.bgPrimary,
          body: SafeArea(
            child: Column(
              children: [
                // Header
                _buildHeader(jarvis),
                
                // Chat messages
                Expanded(
                  child: jarvis.messages.isEmpty
                      ? _buildWelcome(jarvis)
                      : _buildChatList(jarvis),
                ),
                
                // Voice transcript (when listening)
                if (jarvis.isListening)
                  _buildListeningIndicator(jarvis),
                
                // Input area
                _buildInputArea(jarvis),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildHeader(JarvisProvider jarvis) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      decoration: BoxDecoration(
        color: JarvisTheme.bgSecondary.withOpacity(0.8),
        border: Border(
          bottom: BorderSide(color: JarvisTheme.borderColor),
        ),
      ),
      child: Row(
        children: [
          // Arc reactor icon
          Container(
            width: 36, height: 36,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: JarvisTheme.accentPrimary.withOpacity(0.2),
              border: Border.all(color: JarvisTheme.accentPrimary, width: 1.5),
              boxShadow: [
                BoxShadow(
                  color: JarvisTheme.accentPrimary.withOpacity(0.3),
                  blurRadius: 12,
                ),
              ],
            ),
            child: Center(
              child: Container(
                width: 12, height: 12,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: JarvisTheme.accentPrimary,
                  boxShadow: [
                    BoxShadow(
                      color: JarvisTheme.accentPrimary.withOpacity(0.8),
                      blurRadius: 8,
                    ),
                  ],
                ),
              ),
            ),
          ),
          const SizedBox(width: 12),
          
          // Title + Status
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'JARVIS',
                style: TextStyle(
                  fontFamily: 'Orbitron',
                  fontSize: 18,
                  fontWeight: FontWeight.w700,
                  color: JarvisTheme.accentPrimary,
                  letterSpacing: 3,
                ),
              ),
              Row(
                children: [
                  Container(
                    width: 6, height: 6,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: jarvis.isConnected
                          ? JarvisTheme.accentSuccess
                          : JarvisTheme.accentDanger,
                    ),
                  ),
                  const SizedBox(width: 4),
                  Text(
                    jarvis.isConnected ? 'ONLINE' : 'OFFLINE',
                    style: TextStyle(
                      fontSize: 10,
                      letterSpacing: 2,
                      color: jarvis.isConnected
                          ? JarvisTheme.accentSuccess
                          : JarvisTheme.accentDanger,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(width: 8),
                  Text(
                    '${jarvis.aiMode.toUpperCase()}',
                    style: TextStyle(
                      fontSize: 9,
                      color: JarvisTheme.textMuted,
                      letterSpacing: 1,
                    ),
                  ),
                ],
              ),
            ],
          ),
          
          const Spacer(),
          
          // Command count
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
            decoration: BoxDecoration(
              color: JarvisTheme.bgCard,
              borderRadius: BorderRadius.circular(8),
              border: Border.all(color: JarvisTheme.borderColor),
            ),
            child: Text(
              '${jarvis.commandCount} CMDS',
              style: TextStyle(
                fontFamily: 'Orbitron',
                fontSize: 10,
                color: JarvisTheme.accentPrimary,
              ),
            ),
          ),
          
          const SizedBox(width: 8),
          
          // Clear button
          IconButton(
            icon: Icon(Icons.delete_outline, color: JarvisTheme.textMuted, size: 20),
            onPressed: jarvis.clearMessages,
          ),
        ],
      ),
    );
  }

  Widget _buildWelcome(JarvisProvider jarvis) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        children: [
          const SizedBox(height: 40),
          
          // Arc Reactor
          Container(
            width: 80, height: 80,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: JarvisTheme.accentPrimary.withOpacity(0.1),
              border: Border.all(color: JarvisTheme.accentPrimary.withOpacity(0.4)),
              boxShadow: [
                BoxShadow(
                  color: JarvisTheme.accentPrimary.withOpacity(0.2),
                  blurRadius: 30,
                ),
              ],
            ),
            child: Center(
              child: Container(
                width: 30, height: 30,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: JarvisTheme.accentPrimary,
                  boxShadow: [
                    BoxShadow(
                      color: JarvisTheme.accentPrimary.withOpacity(0.6),
                      blurRadius: 15,
                    ),
                  ],
                ),
              ),
            ),
          ),
          
          const SizedBox(height: 24),
          
          Text(
            'Welcome, Sir',
            style: TextStyle(
              fontFamily: 'Orbitron',
              fontSize: 24,
              color: JarvisTheme.accentPrimary,
              letterSpacing: 3,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'I am JARVIS, your personal AI assistant.\nHow may I help you today?',
            textAlign: TextAlign.center,
            style: TextStyle(color: JarvisTheme.textSecondary, fontSize: 14),
          ),
          
          const SizedBox(height: 32),
          
          // Quick Actions Grid
          QuickActionsGrid(
            onAction: (cmd) => jarvis.sendMessage(cmd),
          ),
        ],
      ),
    );
  }

  Widget _buildChatList(JarvisProvider jarvis) {
    return ListView.builder(
      controller: _scrollController,
      padding: const EdgeInsets.all(16),
      itemCount: jarvis.messages.length + (jarvis.isProcessing ? 1 : 0),
      itemBuilder: (context, index) {
        if (index == jarvis.messages.length && jarvis.isProcessing) {
          return const ChatBubble(
            text: '',
            isUser: false,
            isTyping: true,
          );
        }
        final msg = jarvis.messages[index];
        return ChatBubble(
          text: msg.text,
          isUser: msg.isUser,
          timestamp: msg.timestamp,
          type: msg.type,
        );
      },
    );
  }

  Widget _buildListeningIndicator(JarvisProvider jarvis) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
      margin: const EdgeInsets.symmetric(horizontal: 16),
      decoration: BoxDecoration(
        color: JarvisTheme.accentDanger.withOpacity(0.1),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: JarvisTheme.accentDanger.withOpacity(0.3)),
      ),
      child: Row(
        children: [
          Container(
            width: 10, height: 10,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: JarvisTheme.accentDanger,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Text(
              jarvis.currentTranscript.isEmpty
                  ? 'Listening...'
                  : jarvis.currentTranscript,
              style: TextStyle(
                color: JarvisTheme.textPrimary,
                fontStyle: jarvis.currentTranscript.isEmpty
                    ? FontStyle.italic
                    : FontStyle.normal,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildInputArea(JarvisProvider jarvis) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: JarvisTheme.bgSecondary.withOpacity(0.8),
        border: Border(top: BorderSide(color: JarvisTheme.borderColor)),
      ),
      child: Row(
        children: [
          // Text input
          Expanded(
            child: TextField(
              controller: _textController,
              onSubmitted: (_) => _sendMessage(),
              style: const TextStyle(color: JarvisTheme.textPrimary),
              decoration: InputDecoration(
                hintText: 'Ask JARVIS anything...',
                hintStyle: TextStyle(color: JarvisTheme.textMuted),
                filled: true,
                fillColor: JarvisTheme.bgCard,
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(24),
                  borderSide: BorderSide(color: JarvisTheme.borderColor),
                ),
                contentPadding: const EdgeInsets.symmetric(
                  horizontal: 20, vertical: 12,
                ),
              ),
            ),
          ),
          
          const SizedBox(width: 8),
          
          // Voice button
          VoiceButton(
            isListening: jarvis.isListening,
            onTap: () {
              if (jarvis.isListening) {
                jarvis.stopListening();
              } else {
                jarvis.startListening();
              }
            },
          ),
          
          const SizedBox(width: 8),
          
          // Send button
          GestureDetector(
            onTap: _sendMessage,
            child: Container(
              width: 44, height: 44,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: LinearGradient(
                  colors: [JarvisTheme.accentPrimary, JarvisTheme.accentSecondary],
                ),
                boxShadow: [
                  BoxShadow(
                    color: JarvisTheme.accentPrimary.withOpacity(0.3),
                    blurRadius: 12,
                  ),
                ],
              ),
              child: const Icon(Icons.send_rounded, color: Colors.white, size: 20),
            ),
          ),
        ],
      ),
    );
  }
}
