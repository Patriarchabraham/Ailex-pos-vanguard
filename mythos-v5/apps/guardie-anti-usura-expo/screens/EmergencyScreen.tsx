// EmergencyScreen.tsx — SOS emergency screen

import React, { useRef, useEffect } from 'react';
import { View, Text, TouchableOpacity, StyleSheet, Linking, Animated, Vibration } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { LinearGradient } from 'expo-linear-gradient';
import * as Haptics from 'expo-haptics';
import { COLORS } from '../App';

export default function EmergencyScreen() {
  const pulseAnim = useRef(new Animated.Value(1)).current;
  const fadeAnim  = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    Animated.timing(fadeAnim, { toValue: 1, duration: 600, useNativeDriver: true }).start();
    Animated.loop(
      Animated.sequence([
        Animated.timing(pulseAnim, { toValue: 1.12, duration: 700, useNativeDriver: true }),
        Animated.timing(pulseAnim, { toValue: 1,    duration: 700, useNativeDriver: true }),
      ])
    ).start();
  }, []);

  const handleEmergencyCall = async () => {
    await Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Heavy);
    Vibration.vibrate([0, 100, 50, 100]);
    Linking.openURL('tel:800000000');
  };

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <LinearGradient
        colors={[COLORS.primary, '#1a0505', COLORS.primary]}
        style={styles.gradient}
      >
        <Animated.View style={[styles.content, { opacity: fadeAnim }]}>

          {/* Header */}
          <View style={styles.header}>
            <View style={styles.badge}>
              <Text style={styles.badgeText}>⚠ LINEA DI EMERGENZA</Text>
            </View>
            <Text style={styles.title}>Sei in{'\n'}<Text style={{ color: COLORS.accent }}>pericolo</Text>?</Text>
            <Text style={styles.subtitle}>
              Non aspettare. Chiama adesso — è gratuito e riservato.
              I nostri esperti sono disponibili 24 ore su 24.
            </Text>
          </View>

          {/* SOS Button */}
          <Animated.View style={{ transform: [{ scale: pulseAnim }] }}>
            <TouchableOpacity
              style={styles.sosButton}
              onPress={handleEmergencyCall}
              activeOpacity={0.85}
            >
              <View style={styles.sosInner}>
                <Ionicons name="call" size={42} color="#fff" />
                <Text style={styles.sosText}>CHIAMA ORA</Text>
                <Text style={styles.sosNumber}>800 000 XXX</Text>
                <Text style={styles.sosFree}>GRATUITO</Text>
              </View>
            </TouchableOpacity>
          </Animated.View>

          {/* Info pills */}
          <View style={styles.pills}>
            {['Gratuito', 'Riservato', '24/7', 'Anonimo'].map((t) => (
              <View key={t} style={styles.pill}>
                <Text style={styles.pillText}>✓ {t}</Text>
              </View>
            ))}
          </View>

          {/* What to expect */}
          <View style={styles.infoCard}>
            <Text style={styles.infoTitle}>Cosa succede quando chiami</Text>
            {[
              'Un esperto risponde entro pochi squilli',
              'La chiamata è completamente riservata',
              'Valutazione gratuita della tua situazione',
              'Supporto immediato e concreto',
            ].map((item, i) => (
              <View key={i} style={styles.infoItem}>
                <Text style={styles.infoNum}>{i + 1}</Text>
                <Text style={styles.infoText}>{item}</Text>
              </View>
            ))}
          </View>

          {/* Alternative: WhatsApp */}
          <TouchableOpacity
            style={styles.altBtn}
            onPress={() => Linking.openURL('https://wa.me/39800000000')}
          >
            <Ionicons name="logo-whatsapp" size={20} color="#25D366" />
            <Text style={styles.altBtnText}>Scrivi su WhatsApp</Text>
          </TouchableOpacity>

        </Animated.View>
      </LinearGradient>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container:   { flex: 1, backgroundColor: COLORS.primary },
  gradient:    { flex: 1 },
  content:     { flex: 1, padding: 24, alignItems: 'center' },
  header:      { alignItems: 'center', marginBottom: 32 },
  badge:       { backgroundColor: 'rgba(204,51,0,.2)', borderWidth: 1, borderColor: 'rgba(204,51,0,.4)', borderRadius: 99, paddingHorizontal: 16, paddingVertical: 6, marginBottom: 16 },
  badgeText:   { color: COLORS.red, fontSize: 11, fontWeight: '700', letterSpacing: 1.5 },
  title:       { fontSize: 38, fontWeight: '900', color: COLORS.text, textAlign: 'center', lineHeight: 44, marginBottom: 12 },
  subtitle:    { color: COLORS.muted, fontSize: 14, textAlign: 'center', lineHeight: 20 },
  sosButton:   { width: 200, height: 200, borderRadius: 100, backgroundColor: COLORS.red, elevation: 20, shadowColor: COLORS.red, shadowOpacity: .7, shadowRadius: 30, marginBottom: 24 },
  sosInner:    { flex: 1, alignItems: 'center', justifyContent: 'center', gap: 4 },
  sosText:     { color: '#fff', fontSize: 13, fontWeight: '900', letterSpacing: 2 },
  sosNumber:   { color: '#fff', fontSize: 20, fontWeight: '900' },
  sosFree:     { color: 'rgba(255,255,255,.7)', fontSize: 10, letterSpacing: 1.5 },
  pills:       { flexDirection: 'row', gap: 8, flexWrap: 'wrap', justifyContent: 'center', marginBottom: 24 },
  pill:        { backgroundColor: 'rgba(212,175,55,.12)', borderRadius: 99, paddingHorizontal: 14, paddingVertical: 6, borderWidth: 1, borderColor: COLORS.border },
  pillText:    { color: COLORS.accent, fontSize: 12, fontWeight: '600' },
  infoCard:    { backgroundColor: COLORS.surface, borderRadius: 16, padding: 20, width: '100%', marginBottom: 16, borderWidth: 1, borderColor: COLORS.border },
  infoTitle:   { color: COLORS.text, fontSize: 15, fontWeight: '700', marginBottom: 14 },
  infoItem:    { flexDirection: 'row', gap: 12, marginBottom: 10, alignItems: 'flex-start' },
  infoNum:     { width: 24, height: 24, backgroundColor: COLORS.accent, borderRadius: 12, textAlign: 'center', lineHeight: 24, fontSize: 12, fontWeight: '900', color: COLORS.primary },
  infoText:    { color: COLORS.muted, fontSize: 13, flex: 1, lineHeight: 18 },
  altBtn:      { flexDirection: 'row', gap: 10, alignItems: 'center', backgroundColor: 'rgba(37,211,102,.1)', borderRadius: 12, padding: 14, borderWidth: 1, borderColor: 'rgba(37,211,102,.3)', width: '100%', justifyContent: 'center' },
  altBtnText:  { color: '#25D366', fontSize: 14, fontWeight: '600' },
});
