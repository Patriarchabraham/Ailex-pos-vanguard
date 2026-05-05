// HomeScreen.tsx — Main dashboard screen

import React, { useRef, useEffect } from 'react';
import {
  View, Text, ScrollView, TouchableOpacity,
  StyleSheet, Dimensions, Linking, Animated
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { LinearGradient } from 'expo-linear-gradient';
import { Ionicons } from '@expo/vector-icons';
import { COLORS } from '../App';

const { width } = Dimensions.get('window');

const STATS = [
  { num: '2847', label: 'Vittime aiutate', suffix: '+' },
  { num: '94',   label: 'Casi risolti',    suffix: '%' },
  { num: '28',   label: 'Anni esperienza', suffix: '' },
  { num: '15',   label: 'Sedi operative',  suffix: '' },
];

const QUICK_ACTIONS = [
  { icon: 'call',         label: 'Chiama ORA',       color: COLORS.red,    action: 'call' },
  { icon: 'document',     label: 'Denuncia',          color: COLORS.accent, action: 'report' },
  { icon: 'shield',       label: 'Consulenza',        color: '#1ea0c3',     action: 'services' },
  { icon: 'help-circle',  label: 'FAQ',               color: '#7c6fe0',     action: 'faq' },
];

export default function HomeScreen({ navigation }: any) {
  const pulseAnim = useRef(new Animated.Value(1)).current;

  useEffect(() => {
    Animated.loop(
      Animated.sequence([
        Animated.timing(pulseAnim, { toValue: 1.06, duration: 800, useNativeDriver: true }),
        Animated.timing(pulseAnim, { toValue: 1,    duration: 800, useNativeDriver: true }),
      ])
    ).start();
  }, []);

  const handleQuickAction = (action: string) => {
    switch (action) {
      case 'call':     Linking.openURL('tel:800000000'); break;
      case 'report':   navigation.navigate('Denuncia');  break;
      case 'services': navigation.navigate('Servizi');   break;
      case 'faq':      navigation.navigate('FAQ');       break;
    }
  };

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <ScrollView showsVerticalScrollIndicator={false}>

        {/* Header */}
        <LinearGradient
          colors={[COLORS.surface, COLORS.primary]}
          style={styles.header}
        >
          <View style={styles.headerTop}>
            <View style={styles.logo}>
              <Ionicons name="shield-checkmark" size={28} color={COLORS.accent} />
              <Text style={styles.logoText}>Guardie Anti Usura</Text>
            </View>
            <Text style={styles.since}>Dal 1996</Text>
          </View>

          <Text style={styles.heroTitle}>
            Proteggiamo chi è{'\n'}
            <Text style={styles.heroTitleAccent}>vittima dell'usura</Text>
          </Text>
          <Text style={styles.heroSub}>
            Consulenza gratuita · Denuncia sicura · Supporto 24/7
          </Text>
        </LinearGradient>

        {/* Emergency CTA */}
        <Animated.View style={{ transform: [{ scale: pulseAnim }], margin: 16 }}>
          <TouchableOpacity
            style={styles.emergencyBtn}
            onPress={() => Linking.openURL('tel:800000000')}
            activeOpacity={0.85}
          >
            <LinearGradient
              colors={[COLORS.red, '#e03a00']}
              start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }}
              style={styles.emergencyGrad}
            >
              <Ionicons name="call" size={24} color="#fff" />
              <View style={{ flex: 1 }}>
                <Text style={styles.emergencyLabel}>SEI IN PERICOLO?</Text>
                <Text style={styles.emergencyNumber}>800 000 XXX</Text>
                <Text style={styles.emergencyNote}>Gratuito · Riservato · 24/7</Text>
              </View>
              <Ionicons name="chevron-forward" size={20} color="rgba(255,255,255,.6)" />
            </LinearGradient>
          </TouchableOpacity>
        </Animated.View>

        {/* Quick Actions */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Azioni Rapide</Text>
          <View style={styles.quickGrid}>
            {QUICK_ACTIONS.map((item) => (
              <TouchableOpacity
                key={item.action}
                style={styles.quickCard}
                onPress={() => handleQuickAction(item.action)}
                activeOpacity={0.8}
              >
                <View style={[styles.quickIcon, { backgroundColor: item.color + '22' }]}>
                  <Ionicons name={item.icon as any} size={26} color={item.color} />
                </View>
                <Text style={styles.quickLabel}>{item.label}</Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

        {/* Stats */}
        <LinearGradient
          colors={['rgba(13,30,58,0.8)', 'rgba(10,22,40,0.9)']}
          style={styles.statsSection}
        >
          <Text style={styles.sectionLabel}>I NOSTRI RISULTATI</Text>
          <View style={styles.statsGrid}>
            {STATS.map((s) => (
              <View key={s.label} style={styles.statItem}>
                <Text style={styles.statNum}>{s.num}{s.suffix}</Text>
                <Text style={styles.statLabel}>{s.label}</Text>
              </View>
            ))}
          </View>
        </LinearGradient>

        {/* Info Cards */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Come Possiamo Aiutarti</Text>
          {[
            { icon: 'document-text', title: 'Consulenza Legale Gratuita',
              desc: 'Avvocati specializzati valutano il tuo caso senza costi',
              color: COLORS.accent },
            { icon: 'heart',         title: 'Supporto Psicologico',
              desc: 'Psicologi ed esperti per il percorso di uscita dall\'usura',
              color: '#1ea0c3' },
            { icon: 'cash',          title: 'Assistenza Finanziaria',
              desc: 'Fondi di solidarietà e rinegoziazione debiti',
              color: '#7c6fe0' },
          ].map((card) => (
            <TouchableOpacity key={card.title} style={styles.infoCard} activeOpacity={0.8}>
              <View style={[styles.infoIcon, { backgroundColor: card.color + '20' }]}>
                <Ionicons name={card.icon as any} size={24} color={card.color} />
              </View>
              <View style={{ flex: 1 }}>
                <Text style={styles.infoTitle}>{card.title}</Text>
                <Text style={styles.infoDesc}>{card.desc}</Text>
              </View>
              <Ionicons name="chevron-forward" size={18} color={COLORS.muted} />
            </TouchableOpacity>
          ))}
        </View>

        {/* Legal Note */}
        <View style={styles.legalNote}>
          <Ionicons name="information-circle" size={16} color={COLORS.muted} />
          <Text style={styles.legalText}>
            L'usura è punita dall'Art. 644 C.P. con pena fino a 10 anni.
            Se sei vittima, la legge è dalla tua parte.
          </Text>
        </View>

        <View style={{ height: 20 }} />
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container:      { flex: 1, backgroundColor: COLORS.primary },
  header:         { padding: 24, paddingBottom: 32 },
  headerTop:      { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 },
  logo:           { flexDirection: 'row', alignItems: 'center', gap: 10 },
  logoText:       { color: COLORS.text, fontSize: 16, fontWeight: '700' },
  since:          { color: COLORS.muted, fontSize: 12 },
  heroTitle:      { fontSize: 28, fontWeight: '900', color: COLORS.text, lineHeight: 34, marginBottom: 10 },
  heroTitleAccent:{ color: COLORS.accent },
  heroSub:        { color: COLORS.muted, fontSize: 14, lineHeight: 20 },
  emergencyBtn:   { borderRadius: 14, overflow: 'hidden', elevation: 8, shadowColor: COLORS.red, shadowOpacity: .5, shadowRadius: 12 },
  emergencyGrad:  { flexDirection: 'row', alignItems: 'center', padding: 18, gap: 14 },
  emergencyLabel: { color: 'rgba(255,255,255,.7)', fontSize: 10, fontWeight: '700', letterSpacing: 1.5, textTransform: 'uppercase' },
  emergencyNumber:{ color: '#fff', fontSize: 22, fontWeight: '900', letterSpacing: .5 },
  emergencyNote:  { color: 'rgba(255,255,255,.6)', fontSize: 11 },
  section:        { padding: 16 },
  sectionTitle:   { color: COLORS.text, fontSize: 18, fontWeight: '700', marginBottom: 14 },
  sectionLabel:   { color: COLORS.accent, fontSize: 11, fontWeight: '700', letterSpacing: 1.5, textTransform: 'uppercase', marginBottom: 16, textAlign: 'center' },
  quickGrid:      { flexDirection: 'row', flexWrap: 'wrap', gap: 12 },
  quickCard:      { width: (width - 56) / 2, backgroundColor: COLORS.surface, borderRadius: 14, padding: 18, alignItems: 'center', borderWidth: 1, borderColor: COLORS.border },
  quickIcon:      { width: 52, height: 52, borderRadius: 26, alignItems: 'center', justifyContent: 'center', marginBottom: 10 },
  quickLabel:     { color: COLORS.text, fontSize: 13, fontWeight: '600', textAlign: 'center' },
  statsSection:   { margin: 16, borderRadius: 16, padding: 24, borderWidth: 1, borderColor: COLORS.border },
  statsGrid:      { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' },
  statItem:       { width: '48%', marginBottom: 16, alignItems: 'center' },
  statNum:        { fontSize: 28, fontWeight: '900', color: COLORS.accent },
  statLabel:      { color: COLORS.muted, fontSize: 11, textAlign: 'center', marginTop: 4 },
  infoCard:       { flexDirection: 'row', alignItems: 'center', backgroundColor: COLORS.surface, borderRadius: 12, padding: 16, marginBottom: 10, gap: 14, borderWidth: 1, borderColor: COLORS.border },
  infoIcon:       { width: 44, height: 44, borderRadius: 22, alignItems: 'center', justifyContent: 'center' },
  infoTitle:      { color: COLORS.text, fontSize: 14, fontWeight: '600', marginBottom: 3 },
  infoDesc:       { color: COLORS.muted, fontSize: 12, lineHeight: 17 },
  legalNote:      { flexDirection: 'row', gap: 8, margin: 16, padding: 14, backgroundColor: 'rgba(212,175,55,.06)', borderRadius: 10, borderWidth: 1, borderColor: 'rgba(212,175,55,.15)' },
  legalText:      { color: COLORS.muted, fontSize: 11, lineHeight: 16, flex: 1 },
});
