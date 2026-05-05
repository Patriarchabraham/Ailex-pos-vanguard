// emergency_screen.dart + report_screen.dart + services_screen.dart + faq_screen.dart

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:url_launcher/url_launcher.dart';
import '../main.dart';

// ── Emergency Screen ──────────────────────────────────────────────

class EmergencyScreen extends StatefulWidget {
  const EmergencyScreen({super.key});
  @override
  State<EmergencyScreen> createState() => _EmergencyScreenState();
}

class _EmergencyScreenState extends State<EmergencyScreen>
    with SingleTickerProviderStateMixin {
  late AnimationController _ctrl;
  late Animation<double> _scale;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(vsync: this, duration: const Duration(milliseconds: 800))
      ..repeat(reverse: true);
    _scale = Tween(begin: 1.0, end: 1.1).animate(
      CurvedAnimation(parent: _ctrl, curve: Curves.easeInOut));
  }

  @override
  void dispose() { _ctrl.dispose(); super.dispose(); }

  Future<void> _call() async {
    HapticFeedback.heavyImpact();
    await launchUrl(Uri.parse('tel:800000000'));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter,
            colors: [kNavy, Color(0xFF1A0505), kNavy])),
        child: SafeArea(child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(children: [
            const SizedBox(height: 20),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              decoration: BoxDecoration(color: kRed.withOpacity(.2),
                borderRadius: BorderRadius.circular(99),
                border: Border.all(color: kRed.withOpacity(.5))),
              child: const Text('⚠ LINEA DI EMERGENZA',
                style: TextStyle(color: kRed, fontSize: 11, fontWeight: FontWeight.w700, letterSpacing: 1.5)),
            ),
            const SizedBox(height: 20),
            Text('Sei in', style: GoogleFonts.playfairDisplay(fontSize: 36, fontWeight: FontWeight.w900, color: kText)),
            Text('pericolo?', style: GoogleFonts.playfairDisplay(fontSize: 36, fontWeight: FontWeight.w900, color: kGold)),
            const SizedBox(height: 12),
            Text('Non aspettare. Chiama adesso — è gratuito e riservato.',
              textAlign: TextAlign.center, style: TextStyle(color: kMuted, fontSize: 14)),
            const SizedBox(height: 36),

            // SOS Button
            ScaleTransition(
              scale: _scale,
              child: GestureDetector(
                onTap: _call,
                child: Container(
                  width: 180, height: 180, decoration: BoxDecoration(
                    shape: BoxShape.circle, color: kRed,
                    boxShadow: [BoxShadow(color: kRed.withOpacity(.7), blurRadius: 40, spreadRadius: 4)]),
                  child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                    const Icon(Icons.call, color: Colors.white, size: 44),
                    const SizedBox(height: 8),
                    const Text('CHIAMA ORA', style: TextStyle(color: Colors.white, fontSize: 12, fontWeight: FontWeight.w900, letterSpacing: 2)),
                    const SizedBox(height: 4),
                    Text('800 000 XXX', style: GoogleFonts.playfairDisplay(color: Colors.white, fontSize: 18, fontWeight: FontWeight.w900)),
                    const Text('GRATUITO', style: TextStyle(color: Colors.white60, fontSize: 9, letterSpacing: 2)),
                  ]),
                ),
              ),
            ),
            const SizedBox(height: 28),

            // Pills
            Wrap(spacing: 8, runSpacing: 8, alignment: WrapAlignment.center,
              children: ['Gratuito', 'Riservato', '24/7', 'Anonimo'].map((t) =>
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
                  decoration: BoxDecoration(color: kGold.withOpacity(.1),
                    borderRadius: BorderRadius.circular(99), border: Border.all(color: kBorder)),
                  child: Text('✓ $t', style: const TextStyle(color: kGold, fontSize: 12, fontWeight: FontWeight.w600)),
                )
              ).toList()),
            const SizedBox(height: 24),

            // Info card
            Container(
              padding: const EdgeInsets.all(20), width: double.infinity,
              decoration: BoxDecoration(color: kNavy2, borderRadius: BorderRadius.circular(16),
                border: Border.all(color: kBorder)),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                const Text('Cosa succede quando chiami',
                  style: TextStyle(color: kText, fontSize: 15, fontWeight: FontWeight.w700)),
                const SizedBox(height: 14),
                ...[
                  'Un esperto risponde entro pochi squilli',
                  'La chiamata è completamente riservata',
                  'Valutazione gratuita della tua situazione',
                  'Supporto immediato e concreto',
                ].asMap().entries.map((e) => Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Row(children: [
                    Container(width: 24, height: 24, decoration: BoxDecoration(
                      color: kGold, borderRadius: BorderRadius.circular(12)),
                      child: Center(child: Text('${e.key+1}',
                        style: const TextStyle(color: kNavy, fontSize: 12, fontWeight: FontWeight.w900)))),
                    const SizedBox(width: 12),
                    Expanded(child: Text(e.value, style: TextStyle(color: kMuted, fontSize: 13))),
                  ]),
                )),
              ]),
            ),
            const SizedBox(height: 40),
          ]),
        )),
      ),
    );
  }
}

