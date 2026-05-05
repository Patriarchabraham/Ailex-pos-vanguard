// home_screen.dart

import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:url_launcher/url_launcher.dart';
import '../main.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: CustomScrollView(
        slivers: [
          // Hero App Bar
          SliverAppBar(
            expandedHeight: 280,
            pinned: true,
            backgroundColor: kNavy2,
            flexibleSpace: FlexibleSpaceBar(
              background: Container(
                decoration: const BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: [kNavy2, kNavy, Color(0xFF0D1630)],
                  ),
                ),
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(24, 80, 24, 24),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(children: [
                        const Icon(Icons.shield_outlined, color: kGold, size: 28),
                        const SizedBox(width: 10),
                        Text('Guardie Anti Usura',
                          style: GoogleFonts.inter(color: kText, fontSize: 16, fontWeight: FontWeight.w700)),
                        const Spacer(),
                        Text('Dal 1996', style: TextStyle(color: kMuted, fontSize: 12)),
                      ]),
                      const SizedBox(height: 20),
                      Text('Proteggiamo chi è\nvittima dell\'usura',
                        style: GoogleFonts.playfairDisplay(
                          fontSize: 26, fontWeight: FontWeight.w900, color: kText, height: 1.2)),
                      const SizedBox(height: 8),
                      Text('Consulenza gratuita · Denuncia sicura · 24/7',
                        style: TextStyle(color: kMuted, fontSize: 13)),
                    ],
                  ),
                ),
              ),
            ),
          ),

          SliverPadding(
            padding: const EdgeInsets.all(16),
            sliver: SliverList(delegate: SliverChildListDelegate([

              // Emergency CTA
              _EmergencyCard().animate().fadeIn(duration: 400.ms).slideY(begin: .2),
              const SizedBox(height: 20),

              // Quick Actions
              Text('Azioni Rapide', style: Theme.of(context).textTheme.titleLarge).animate().fadeIn(),
              const SizedBox(height: 12),
              _QuickActions().animate().fadeIn(delay: 200.ms),
              const SizedBox(height: 24),

              // Stats
              _StatsCard().animate().fadeIn(delay: 300.ms),
              const SizedBox(height: 24),

              // Services preview
              Text('Come Possiamo Aiutarti', style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 12),
              ..._serviceCards(context),

              // Legal note
              Container(
                margin: const EdgeInsets.only(top: 16),
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: kGold.withOpacity(.06),
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(color: kGold.withOpacity(.2)),
                ),
                child: Row(children: [
                  const Icon(Icons.info_outline, color: kMuted, size: 16),
                  const SizedBox(width: 8),
                  Expanded(child: Text(
                    'L\'usura è punita dall\'Art. 644 C.P. con fino a 10 anni di reclusione.',
                    style: TextStyle(color: kMuted, fontSize: 11),
                  )),
                ]),
              ),
              const SizedBox(height: 30),
            ])),
          ),
        ],
      ),
    );
  }

  List<Widget> _serviceCards(BuildContext context) => [
    _ServiceCard(icon: Icons.description, color: kGold,
      title: 'Consulenza Legale Gratuita',
      desc: 'Avvocati specializzati valutano il tuo caso senza costi'),
    const SizedBox(height: 10),
    _ServiceCard(icon: Icons.favorite, color: const Color(0xFF1EA0C3),
      title: 'Supporto Psicologico',
      desc: 'Psicologi ed esperti per il percorso di uscita dall\'usura'),
    const SizedBox(height: 10),
    _ServiceCard(icon: Icons.account_balance_wallet, color: const Color(0xFF7C6FE0),
      title: 'Assistenza Finanziaria',
      desc: 'Fondi di solidarietà e rinegoziazione debiti'),
  ];
}

