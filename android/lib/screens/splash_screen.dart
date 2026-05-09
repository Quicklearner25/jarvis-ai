import 'package:flutter/material.dart';
import '../theme/jarvis_theme.dart';

/// Boot/Splash screen with arc reactor animation
class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen>
    with TickerProviderStateMixin {
  late AnimationController _pulseController;
  late AnimationController _rotateController;
  late AnimationController _fadeController;
  late Animation<double> _pulseAnimation;
  late Animation<double> _fadeAnimation;
  
  String _statusText = 'Initializing neural networks...';
  final List<String> _bootMessages = [
    'Initializing neural networks...',
    'Loading language models...',
    'Calibrating voice recognition...',
    'Connecting to AI engine...',
    'All systems operational.',
  ];

  @override
  void initState() {
    super.initState();
    
    _pulseController = AnimationController(
      duration: const Duration(seconds: 2),
      vsync: this,
    )..repeat(reverse: true);
    
    _rotateController = AnimationController(
      duration: const Duration(seconds: 4),
      vsync: this,
    )..repeat();
    
    _fadeController = AnimationController(
      duration: const Duration(milliseconds: 500),
      vsync: this,
    );
    
    _pulseAnimation = Tween<double>(begin: 0.6, end: 1.0).animate(
      CurvedAnimation(parent: _pulseController, curve: Curves.easeInOut),
    );
    
    _fadeAnimation = Tween<double>(begin: 1.0, end: 0.0).animate(
      CurvedAnimation(parent: _fadeController, curve: Curves.easeOut),
    );

    _runBootSequence();
  }

  Future<void> _runBootSequence() async {
    for (int i = 0; i < _bootMessages.length; i++) {
      await Future.delayed(const Duration(milliseconds: 600));
      if (mounted) setState(() => _statusText = _bootMessages[i]);
    }
    
    await Future.delayed(const Duration(milliseconds: 800));
    _fadeController.forward();
    await Future.delayed(const Duration(milliseconds: 500));
    
    if (mounted) {
      Navigator.of(context).pushReplacementNamed('/home');
    }
  }

  @override
  void dispose() {
    _pulseController.dispose();
    _rotateController.dispose();
    _fadeController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: JarvisTheme.bgPrimary,
      body: FadeTransition(
        opacity: ReverseAnimation(_fadeAnimation),
        child: Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              // Arc Reactor
              SizedBox(
                width: 150,
                height: 150,
                child: Stack(
                  alignment: Alignment.center,
                  children: [
                    // Outer ring
                    RotationTransition(
                      turns: _rotateController,
                      child: Container(
                        width: 140,
                        height: 140,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          border: Border.all(
                            color: JarvisTheme.accentPrimary.withOpacity(0.3),
                            width: 2,
                            strokeAlign: BorderSide.strokeAlignOutside,
                          ),
                        ),
                      ),
                    ),
                    // Middle ring
                    RotationTransition(
                      turns: ReverseAnimation(_rotateController),
                      child: Container(
                        width: 100,
                        height: 100,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          border: Border.all(
                            color: JarvisTheme.accentSecondary.withOpacity(0.5),
                            width: 1.5,
                          ),
                        ),
                      ),
                    ),
                    // Core glow
                    AnimatedBuilder(
                      animation: _pulseAnimation,
                      builder: (context, child) {
                        return Container(
                          width: 40,
                          height: 40,
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            color: JarvisTheme.accentPrimary,
                            boxShadow: [
                              BoxShadow(
                                color: JarvisTheme.accentPrimary
                                    .withOpacity(_pulseAnimation.value * 0.6),
                                blurRadius: 30 * _pulseAnimation.value,
                                spreadRadius: 10 * _pulseAnimation.value,
                              ),
                            ],
                          ),
                        );
                      },
                    ),
                  ],
                ),
              ),
              
              const SizedBox(height: 40),
              
              // Title
              Text(
                'J.A.R.V.I.S',
                style: TextStyle(
                  fontFamily: 'Orbitron',
                  fontSize: 36,
                  fontWeight: FontWeight.w900,
                  color: JarvisTheme.accentPrimary,
                  letterSpacing: 8,
                  shadows: [
                    Shadow(
                      color: JarvisTheme.accentPrimary.withOpacity(0.5),
                      blurRadius: 20,
                    ),
                  ],
                ),
              ),
              
              const SizedBox(height: 8),
              
              Text(
                'JUST A RATHER VERY INTELLIGENT SYSTEM',
                style: TextStyle(
                  fontSize: 10,
                  color: JarvisTheme.textMuted,
                  letterSpacing: 4,
                ),
              ),
              
              const SizedBox(height: 40),
              
              // Progress bar
              SizedBox(
                width: 250,
                child: LinearProgressIndicator(
                  backgroundColor: JarvisTheme.accentPrimary.withOpacity(0.1),
                  valueColor: AlwaysStoppedAnimation(JarvisTheme.accentPrimary),
                  minHeight: 2,
                ),
              ),
              
              const SizedBox(height: 16),
              
              // Status text
              Text(
                _statusText,
                style: TextStyle(
                  fontFamily: 'JetBrains Mono',
                  fontSize: 12,
                  color: JarvisTheme.textMuted,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
