import 'package:flutter/material.dart';
import '../theme/jarvis_theme.dart';

/// Chat message bubble widget
class ChatBubble extends StatelessWidget {
  final String text;
  final bool isUser;
  final DateTime? timestamp;
  final String? type;
  final bool isTyping;

  const ChatBubble({
    super.key,
    required this.text,
    required this.isUser,
    this.timestamp,
    this.type,
    this.isTyping = false,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        mainAxisAlignment:
            isUser ? MainAxisAlignment.end : MainAxisAlignment.start,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (!isUser) _buildAvatar(),
          if (!isUser) const SizedBox(width: 8),
          
          Flexible(
            child: Column(
              crossAxisAlignment:
                  isUser ? CrossAxisAlignment.end : CrossAxisAlignment.start,
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 16, vertical: 12,
                  ),
                  decoration: BoxDecoration(
                    color: isUser
                        ? JarvisTheme.accentPrimary.withOpacity(0.12)
                        : JarvisTheme.bgCard,
                    borderRadius: BorderRadius.only(
                      topLeft: const Radius.circular(16),
                      topRight: const Radius.circular(16),
                      bottomLeft: Radius.circular(isUser ? 16 : 4),
                      bottomRight: Radius.circular(isUser ? 4 : 16),
                    ),
                    border: Border.all(
                      color: isUser
                          ? JarvisTheme.accentPrimary.withOpacity(0.3)
                          : JarvisTheme.borderColor,
                    ),
                  ),
                  child: isTyping ? _buildTypingDots() : _buildFormattedText(),
                ),
                if (timestamp != null)
                  Padding(
                    padding: const EdgeInsets.only(top: 4),
                    child: Text(
                      _formatTime(timestamp!),
                      style: TextStyle(
                        fontSize: 10,
                        color: JarvisTheme.textMuted,
                      ),
                    ),
                  ),
              ],
            ),
          ),
          
          if (isUser) const SizedBox(width: 8),
          if (isUser) _buildAvatar(),
        ],
      ),
    );
  }

  Widget _buildAvatar() {
    return Container(
      width: 32, height: 32,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        gradient: LinearGradient(
          colors: isUser
              ? [JarvisTheme.accentPurple, const Color(0xFF6D28D9)]
              : [JarvisTheme.accentPrimary, JarvisTheme.accentSecondary],
        ),
        boxShadow: isUser
            ? null
            : [
                BoxShadow(
                  color: JarvisTheme.accentPrimary.withOpacity(0.3),
                  blurRadius: 8,
                ),
              ],
      ),
      child: Center(
        child: Text(
          isUser ? '👤' : '🤖',
          style: const TextStyle(fontSize: 16),
        ),
      ),
    );
  }

  Widget _buildTypingDots() {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: List.generate(3, (i) {
        return TweenAnimationBuilder<double>(
          tween: Tween(begin: 0, end: 1),
          duration: Duration(milliseconds: 600 + i * 200),
          builder: (context, value, child) {
            return Container(
              margin: const EdgeInsets.symmetric(horizontal: 3),
              width: 8, height: 8,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: JarvisTheme.accentPrimary.withOpacity(0.3 + value * 0.5),
              ),
            );
          },
        );
      }),
    );
  }

  Widget _buildFormattedText() {
    // Simple markdown-like formatting
    final formatted = text
        .replaceAll('**', '') // Strip bold markers for now
        .replaceAll('*', '')
        .replaceAll('`', '');
    
    return Text(
      formatted,
      style: TextStyle(
        color: JarvisTheme.textPrimary,
        fontSize: 14,
        height: 1.5,
      ),
    );
  }

  String _formatTime(DateTime dt) {
    final h = dt.hour > 12 ? dt.hour - 12 : dt.hour;
    final m = dt.minute.toString().padLeft(2, '0');
    final ap = dt.hour >= 12 ? 'PM' : 'AM';
    return '$h:$m $ap';
  }
}