class _EmergencyCard extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: () => launchUrl(Uri.parse('tel:800000000')),
      child: Container(
        decoration: BoxDecoration(
          gradient: const LinearGradient(colors: [kRed, Color(0xFFE03A00)]),
          borderRadius: BorderRadius.circular(14),
          boxShadow: [BoxShadow(color: kRed.withOpacity(.4), blurRadius: 20, spreadRadius: 2)],
        ),
        padding: const EdgeInsets.all(18),
        child: Row(children: [
          const Icon(Icons.call, color: Colors.white, size: 28),
          const SizedBox(width: 14),
          Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text('SEI IN PERICOLO?',
              style: const TextStyle(color: Colors.white70, fontSize: 10, letterSpacing: 1.5, fontWeight: FontWeight.w700)),
            Text('800 000 XXX',
              style: GoogleFonts.playfairDisplay(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w900)),
            const Text('Gratuito · Riservato · 24/7',
              style: TextStyle(color: Colors.white60, fontSize: 11)),
          ])),
          const Icon(Icons.chevron_right, color: Colors.white60),
        ]),
      ),
    );
  }
}

class _QuickActions extends StatelessWidget {
  static const _items = [
    {'icon': Icons.call,         'label': 'Chiama ORA',  'color': kRed},
    {'icon': Icons.description,  'label': 'Denuncia',    'color': kGold},
    {'icon': Icons.shield,       'label': 'Consulenza',  'color': Color(0xFF1EA0C3)},
    {'icon': Icons.help,         'label': 'FAQ',         'color': Color(0xFF7C6FE0)},
  ];

  @override
  Widget build(BuildContext context) {
    return Row(
      children: _items.map((item) => Expanded(
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 4),
          child: GestureDetector(
            onTap: () {
              if (item['icon'] == Icons.call) launchUrl(Uri.parse('tel:800000000'));
            },
            child: Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: kNavy2,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: kBorder),
              ),
              child: Column(mainAxisSize: MainAxisSize.min, children: [
                Icon(item['icon'] as IconData, color: item['color'] as Color, size: 24),
                const SizedBox(height: 8),
                Text(item['label'] as String,
                  textAlign: TextAlign.center,
                  style: const TextStyle(color: kText, fontSize: 11, fontWeight: FontWeight.w600)),
              ]),
            ),
          ),
        ),
      )).toList(),
    );
  }
}

class _StatsCard extends StatelessWidget {
  static const _stats = [
    {'n': '2847+', 'l': 'Vittime\naiutate'},
    {'n': '94%',   'l': 'Casi\nrisolti'},
    {'n': '28',    'l': 'Anni\nesperienza'},
    {'n': '15',    'l': 'Sedi\noperative'},
  ];

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: kNavy2, borderRadius: BorderRadius.circular(16),
        border: Border.all(color: kBorder),
      ),
      child: Column(children: [
        Text('I NOSTRI RISULTATI',
          style: TextStyle(color: kGold, fontSize: 10, fontWeight: FontWeight.w700, letterSpacing: 1.5)),
        const SizedBox(height: 16),
        Row(
          children: _stats.map((s) => Expanded(
            child: Column(children: [
              Text(s['n']!, style: GoogleFonts.playfairDisplay(
                color: kGold, fontSize: 22, fontWeight: FontWeight.w900)),
              const SizedBox(height: 4),
              Text(s['l']!, textAlign: TextAlign.center,
                style: TextStyle(color: kMuted, fontSize: 10)),
            ]),
          )).toList(),
        ),
      ]),
    );
  }
}

class _ServiceCard extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String title;
  final String desc;
  const _ServiceCard({required this.icon, required this.color, required this.title, required this.desc});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: kNavy2, borderRadius: BorderRadius.circular(12),
        border: Border.all(color: kBorder),
      ),
      child: Row(children: [
        Container(
          width: 44, height: 44, decoration: BoxDecoration(
            color: color.withOpacity(.15), borderRadius: BorderRadius.circular(22)),
          child: Icon(icon, color: color, size: 22),
        ),
        const SizedBox(width: 14),
        Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(title, style: const TextStyle(color: kText, fontSize: 14, fontWeight: FontWeight.w600)),
          const SizedBox(height: 3),
          Text(desc, style: TextStyle(color: kMuted, fontSize: 12)),
        ])),
        Icon(Icons.chevron_right, color: kMuted, size: 18),
      ]),
    );
  }
}
