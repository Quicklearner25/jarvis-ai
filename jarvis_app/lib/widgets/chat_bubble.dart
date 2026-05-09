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
    if (isTyping) {
      return Align(
        alignment: Alignment.centerLeft,
        child: Container(
          margin: const EdgeInsets.symmetric(vertical: 4),
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
          decoration: BoxDecoration(
            color: JarvisTheme.bgCard,
            borderRadius: const BorderRadius.only(
              topLeft: Radius.circular(18),
              topRight: Radius.circular(18),
              bottomRight: Radius.circular(18),
              bottomLeft: Radius.circular(4),
            ),
            border: Border.all(
                color: JarvisTheme.accent.withValues(alpha: 0.2)),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              _dot(0),
              const SizedBox(width: 4),
              _dot(200),
              const SizedBox(width: 4),
              _dot(400),
            ],
          ),
        ),
      );
    }

    final isError = type == 'error';

    return Align(
      alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 4),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        constraints:
            BoxConstraints(maxWidth: MediaQuery.of(context).size.width * 0.8),
        decoration: BoxDecoration(
          color: isUser
              ? JarvisTheme.accent.withValues(alpha: 0.15)
              : isError
                  ? JarvisTheme.error.withValues(alpha: 0.1)
                  : JarvisTheme.bgCard,
          borderRadius: BorderRadius.only(
            topLeft: const Radius.circular(18),
            topRight: const Radius.circular(18),
            bottomRight: Radius.circular(isUser ? 4 : 18),
            bottomLeft: Radius.circular(isUser ? 18 : 4),
          ),
          border: Border.all(
            color: isUser
                ? JarvisTheme.accent.withValues(alpha: 0.3)
                : isError
                    ? JarvisTheme.error.withValues(alpha: 0.3)
                    : JarvisTheme.border.withValues(alpha: 0.3),
          ),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Sender label
            if (!isUser)
              Padding(
                padding: const EdgeInsets.only(bottom: 4),
                child: Text(
                  isError ? 'ERROR' : 'JARVIS',
                  style: TextStyle(
                    fontSize: 10,
                    fontWeight: FontWeight.w700,
                    color: isError ? JarvisTheme.error : JarvisTheme.accent,
                    letterSpacing: 2,
                  ),
                ),
              ),

            // Message text
            Text(
              text,
              style: TextStyle(
                fontSize: 15,
                color: JarvisTheme.textPrimary,
                height: 1.5,
              ),
            ),

            // Timestamp
            if (timestamp != null)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(
                  _formatTime(timestamp!),
                  style: TextStyle(
                    fontSize: 10,
                    color: JarvisTheme.textDim,
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _dot(int delayMs) {
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0.3, end: 1.0),
      duration: Duration(milliseconds: 600 + delayMs),
      builder: (context, value, child) {
        return Opacity(
          opacity: value,
          child: Container(
            width: 8,
            height: 8,
            decoration: BoxDecoration(
              color: JarvisTheme.accent,
              shape: BoxShape.circle,
            ),
          ),
        );
      },
    );
  }

  String _formatTime(DateTime time) {
    final h = time.hour.toString().padLeft(2, '0');
    final m = time.minute.toString().padLeft(2, '0');
    return '$h:$m';
  }
}
