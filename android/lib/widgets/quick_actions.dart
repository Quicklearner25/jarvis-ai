import 'package:flutter/material.dart';
import '../theme/jarvis_theme.dart';

/// Quick action grid shown on welcome screen
class QuickActionsGrid extends StatelessWidget {
  final Function(String) onAction;

  const QuickActionsGrid({super.key, required this.onAction});

  @override
  Widget build(BuildContext context) {
    final actions = [
      _QuickAction('🕐', 'Time', 'What time is it?'),
      _QuickAction('🌤️', 'Weather', "What's the weather?"),
      _QuickAction('📰', 'News', 'Show me the news'),
      _QuickAction('▶️', 'YouTube', 'Open YouTube'),
      _QuickAction('💬', 'WhatsApp', 'Open WhatsApp'),
      _QuickAction('🔦', 'Flash', 'Turn on flashlight'),
      _QuickAction('😄', 'Joke', 'Tell me a joke'),
      _QuickAction('📞', 'Call', 'Call Mom'),
      _QuickAction('🔍', 'Search', 'Search for Flutter tutorials'),
      _QuickAction('🎵', 'Music', 'Play Arijit Singh songs'),
      _QuickAction('📷', 'Camera', 'Open camera'),
      _QuickAction('❓', 'Help', 'What can you do?'),
    ];

    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 4,
        mainAxisSpacing: 10,
        crossAxisSpacing: 10,
        childAspectRatio: 0.85,
      ),
      itemCount: actions.length,
      itemBuilder: (context, index) {
        final action = actions[index];
        return _buildActionTile(action);
      },
    );
  }

  Widget _buildActionTile(_QuickAction action) {
    return GestureDetector(
      onTap: () => onAction(action.command),
      child: Container(
        decoration: BoxDecoration(
          color: JarvisTheme.bgCard,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: JarvisTheme.borderColor),
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(action.icon, style: const TextStyle(fontSize: 24)),
            const SizedBox(height: 6),
            Text(
              action.label,
              style: TextStyle(
                fontSize: 11,
                color: JarvisTheme.textSecondary,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _QuickAction {
  final String icon;
  final String label;
  final String command;
  _QuickAction(this.icon, this.label, this.command);
}
