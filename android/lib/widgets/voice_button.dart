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
  late AnimationController _animController;

  @override
  void initState() {
    super.initState();
    _animController = AnimationController(
      duration: const Duration(milliseconds: 1200),
      vsync: this,
    );
  }

  @override
  void didUpdateWidget(VoiceButton old) {
    super.didUpdateWidget(old);
    if (widget.isListening && !old.isListening) {
      _animController.repeat(reverse: true);
    } else if (!widget.isListening && old.isListening) {
      _animController.stop();
      _animController.reset();
    }
  }

  @override
  void dispose() {
    _animController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: widget.onTap,
      child: AnimatedBuilder(
        animation: _animController,
        builder: (context, child) {
          return Container(
            width: 44, height: 44,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: widget.isListening
                  ? JarvisTheme.accentDanger.withOpacity(0.2)
                  : JarvisTheme.bgCard,
              border: Border.all(
                color: widget.isListening
                    ? JarvisTheme.accentDanger
                    : JarvisTheme.borderColor,
                width: 1.5,
              ),
              boxShadow: widget.isListening
                  ? [
                      BoxShadow(
                        color: JarvisTheme.accentDanger
                            .withOpacity(0.2 + _animController.value * 0.3),
                        blurRadius: 12 + _animController.value * 8,
                      ),
                    ]
                  : null,
            ),
            child: Icon(
              widget.isListening ? Icons.mic : Icons.mic_none_outlined,
              color: widget.isListening
                  ? JarvisTheme.accentDanger
                  : JarvisTheme.textSecondary,
              size: 22,
            ),
          );
        },
      ),
    );
  }
}