// ── Report Screen ──────────────────────────────────────────────────

class ReportScreen extends StatefulWidget {
  const ReportScreen({super.key});
  @override
  State<ReportScreen> createState() => _ReportScreenState();
}

class _ReportScreenState extends State<ReportScreen> {
  String _type = '', _region = '';
  final _desc    = TextEditingController();
  final _contact = TextEditingController();
  bool _gdpr = false, _submitted = false;

  static const _types = ['Privato Cittadino', 'Imprenditore', 'Artigiano', 'Commerciante', 'Agricoltore'];
  static const _regions = ['Lombardia','Lazio','Campania','Sicilia','Veneto','Piemonte','Emilia-Romagna','Puglia','Toscana','Calabria'];

  void _submit() {
    if (_type.isEmpty || _region.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Seleziona tipo vittima e regione'), backgroundColor: kRed));
      return;
    }
    if (!_gdpr) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Accetta il trattamento dei dati'), backgroundColor: kRed));
      return;
    }
    setState(() => _submitted = true);
  }

  @override
  Widget build(BuildContext context) {
    if (_submitted) return Scaffold(
      body: Center(child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          const Text('✅', style: TextStyle(fontSize: 64)),
          const SizedBox(height: 16),
          Text('Segnalazione Ricevuta', style: Theme.of(context).textTheme.headlineMedium),
          const SizedBox(height: 10),
          Text('Ti risponderemo entro 24 ore.\nPer urgenze: 800 000 XXX',
            textAlign: TextAlign.center, style: TextStyle(color: kMuted)),
          const SizedBox(height: 24),
          ElevatedButton(onPressed: () => setState(() => _submitted = false),
            child: const Text('Nuova Segnalazione')),
        ]),
      )),
    );

    return Scaffold(
      appBar: AppBar(title: const Text('Denuncia Riservata'), leading: const Icon(Icons.lock, color: kGold)),
      body: SingleChildScrollView(padding: const EdgeInsets.all(16), child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(padding: const EdgeInsets.all(12), margin: const EdgeInsets.only(bottom: 20),
            decoration: BoxDecoration(color: kGold.withOpacity(.07), borderRadius: BorderRadius.circular(10),
              border: Border.all(color: kGold.withOpacity(.2))),
            child: Row(children: [
              const Icon(Icons.shield_outlined, color: kGold, size: 16),
              const SizedBox(width: 8),
              Expanded(child: Text('Dati trattati ai sensi GDPR Art.13 — Solo per finalità antiusura',
                style: TextStyle(color: kMuted, fontSize: 11))),
            ])),

          _label('Tipo di vittima *'),
          DropdownButtonFormField<String>(
            value: _type.isEmpty ? null : _type, hint: const Text('Seleziona...'),
            dropdownColor: kNavy2, decoration: const InputDecoration(),
            items: _types.map((t) => DropdownMenuItem(value: t, child: Text(t))).toList(),
            onChanged: (v) => setState(() => _type = v ?? ''),
          ),
          const SizedBox(height: 16),

          _label('Regione *'),
          DropdownButtonFormField<String>(
            value: _region.isEmpty ? null : _region, hint: const Text('Seleziona...'),
            dropdownColor: kNavy2, decoration: const InputDecoration(),
            items: _regions.map((r) => DropdownMenuItem(value: r, child: Text(r))).toList(),
            onChanged: (v) => setState(() => _region = v ?? ''),
          ),
          const SizedBox(height: 16),

          _label('Descrizione breve (facoltativa)'),
          TextField(controller: _desc, maxLines: 4,
            decoration: const InputDecoration(hintText: 'Descrivi brevemente la situazione...')),
          const SizedBox(height: 16),

          _label('Contatto riservato (facoltativo)'),
          TextField(controller: _contact,
            decoration: const InputDecoration(hintText: 'Email o telefono...')),
          const SizedBox(height: 20),

          GestureDetector(
            onTap: () => setState(() => _gdpr = !_gdpr),
            child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Checkbox(value: _gdpr, onChanged: (v) => setState(() => _gdpr = v!),
                fillColor: MaterialStateProperty.resolveWith(
                  (s) => s.contains(MaterialState.selected) ? kGold : kNavy2),
                checkColor: kNavy),
              Expanded(child: Padding(
                padding: const EdgeInsets.only(top: 12),
                child: Text('Accetto il trattamento dati per le sole finalità di contrasto all\'usura. *',
                  style: TextStyle(color: kMuted, fontSize: 12)),
              )),
            ]),
          ),
          const SizedBox(height: 24),

          SizedBox(width: double.infinity, child: ElevatedButton.icon(
            onPressed: _submit,
            icon: const Icon(Icons.lock, size: 18),
            label: const Text('Invia Segnalazione Sicura'),
          )),
          const SizedBox(height: 12),
          Center(child: Text('Risposta entro 24 ore · Chiama: 800 000 XXX',
            style: TextStyle(color: kMuted, fontSize: 11))),
          const SizedBox(height: 40),
        ],
      )),
    );
  }

  Widget _label(String t) => Padding(
    padding: const EdgeInsets.only(bottom: 7),
    child: Text(t, style: const TextStyle(color: kMuted, fontSize: 11, fontWeight: FontWeight.w700, letterSpacing: 1)),
  );
}

