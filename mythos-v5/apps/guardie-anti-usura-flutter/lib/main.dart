// main.dart — Guardie Anti Usura Flutter App

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';
import 'screens/home_screen.dart';
import 'screens/emergency_screen.dart';
import 'screens/report_screen.dart';
import 'screens/services_screen.dart';
import 'screens/faq_screen.dart';

// ── Design Tokens ──────────────────────────────────────────────────
const kNavy      = Color(0xFF0A1628);
const kNavy2     = Color(0xFF0D1E3A);
const kGold      = Color(0xFFD4AF37);
const kGold2     = Color(0xFFF0C84E);
const kRed       = Color(0xFFCC3300);
const kText      = Color(0xFFE8EAF2);
const kMuted     = Color(0xFF8A9AB5);
const kBorder    = Color(0x33D4AF37);
const kGlass     = Color(0xCC0D1E3A);

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  SystemChrome.setSystemUIOverlayStyle(const SystemUiOverlayStyle(
    statusBarColor:           Colors.transparent,
    statusBarIconBrightness:  Brightness.light,
    systemNavigationBarColor: kNavy,
  ));
  SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp]);
  runApp(const GuardieAntiUsuraApp());
}

class GuardieAntiUsuraApp extends StatelessWidget {
  const GuardieAntiUsuraApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title:            'Guardie Anti Usura',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.dark(
          primary:   kGold,
          secondary: kRed,
          surface:   kNavy2,
          background: kNavy,
          onPrimary:  kNavy,
          onBackground: kText,
        ),
        scaffoldBackgroundColor: kNavy,
        textTheme: GoogleFonts.interTextTheme(
          ThemeData.dark().textTheme,
        ).copyWith(
          displayLarge: GoogleFonts.playfairDisplay(
            fontSize: 32, fontWeight: FontWeight.w900, color: kText,
          ),
          headlineMedium: GoogleFonts.playfairDisplay(
            fontSize: 24, fontWeight: FontWeight.w700, color: kText,
          ),
          titleLarge: GoogleFonts.playfairDisplay(
            fontSize: 18, fontWeight: FontWeight.w700, color: kText,
          ),
        ),
        appBarTheme: const AppBarTheme(
          backgroundColor: kNavy2, foregroundColor: kText,
          elevation: 0, centerTitle: true,
        ),
        navigationBarTheme: NavigationBarThemeData(
          backgroundColor: kNavy2,
          indicatorColor:  kGold.withOpacity(.15),
          labelTextStyle: MaterialStateProperty.all(
            const TextStyle(fontSize: 11, fontWeight: FontWeight.w600),
          ),
        ),
        cardTheme: CardTheme(
          color: kNavy2, elevation: 0,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
            side: const BorderSide(color: kBorder),
          ),
        ),
        inputDecorationTheme: InputDecorationTheme(
          filled: true, fillColor: kNavy2,
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(color: kBorder),
          ),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(color: kBorder),
          ),
          focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(color: kGold),
          ),
          hintStyle: const TextStyle(color: kMuted),
        ),
        elevatedButtonTheme: ElevatedButtonThemeData(
          style: ElevatedButton.styleFrom(
            backgroundColor: kGold, foregroundColor: kNavy,
            elevation: 4, shadowColor: kGold.withOpacity(.4),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
            padding: const EdgeInsets.symmetric(horizontal: 28, vertical: 14),
            textStyle: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700),
          ),
        ),
      ),
      home: const MainNavigator(),
    );
  }
}

class MainNavigator extends StatefulWidget {
  const MainNavigator({super.key});
  @override
  State<MainNavigator> createState() => _MainNavigatorState();
}

class _MainNavigatorState extends State<MainNavigator> {
  int _index = 0;

  final List<Widget> _screens = const [
    HomeScreen(),
    EmergencyScreen(),
    ReportScreen(),
    ServicesScreen(),
    FAQScreen(),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _screens[_index],
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (i) => setState(() => _index = i),
        backgroundColor: kNavy2,
        indicatorColor: kGold.withOpacity(.15),
        destinations: [
          const NavigationDestination(icon: Icon(Icons.home_outlined),     selectedIcon: Icon(Icons.home,         color: kGold), label: 'Home'),
          NavigationDestination(
            icon: Badge(label: const Text('!'), textColor: Colors.white,
              backgroundColor: kRed, child: const Icon(Icons.call_outlined)),
            selectedIcon: const Icon(Icons.call, color: kGold),
            label: 'Emergenza',
          ),
          const NavigationDestination(icon: Icon(Icons.description_outlined), selectedIcon: Icon(Icons.description, color: kGold), label: 'Denuncia'),
          const NavigationDestination(icon: Icon(Icons.shield_outlined),      selectedIcon: Icon(Icons.shield,      color: kGold), label: 'Servizi'),
          const NavigationDestination(icon: Icon(Icons.help_outline),          selectedIcon: Icon(Icons.help,        color: kGold), label: 'FAQ'),
        ],
      ),
    );
  }
}
