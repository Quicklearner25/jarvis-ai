import 'package:flutter/material.dart';
import '../theme/jarvis_theme.dart';

/// Quick action grid shown on welcome screen
class QuickActionsGrid extends StatelessWidget {
  final Function(String) onAction;

  const QuickActionsGrid({super.key, required this.onAction});

  @override
  Widget build(BuildContext context) {
    final actions = [
      _Action(Icons.access_time, 'Time', 'What time is it?'),
      _Action(Icons.cloud, 'Weather', 'What\'s the weather?'),
      _Action(Icons.newspaper, 'News', 'Tell me the latest news'),
      _Action(Icons.emoji_objects, 'Joke', 'Tell me a joke'),
      _Action(Icons.calculate, 'Math', 'Calculate 25 * 47'),
      _Action(Icons.info_outline, 'About', 'What can you do?'),
      _Action(Icons.music_note, 'Music', 'Play some music'),
      _Action(Icons.search, 'Search', 'Search for Flutter'),
      _Action(Icons.computer, 'PC Info', 'System info'),
      _Action(Icons.alarm, 'Reminder', 'Remind me in 5 minutes'),
      _Action(Icons.brightness_6, 'Flashlight', 'Turn on flashlight'),
      _Action(Icons.chat_bubble, 'Chat', 'Hello Jarvis'),
    ];

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'QUICK ACTIONS',
          style: TextStyle(
            fontSize: 12,
            fontWeight: FontWeight.w700,
            color: JarvisTheme.textDim,
            letterSpacing: 3,
          ),
        ),
        const SizedBox(height: 16),
        GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 3,
            mainAxisSpacing: 12,
            crossAxisSpacing: 12,
            childAspectRatio: 1.1,
          ),
          itemCount: actions.length,
          itemBuilder: (context, index) {
            final action = actions[index];
            return _buildActionCard(action);
          },
        ),
      ],
    );
  }

  Widget _buildActionCard(_Action action) {
    return GestureDetector(
      onTap: () => onAction(action.command),
      child: Container(
        decoration: BoxDecoration(
          color: JarvisTheme.bgCard.withValues(alpha: 0.6),
          borderRadius: BorderRadius.circular(14),
          border: Border.all(
              color: JarvisTheme.border.withValues(alpha: 0.5)),
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              action.icon,
              color: JarvisTheme.accent.withValues(alpha: 0.7),
              size: 28,
            ),
            const SizedBox(height: 8),
            Text(
              action.label,
              style: const TextStyle(
                fontSize: 12,
                color: JarvisTheme.textSecondary,
                fontWeight: FontWeight.w600,
                letterSpacing: 0.5,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _Action {
  final IconData icon;
  final String label;
  final String command;

  _Action(this.icon, this.label, this.command);
}
