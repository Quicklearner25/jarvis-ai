import 'dart:math';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:animate_do/animate_do.dart';
import '../theme/jarvis_theme.dart';
import '../providers/jarvis_provider.dart';

/// Boot/Splash screen with arc reactor animation
class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen>
    with TickerProviderStateMixin {
  late AnimationController _arcController;
  late AnimationController _pulseController;
  String _bootText = '';
  final List<String> _bootLines = [
    'Initializing JARVIS systems...',
    'Loading AI engine...',
    'Connecting to Gemini...',
    'Voice module ready.',
    'All systems operational.',
  ];
  int _lineIndex = 0;
  bool _showTitle = false;
  bool _showSubtitle = false;

  @override
  void initState() {
    super.initState();
    _arcController = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 3),
    )..repeat();

    _pulseController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1500),
    )..repeat(reverse: true);

    _runBootSequence();
  }

  Future<void> _runBootSequence() async {
    await Future.delayed(const Duration(milliseconds: 500));
    setState(() => _showTitle = true);

    await Future.delayed(const Duration(milliseconds: 600));
    setState(() => _showSubtitle = true);

    // Type out boot lines
    for (int i = 0; i < _bootLines.length; i++) {
      await Future.delayed(const Duration(milliseconds: 500));
      setState(() {
        _lineIndex = i;
        _bootText = _bootLines.sublist(0, i + 1).join('\n');
      });
    }

    // Request permissions
    if (mounted) {
      final provider = Provider.of<JarvisProvider>(context, listen: false);
      await provider.requestAllPermissions();
    }

    await Future.delayed(const Duration(milliseconds: 800));

    if (mounted) {
      Navigator.pushReplacementNamed(context, '/home');
    }
  }

  @override
  void dispose() {
    _arcController.dispose();
    _pulseController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: JarvisTheme.bgPrimary,
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            // Arc Reactor animation
            SizedBox(
              width: 200,
              height: 200,
              child: AnimatedBuilder(
                animation: _arcController,
                builder: (context, child) {
                  return CustomPaint(
                    painter: ArcReactorPainter(
                      rotation: _arcController.value * 2 * pi,
                      pulse: _pulseController.value,
                    ),
                    size: const Size(200, 200),
                  );
                },
              ),
            ),
            const SizedBox(height: 40),

            // Title
            if (_showTitle)
              FadeInDown(
                duration: const Duration(milliseconds: 600),
                child: Text(
                  'J.A.R.V.I.S',
                  style: TextStyle(
                    fontSize: 42,
                    fontWeight: FontWeight.w700,
                    color: JarvisTheme.accent,
                    letterSpacing: 12,
                    shadows: [
                      Shadow(
                        color: JarvisTheme.accent.withValues(alpha: 0.5),
                        blurRadius: 20,
                      ),
                    ],
                  ),
                ),
              ),
            const SizedBox(height: 8),

            if (_showSubtitle)
              FadeIn(
                child: Text(
                  'Just A Rather Very Intelligent System',
                  style: TextStyle(
                    fontSize: 14,
                    color: JarvisTheme.textSecondary,
                    letterSpacing: 2,
                  ),
                ),
              ),
            const SizedBox(height: 48),

            // Boot log
            Container(
              width: 320,
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: JarvisTheme.bgCard.withValues(alpha: 0.4),
                borderRadius: BorderRadius.circular(8),
                border: Border.all(
                    color: JarvisTheme.border.withValues(alpha: 0.3)),
              ),
              child: Text(
                _bootText.isEmpty ? '> Booting...' : '> $_bootText',
                style: const TextStyle(
                  fontSize: 12,
                  color: JarvisTheme.success,
                  fontFamily: 'monospace',
                  height: 1.6,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Arc Reactor custom painter
class ArcReactorPainter extends CustomPainter {
  final double rotation;
  final double pulse;

  ArcReactorPainter({required this.rotation, required this.pulse});

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = size.width / 2;

    // Outer glow
    final glowPaint = Paint()
      ..color = JarvisTheme.accent.withValues(alpha: 0.1 + pulse * 0.1)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 30);
    canvas.drawCircle(center, radius * 0.9, glowPaint);

    // Outer ring
    final outerRing = Paint()
      ..color = JarvisTheme.accent.withValues(alpha: 0.5)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;
    canvas.drawCircle(center, radius * 0.85, outerRing);

    // Rotating segments
    canvas.save();
    canvas.translate(center.dx, center.dy);
    canvas.rotate(rotation);
    final segPaint = Paint()
      ..color = JarvisTheme.accent.withValues(alpha: 0.7)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3
      ..strokeCap = StrokeCap.round;

    for (int i = 0; i < 8; i++) {
      final angle = (i * pi / 4);
      canvas.drawArc(
        Rect.fromCircle(center: Offset.zero, radius: radius * 0.7),
        angle,
        pi / 10,
        false,
        segPaint,
      );
    }
    canvas.restore();

    // Inner ring
    final innerRing = Paint()
      ..color = JarvisTheme.accent.withValues(alpha: 0.4)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.5;
    canvas.drawCircle(center, radius * 0.5, innerRing);

    // Counter-rotating segments
    canvas.save();
    canvas.translate(center.dx, center.dy);
    canvas.rotate(-rotation * 0.7);
    final innerSegPaint = Paint()
      ..color = JarvisTheme.accent.withValues(alpha: 0.5)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;

    for (int i = 0; i < 6; i++) {
      final angle = (i * pi / 3);
      canvas.drawArc(
        Rect.fromCircle(center: Offset.zero, radius: radius * 0.35),
        angle,
        pi / 8,
        false,
        innerSegPaint,
      );
    }
    canvas.restore();

    // Core
    final coreGlow = Paint()
      ..color = JarvisTheme.accent.withValues(alpha: 0.3 + pulse * 0.3)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 15);
    canvas.drawCircle(center, radius * 0.15, coreGlow);

    final corePaint = Paint()
      ..color = JarvisTheme.accent.withValues(alpha: 0.8 + pulse * 0.2);
    canvas.drawCircle(center, radius * 0.08, corePaint);
  }

  @override
  bool shouldRepaint(covariant ArcReactorPainter oldDelegate) => true;
}