// ── Services Screen ────────────────────────────────────────────────

class ServicesScreen extends StatelessWidget {
  const ServicesScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('I Nostri Servizi')),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        ...[
          {'icon': Icons.description, 'color': kGold, 'badge': 'Gratuito',
           'title': 'Consulenza Legale', 'desc': 'Avvocati specializzati in diritto penale antiusura. Prima consulenza sempre gratuita. Assistenza completa fino alla sentenza.'},
          {'icon': Icons.favorite, 'color': const Color(0xFF1EA0C3), 'badge': 'Gratuito',
           'title': 'Supporto Psicologico', 'desc': 'Psicologi ed esperti ti accompagnano nel percorso di uscita dall\'usura e supportano la tua famiglia.'},
          {'icon': Icons.account_balance_wallet, 'color': const Color(0xFF7C6FE0), 'badge': 'Gratuito',
           'title': 'Assistenza Finanziaria', 'desc': 'Accesso ai Fondi di Solidarietà statali (L.108/1996), rinegoziazione debiti, recupero economico.'},
          {'icon': Icons.location_on, 'color': const Color(0xFF2ECC71), 'badge': '15 sedi',
           'title': 'Sedi in Tutta Italia', 'desc': 'Da Milano a Palermo. Una sede Guardie Anti Usura è sempre raggiungibile per consulenza in presenza.'},
        ].map((s) => Container(
          margin: const EdgeInsets.only(bottom: 12),
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(color: kNavy2, borderRadius: BorderRadius.circular(16), border: Border.all(color: kBorder)),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              Container(width: 44, height: 44, decoration: BoxDecoration(
                color: (s['color'] as Color).withOpacity(.15), borderRadius: BorderRadius.circular(22)),
                child: Icon(s['icon'] as IconData, color: s['color'] as Color, size: 22)),
              const SizedBox(width: 12),
              Expanded(child: Text(s['title'] as String, style: const TextStyle(color: kText, fontSize: 16, fontWeight: FontWeight.w700))),
              Container(padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                decoration: BoxDecoration(color: kGold.withOpacity(.15), borderRadius: BorderRadius.circular(99)),
                child: Text(s['badge'] as String, style: const TextStyle(color: kGold, fontSize: 11, fontWeight: FontWeight.w700))),
            ]),
            const SizedBox(height: 10),
            Text(s['desc'] as String, style: TextStyle(color: kMuted, fontSize: 13, height: 1.5)),
            const SizedBox(height: 12),
            GestureDetector(
              onTap: () => launchUrl(Uri.parse('tel:800000000')),
              child: Text('Contattaci →', style: TextStyle(color: s['color'] as Color, fontSize: 13, fontWeight: FontWeight.w700)),
            ),
          ]),
        )),
        const SizedBox(height: 8),
        ElevatedButton.icon(
          onPressed: () => launchUrl(Uri.parse('tel:800000000')),
          icon: const Icon(Icons.call),
          label: const Text('Chiama ORA — 800 000 XXX'),
          style: ElevatedButton.styleFrom(minimumSize: const Size.fromHeight(52)),
        ),
        const SizedBox(height: 30),
      ]),
    );
  }
}

