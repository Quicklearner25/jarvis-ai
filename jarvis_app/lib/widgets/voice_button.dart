import 'package:flutter/material.dart';
import '../theme/jarvis_theme.dart';

/// Animated microphone button for voice input
class VoiceButton extends StatefulWidget {
  final bool isListening;
  final VoidCallback onTap;

  const VoiceButton({
    super.key,
    required this.isListening,
    required this.onTap,
  });

  @override
  State<VoiceButton> createState() => _VoiceButtonState();
}

class _VoiceButtonState extends State<VoiceButton>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1200),
    );
  }

  @override
  void didUpdateWidget(covariant VoiceButton oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.isListening && !oldWidget.isListening) {
      _controller.repeat(reverse: true);
    } else if (!widget.isListening && oldWidget.isListening) {
      _controller.stop();
      _controller.reset();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: widget.onTap,
      child: AnimatedBuilder(
        animation: _controller,
        builder: (context, child) {
          final scale = widget.isListening ? 1.0 + _controller.value * 0.15 : 1.0;
          return Transform.scale(
            scale: scale,
            child: Container(
              width: 48,
              height: 48,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: widget.isListening
                    ? JarvisTheme.error.withValues(alpha: 0.2)
                    : JarvisTheme.bgCard,
                border: Border.all(
                  color: widget.isListening
                      ? JarvisTheme.error
                      : JarvisTheme.accent.withValues(alpha: 0.5),
                  width: 2,
                ),
                boxShadow: widget.isListening
                    ? [
                        BoxShadow(
                          color: JarvisTheme.error
                              .withValues(alpha: 0.3 + _controller.value * 0.2),
                          blurRadius: 15 + _controller.value * 10,
                          spreadRadius: _controller.value * 3,
                        ),
                      ]
                    : [
                        BoxShadow(
                          color: JarvisTheme.accentGlow,
                          blurRadius: 8,
                        ),
                      ],
              ),
              child: Icon(
                widget.isListening ? Icons.mic : Icons.mic_none,
                color:
                    widget.isListening ? JarvisTheme.error : JarvisTheme.accent,
                size: 22,
              ),
            ),
          );
        },
      ),
    );
  }
}
