// ServicesScreen.tsx + FAQScreen.tsx — combined for brevity

import React, { useState } from 'react';
import { View, Text, ScrollView, TouchableOpacity, StyleSheet, Linking } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { LinearGradient } from 'expo-linear-gradient';
import { COLORS } from '../App';

const SERVICES = [
  {
    icon: 'document-text', color: COLORS.accent, title: 'Consulenza Legale Gratuita',
    desc: 'Avvocati specializzati in diritto penale antiusura. Prima consulenza sempre gratuita. Assistenza completa dall\'esposto alla sentenza definitiva.',
    cta: 'Prenota Consulenza',
  },
  {
    icon: 'heart', color: '#1ea0c3', title: 'Supporto Psicologico',
    desc: 'Psicologi ed esperti ti accompagnano nel percorso di uscita dall\'usura. Supporto per te e per la tua famiglia durante tutto il procedimento.',
    cta: 'Richiedi Supporto',
  },
  {
    icon: 'cash', color: '#7c6fe0', title: 'Assistenza Finanziaria',
    desc: 'Accesso ai Fondi di Solidarietà statali (L.108/1996), rinegoziazione debiti, percorso di recupero economico e reinserimento lavorativo.',
    cta: 'Valuta Situazione',
  },
  {
    icon: 'people', color: '#2ecc71', title: '15 Sedi in Italia',
    desc: 'Da Milano a Palermo, una sede Guardie Anti Usura è sempre raggiungibile per una consulenza in presenza. Copertura su tutto il territorio nazionale.',
    cta: 'Trova la sede più vicina',
  },
];

export function ServicesScreen() {
  return (
    <SafeAreaView style={s.container} edges={['top']}>
      <ScrollView showsVerticalScrollIndicator={false}>
        <LinearGradient colors={[COLORS.surface, COLORS.primary]} style={s.header}>
          <Text style={s.headerLabel}>SEMPRE GRATUITI</Text>
          <Text style={s.headerTitle}>I Nostri Servizi</Text>
          <Text style={s.headerSub}>Ogni servizio è completamente gratuito per le vittime dell'usura</Text>
        </LinearGradient>

        <View style={s.list}>
          {SERVICES.map((svc) => (
            <View key={svc.title} style={s.card}>
              <View style={[s.iconWrap, { backgroundColor: svc.color + '20' }]}>
                <Ionicons name={svc.icon as any} size={28} color={svc.color} />
              </View>
              <Text style={s.cardTitle}>{svc.title}</Text>
              <Text style={s.cardDesc}>{svc.desc}</Text>
              <TouchableOpacity
                style={[s.cardCta, { borderColor: svc.color + '60' }]}
                onPress={() => Linking.openURL('tel:800000000')}
              >
                <Text style={[s.cardCtaText, { color: svc.color }]}>{svc.cta} →</Text>
              </TouchableOpacity>
            </View>
          ))}
        </View>

        <TouchableOpacity style={s.emergBtn} onPress={() => Linking.openURL('tel:800000000')}>
          <Ionicons name="call" size={20} color={COLORS.primary} />
          <Text style={s.emergBtnText}>Chiama ORA — 800 000 XXX — Gratuito 24/7</Text>
        </TouchableOpacity>

        <View style={{ height: 24 }} />
      </ScrollView>
    </SafeAreaView>
  );
}

const FAQS = [
  { q: 'Cosa prevede la legge sull\'usura?', a: 'L\'Art. 644 del Codice Penale punisce l\'usura con reclusione da 2 a 10 anni e multa da €5.000 a €30.000. La legge 108/1996 definisce il tasso soglia — oltre cui il prestito è automaticamente usurario.' },
  { q: 'Chi può denunciare l\'usura?', a: 'Qualsiasi cittadino vittima di usura può denunciare — anche anonimamente. Possono denunciare: privati, imprenditori, artigiani, commercianti, ma anche parenti di vittime dirette.' },
  { q: 'Cosa succede dopo la denuncia?', a: 'Scattano protezioni immediate: il debito viene sospeso, accesso al Fondo di Solidarietà per liquidità immediata, indagini delle forze dell\'ordine con possibili misure cautelari.' },
  { q: 'Rischio di perdere casa o attività?', a: 'No. Il Fondo di Solidarietà garantisce prestiti a tasso zero per continuare l\'attività durante il processo. I nostri avvocati attiveranno tutte le protezioni disponibili.' },
  { q: 'Devo restituire i soldi all\'usuraio?', a: 'No. I contratti usurari sono nulli ab origine (Art. 1418 c.c.). Non sei obbligato a pagare gli interessi e in molti casi nemmeno il capitale.' },
  { q: 'Il servizio è davvero gratuito?', a: 'Sì, completamente. Guardie Anti Usura non chiede nessun compenso alle vittime. Ogni consulenza, ogni assistenza legale e ogni supporto è interamente gratuito.' },
];

