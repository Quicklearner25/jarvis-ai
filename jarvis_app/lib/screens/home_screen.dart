import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/jarvis_provider.dart';
import '../theme/jarvis_theme.dart';
import '../widgets/chat_bubble.dart';
import '../widgets/voice_button.dart';
import '../widgets/quick_actions.dart';

/// Main chat screen for JARVIS
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> with TickerProviderStateMixin {
  final TextEditingController _textController = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  final FocusNode _focusNode = FocusNode();

  void _scrollToBottom() {
    if (_scrollController.hasClients) {
      Future.delayed(const Duration(milliseconds: 100), () {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      });
    }
  }

  void _handleSubmit() {
    final text = _textController.text.trim();
    if (text.isEmpty) return;
    final provider = Provider.of<JarvisProvider>(context, listen: false);
    provider.sendMessage(text);
    _textController.clear();
    _focusNode.unfocus();
    _scrollToBottom();
  }

  @override
  void dispose() {
    _textController.dispose();
    _scrollController.dispose();
    _focusNode.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Consumer<JarvisProvider>(
      builder: (context, provider, _) {
        // Auto-scroll on new messages
        if (provider.messages.isNotEmpty) {
          _scrollToBottom();
        }

        return Scaffold(
          backgroundColor: JarvisTheme.bgPrimary,
          body: SafeArea(
            child: Column(
              children: [
                // Header
                _buildHeader(provider),

                // Chat area or welcome
                Expanded(
                  child: provider.messages.isEmpty
                      ? _buildWelcome(provider)
                      : _buildChatList(provider),
                ),

                // Listening indicator
                if (provider.isListening) _buildListeningIndicator(provider),

                // Input area
                _buildInputArea(provider),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildHeader(JarvisProvider provider) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
      decoration: BoxDecoration(
        color: JarvisTheme.bgSecondary.withValues(alpha: 0.8),
        border:
            Border(bottom: BorderSide(color: JarvisTheme.border, width: 0.5)),
      ),
      child: Row(
        children: [
          // Arc reactor icon
          Container(
            width: 36,
            height: 36,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              border: Border.all(color: JarvisTheme.accent, width: 1.5),
              boxShadow: [
                BoxShadow(
                  color: JarvisTheme.accentGlow,
                  blurRadius: 10,
                ),
              ],
            ),
            child: const Center(
              child: Icon(Icons.auto_awesome, color: JarvisTheme.accent, size: 18),
            ),
          ),
          const SizedBox(width: 12),

          // Title & status
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'JARVIS',
                  style: TextStyle(
                    fontSize: 20,
                    fontWeight: FontWeight.w700,
                    color: JarvisTheme.accent,
                    letterSpacing: 4,
                  ),
                ),
                Row(
                  children: [
                    Container(
                      width: 6,
                      height: 6,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: provider.backendOnline
                            ? JarvisTheme.success
                            : JarvisTheme.error,
                        boxShadow: [
                          BoxShadow(
                            color: (provider.backendOnline
                                    ? JarvisTheme.success
                                    : JarvisTheme.error)
                                .withValues(alpha: 0.5),
                            blurRadius: 4,
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(width: 6),
                    Text(
                      provider.statusText,
                      style: TextStyle(
                        fontSize: 11,
                        color: JarvisTheme.textDim,
                        letterSpacing: 1,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),

          // Actions
          IconButton(
            icon: const Icon(Icons.refresh, color: JarvisTheme.textSecondary, size: 20),
            onPressed: () => provider.checkBackendStatus(),
            tooltip: 'Check connection',
          ),
          IconButton(
            icon: const Icon(Icons.delete_outline, color: JarvisTheme.textSecondary, size: 20),
            onPressed: () => provider.clearChat(),
            tooltip: 'Clear chat',
          ),
        ],
      ),
    );
  }

  Widget _buildWelcome(JarvisProvider provider) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        children: [
          const SizedBox(height: 30),
          // Greeting
          Icon(
            Icons.auto_awesome,
            size: 60,
            color: JarvisTheme.accent.withValues(alpha: 0.3),
          ),
          const SizedBox(height: 16),
          Text(
            'Good ${_getGreeting()}, Sir.',
            style: const TextStyle(
              fontSize: 26,
              fontWeight: FontWeight.w600,
              color: JarvisTheme.textPrimary,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'How may I assist you today?',
            style: TextStyle(
              fontSize: 16,
              color: JarvisTheme.textSecondary,
            ),
          ),
          const SizedBox(height: 40),

          // Quick actions
          QuickActionsGrid(
            onAction: (action) {
              provider.sendQuickAction(action);
              _scrollToBottom();
            },
          ),
        ],
      ),
    );
  }

  Widget _buildChatList(JarvisProvider provider) {
    return ListView.builder(
      controller: _scrollController,
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      itemCount:
          provider.messages.length + (provider.isProcessing ? 1 : 0),
      itemBuilder: (context, index) {
        if (index == provider.messages.length && provider.isProcessing) {
          return const ChatBubble(
            text: '',
            isUser: false,
            isTyping: true,
          );
        }
        final msg = provider.messages[index];
        return ChatBubble(
          text: msg.text,
          isUser: msg.isUser,
          timestamp: msg.timestamp,
          type: msg.type,
        );
      },
    );
  }

  Widget _buildListeningIndicator(JarvisProvider provider) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
      color: JarvisTheme.bgSecondary.withValues(alpha: 0.5),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const SizedBox(
            width: 16,
            height: 16,
            child: CircularProgressIndicator(
              strokeWidth: 2,
              color: JarvisTheme.error,
            ),
          ),
          const SizedBox(width: 12),
          Flexible(
            child: Text(
              provider.lastRecognized.isEmpty
                  ? 'Listening...'
                  : '"${provider.lastRecognized}"',
              style: const TextStyle(
                color: JarvisTheme.textPrimary,
                fontSize: 14,
              ),
              overflow: TextOverflow.ellipsis,
            ),
          ),
          const SizedBox(width: 12),
          GestureDetector(
            onTap: () => provider.stopListening(),
            child: const Icon(Icons.close, color: JarvisTheme.error, size: 20),
          ),
        ],
      ),
    );
  }

  Widget _buildInputArea(JarvisProvider provider) {
    return Container(
      padding: const EdgeInsets.fromLTRB(12, 8, 12, 12),
      decoration: BoxDecoration(
        color: JarvisTheme.bgSecondary,
        border: Border(top: BorderSide(color: JarvisTheme.border, width: 0.5)),
      ),
      child: Row(
        children: [
          // Text input
          Expanded(
            child: TextField(
              controller: _textController,
              focusNode: _focusNode,
              style: const TextStyle(color: JarvisTheme.textPrimary, fontSize: 15),
              decoration: InputDecoration(
                hintText: 'Type a command or message...',
                hintStyle: TextStyle(color: JarvisTheme.textDim, fontSize: 14),
                filled: true,
                fillColor: JarvisTheme.bgCard,
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(24),
                  borderSide: BorderSide.none,
                ),
                contentPadding:
                    const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
              ),
              onSubmitted: (_) => _handleSubmit(),
              textInputAction: TextInputAction.send,
            ),
          ),
          const SizedBox(width: 8),

          // Send button
          if (_textController.text.isNotEmpty || provider.isProcessing)
            GestureDetector(
              onTap: provider.isProcessing ? null : _handleSubmit,
              child: Container(
                width: 44,
                height: 44,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  gradient: JarvisTheme.accentGradient,
                ),
                child: Icon(
                  provider.isProcessing ? Icons.hourglass_top : Icons.send,
                  color: Colors.white,
                  size: 20,
                ),
              ),
            ),

          // Voice button
          if (_textController.text.isEmpty && !provider.isProcessing)
            VoiceButton(
              isListening: provider.isListening,
              onTap: () {
                if (provider.isListening) {
                  provider.stopListening();
                } else {
                  provider.startListening();
                }
              },
            ),
        ],
      ),
    );
  }

  String _getGreeting() {
    final hour = DateTime.now().hour;
    if (hour < 12) return 'Morning';
    if (hour < 17) return 'Afternoon';
    return 'Evening';
  }
}