// ── FAQ Screen ─────────────────────────────────────────────────────

class FAQScreen extends StatefulWidget {
  const FAQScreen({super.key});
  @override
  State<FAQScreen> createState() => _FAQScreenState();
}

class _FAQScreenState extends State<FAQScreen> {
  int? _open;

  static const _faqs = [
    {'q': 'Cosa prevede la legge sull\'usura?',
     'a': 'L\'Art. 644 del Codice Penale punisce l\'usura con reclusione da 2 a 10 anni e multa da €5.000 a €30.000. La legge 108/1996 definisce il tasso soglia — oltre cui il prestito è automaticamente usurario.'},
    {'q': 'Chi può denunciare l\'usura?',
     'a': 'Qualsiasi cittadino vittima di usura può denunciare, anche anonimamente. Possono denunciare privati, imprenditori, artigiani, commercianti e anche parenti di vittime dirette.'},
    {'q': 'Cosa succede dopo la denuncia?',
     'a': 'Il debito viene sospeso, si accede al Fondo di Solidarietà per liquidità immediata, le forze dell\'ordine avviano le indagini e Guardie Anti Usura vi affianca gratuitamente.'},
    {'q': 'Rischio di perdere casa o attività?',
     'a': 'Il Fondo di Solidarietà garantisce prestiti a tasso zero per continuare l\'attività durante il processo. I nostri avvocati attiveranno tutte le protezioni disponibili.'},
    {'q': 'Devo restituire i soldi all\'usuraio?',
     'a': 'No. I contratti usurari sono nulli ab origine (Art. 1418 c.c.). Non sei obbligato a pagare gli interessi e in molti casi nemmeno il capitale originale.'},
    {'q': 'Il servizio è davvero gratuito?',
     'a': 'Sì, completamente. Guardie Anti Usura non chiede nessun compenso alle vittime. Ogni consulenza, assistenza legale e supporto è interamente gratuito.'},
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('FAQ — I Tuoi Diritti')),
      body: ListView.separated(
        padding: const EdgeInsets.all(16),
        itemCount: _faqs.length,
        separatorBuilder: (_, __) => const SizedBox(height: 8),
        itemBuilder: (context, i) {
          final faq = _faqs[i];
          final open = _open == i;
          return AnimatedContainer(
            duration: const Duration(milliseconds: 250),
            decoration: BoxDecoration(
              color: kNavy2, borderRadius: BorderRadius.circular(12),
              border: Border.all(color: open ? kGold : kBorder)),
            child: Column(children: [
              GestureDetector(
                onTap: () => setState(() => _open = open ? null : i),
                child: Container(
                  padding: const EdgeInsets.all(16),
                  child: Row(children: [
                    Expanded(child: Text(faq['q']!, style: const TextStyle(color: kText, fontSize: 14, fontWeight: FontWeight.w600))),
                    Icon(open ? Icons.remove : Icons.add, color: kGold, size: 20),
                  ]),
                ),
              ),
              if (open) Padding(
                padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
                child: Text(faq['a']!, style: TextStyle(color: kMuted, fontSize: 13, height: 1.6)),
              ),
            ]),
          );
        },
      ),
    );
  }
}