export function FAQScreen() {
  const [open, setOpen] = useState<number | null>(null);
  return (
    <SafeAreaView style={s.container} edges={['top']}>
      <ScrollView showsVerticalScrollIndicator={false}>
        <LinearGradient colors={[COLORS.surface, COLORS.primary]} style={s.header}>
          <Text style={s.headerLabel}>DOMANDE FREQUENTI</Text>
          <Text style={s.headerTitle}>Conosci i Tuoi Diritti</Text>
        </LinearGradient>
        <View style={s.faqList}>
          {FAQS.map((faq, i) => (
            <View key={i} style={[s.faqItem, open === i && s.faqItemOpen]}>
              <TouchableOpacity style={s.faqQ} onPress={() => setOpen(open === i ? null : i)}>
                <Text style={s.faqQText}>{faq.q}</Text>
                <Ionicons
                  name={open === i ? 'remove' : 'add'}
                  size={20} color={COLORS.accent}
                />
              </TouchableOpacity>
              {open === i && (
                <Text style={s.faqA}>{faq.a}</Text>
              )}
            </View>
          ))}
        </View>
        <View style={{ height: 24 }} />
      </ScrollView>
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  container:    { flex: 1, backgroundColor: COLORS.primary },
  header:       { padding: 24, paddingBottom: 28, alignItems: 'center' },
  headerLabel:  { color: COLORS.accent, fontSize: 10, fontWeight: '700', letterSpacing: 1.5, marginBottom: 8 },
  headerTitle:  { fontSize: 24, fontWeight: '900', color: COLORS.text, textAlign: 'center', marginBottom: 8 },
  headerSub:    { color: COLORS.muted, fontSize: 13, textAlign: 'center', lineHeight: 18 },
  list:         { padding: 16, gap: 14 },
  card:         { backgroundColor: COLORS.surface, borderRadius: 16, padding: 22, borderWidth: 1, borderColor: COLORS.border },
  iconWrap:     { width: 52, height: 52, borderRadius: 26, alignItems: 'center', justifyContent: 'center', marginBottom: 14 },
  cardTitle:    { fontSize: 16, fontWeight: '700', color: COLORS.text, marginBottom: 8 },
  cardDesc:     { color: COLORS.muted, fontSize: 13, lineHeight: 19, marginBottom: 14 },
  cardCta:      { borderWidth: 1, borderRadius: 8, padding: 10, alignItems: 'center' },
  cardCtaText:  { fontSize: 13, fontWeight: '700' },
  emergBtn:     { flexDirection: 'row', gap: 10, alignItems: 'center', justifyContent: 'center', backgroundColor: COLORS.accent, margin: 16, borderRadius: 12, padding: 16 },
  emergBtnText: { color: COLORS.primary, fontSize: 13, fontWeight: '700' },
  faqList:      { padding: 16, gap: 10 },
  faqItem:      { backgroundColor: COLORS.surface, borderRadius: 12, overflow: 'hidden', borderWidth: 1, borderColor: COLORS.border },
  faqItemOpen:  { borderColor: COLORS.accent },
  faqQ:         { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', padding: 16, gap: 12 },
  faqQText:     { color: COLORS.text, fontSize: 14, fontWeight: '600', flex: 1, lineHeight: 20 },
  faqA:         { color: COLORS.muted, fontSize: 13, lineHeight: 19, padding: 16, paddingTop: 0 },
});

export default ServicesScreen;
