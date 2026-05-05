// ReportScreen.tsx — Anonymous report form

import React, { useState } from 'react';
import {
  View, Text, TextInput, ScrollView, TouchableOpacity,
  StyleSheet, Alert, KeyboardAvoidingView, Platform
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { COLORS } from '../App';

const VICTIM_TYPES = ['Privato Cittadino', 'Imprenditore', 'Artigiano', 'Commerciante', 'Agricoltore', 'Libero Professionista'];
const REGIONS = ['Lombardia', 'Lazio', 'Campania', 'Sicilia', 'Veneto', 'Piemonte', 'Emilia-Romagna', 'Puglia', 'Toscana', 'Calabria', 'Sardegna', 'Liguria', 'Marche', 'Abruzzo', 'Basilicata', 'Friuli-Venezia Giulia', 'Trentino-Alto Adige', 'Umbria', 'Molise', 'Valle d\'Aosta'];

export default function ReportScreen() {
  const [type, setType]       = useState('');
  const [region, setRegion]   = useState('');
  const [desc, setDesc]       = useState('');
  const [contact, setContact] = useState('');
  const [gdpr, setGdpr]       = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [showTypes, setShowTypes] = useState(false);
  const [showRegions, setShowRegions] = useState(false);

  const handleSubmit = () => {
    if (!type || !region) {
      Alert.alert('Campi obbligatori', 'Seleziona il tipo di vittima e la regione.');
      return;
    }
    if (!gdpr) {
      Alert.alert('Consenso richiesto', 'È necessario accettare il trattamento dei dati per procedere.');
      return;
    }
    // In production: send to API
    setSubmitted(true);
  };

  if (submitted) {
    return (
      <SafeAreaView style={styles.container} edges={['top']}>
        <View style={styles.successContainer}>
          <Text style={{ fontSize: 64 }}>✅</Text>
          <Text style={styles.successTitle}>Segnalazione Ricevuta</Text>
          <Text style={styles.successText}>
            Ti risponderemo entro 24 ore al contatto fornito.{'\n'}
            Per urgenze, chiama: 800 000 XXX
          </Text>
          <TouchableOpacity style={styles.resetBtn} onPress={() => setSubmitted(false)}>
            <Text style={styles.resetBtnText}>Nuova Segnalazione</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={{ flex: 1 }}
      >
        <ScrollView showsVerticalScrollIndicator={false}>
          <View style={styles.header}>
            <Ionicons name="lock-closed" size={28} color={COLORS.accent} />
            <Text style={styles.title}>Denuncia Riservata</Text>
            <Text style={styles.subtitle}>
              Tutti i dati sono protetti. Puoi procedere anche in forma anonima.
            </Text>
          </View>

          <View style={styles.note}>
            <Ionicons name="shield-checkmark" size={14} color={COLORS.accent} />
            <Text style={styles.noteText}>
              Dati trattati ai sensi GDPR Art.13 — Solo per finalità antiusura
            </Text>
          </View>

          <View style={styles.form}>
            {/* Tipo vittima */}
            <Text style={styles.label}>Tipo di vittima *</Text>
            <TouchableOpacity style={styles.select} onPress={() => setShowTypes(!showTypes)}>
              <Text style={type ? styles.selectValue : styles.selectPlaceholder}>
                {type || 'Seleziona...'}
              </Text>
              <Ionicons name={showTypes ? 'chevron-up' : 'chevron-down'} size={16} color={COLORS.muted} />
            </TouchableOpacity>
            {showTypes && (
              <View style={styles.dropdown}>
                {VICTIM_TYPES.map((t) => (
                  <TouchableOpacity
                    key={t}
                    style={[styles.dropdownItem, type === t && styles.dropdownItemActive]}
                    onPress={() => { setType(t); setShowTypes(false); }}
                  >
                    <Text style={[styles.dropdownText, type === t && { color: COLORS.accent }]}>{t}</Text>
                  </TouchableOpacity>
                ))}
              </View>
            )}

            {/* Regione */}
            <Text style={styles.label}>Regione *</Text>
            <TouchableOpacity style={styles.select} onPress={() => setShowRegions(!showRegions)}>
              <Text style={region ? styles.selectValue : styles.selectPlaceholder}>
                {region || 'Seleziona...'}
              </Text>
              <Ionicons name={showRegions ? 'chevron-up' : 'chevron-down'} size={16} color={COLORS.muted} />
            </TouchableOpacity>
            {showRegions && (
              <View style={styles.dropdown}>
                {REGIONS.map((r) => (
                  <TouchableOpacity
                    key={r}
                    style={[styles.dropdownItem, region === r && styles.dropdownItemActive]}
                    onPress={() => { setRegion(r); setShowRegions(false); }}
                  >
                    <Text style={[styles.dropdownText, region === r && { color: COLORS.accent }]}>{r}</Text>
                  </TouchableOpacity>
                ))}
              </View>
            )}

            {/* Descrizione */}
            <Text style={styles.label}>Descrizione breve (facoltativa)</Text>
            <TextInput
              style={[styles.input, styles.textarea]}
              placeholder="Descrivi brevemente la situazione..."
              placeholderTextColor={COLORS.muted}
              multiline
              numberOfLines={4}
              value={desc}
              onChangeText={setDesc}
              textAlignVertical="top"
            />

            {/* Contatto */}
            <Text style={styles.label}>Contatto riservato (facoltativo)</Text>
            <TextInput
              style={styles.input}
              placeholder="Email o telefono..."
              placeholderTextColor={COLORS.muted}
              value={contact}
              onChangeText={setContact}
              keyboardType="email-address"
              autoCapitalize="none"
            />

            {/* GDPR */}
            <TouchableOpacity style={styles.checkboxRow} onPress={() => setGdpr(!gdpr)}>
              <View style={[styles.checkbox, gdpr && styles.checkboxActive]}>
                {gdpr && <Ionicons name="checkmark" size={14} color={COLORS.primary} />}
              </View>
              <Text style={styles.checkboxText}>
                Accetto il trattamento dati ai sensi del GDPR per le sole finalità di contrasto all'usura. *
              </Text>
            </TouchableOpacity>

            {/* Submit */}
            <TouchableOpacity style={styles.submitBtn} onPress={handleSubmit}>
              <Ionicons name="lock-closed" size={18} color={COLORS.primary} />
              <Text style={styles.submitText}>Invia Segnalazione Sicura</Text>
            </TouchableOpacity>

            <Text style={styles.submitNote}>
              Risposta entro 24 ore · Oppure chiama: 800 000 XXX
            </Text>
          </View>
          <View style={{ height: 40 }} />
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container:          { flex: 1, backgroundColor: COLORS.primary },
  header:             { alignItems: 'center', padding: 24, paddingBottom: 16 },
  title:              { fontSize: 22, fontWeight: '800', color: COLORS.text, marginTop: 10, marginBottom: 8 },
  subtitle:           { color: COLORS.muted, fontSize: 13, textAlign: 'center', lineHeight: 18 },
  note:               { flexDirection: 'row', gap: 8, alignItems: 'center', marginHorizontal: 16, marginBottom: 16, padding: 12, backgroundColor: 'rgba(212,175,55,.07)', borderRadius: 8, borderWidth: 1, borderColor: 'rgba(212,175,55,.2)' },
  noteText:           { color: COLORS.muted, fontSize: 11, flex: 1 },
  form:               { padding: 16 },
  label:              { color: COLORS.muted, fontSize: 11, fontWeight: '700', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 7, marginTop: 16 },
  input:              { backgroundColor: COLORS.surface, borderWidth: 1, borderColor: COLORS.border, borderRadius: 10, padding: 14, color: COLORS.text, fontSize: 14 },
  textarea:           { minHeight: 90, textAlignVertical: 'top' },
  select:             { backgroundColor: COLORS.surface, borderWidth: 1, borderColor: COLORS.border, borderRadius: 10, padding: 14, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  selectValue:        { color: COLORS.text, fontSize: 14 },
  selectPlaceholder:  { color: COLORS.muted, fontSize: 14 },
  dropdown:           { backgroundColor: COLORS.surface, borderWidth: 1, borderColor: COLORS.border, borderRadius: 10, marginTop: 4, overflow: 'hidden', maxHeight: 200 },
  dropdownItem:       { padding: 14, borderBottomWidth: 1, borderBottomColor: COLORS.border },
  dropdownItemActive: { backgroundColor: 'rgba(212,175,55,.1)' },
  dropdownText:       { color: COLORS.text, fontSize: 14 },
  checkboxRow:        { flexDirection: 'row', gap: 12, alignItems: 'flex-start', marginTop: 20, padding: 14, backgroundColor: 'rgba(212,175,55,.05)', borderRadius: 10, borderWidth: 1, borderColor: 'rgba(212,175,55,.15)' },
  checkbox:           { width: 22, height: 22, borderRadius: 5, borderWidth: 2, borderColor: COLORS.accent, alignItems: 'center', justifyContent: 'center' },
  checkboxActive:     { backgroundColor: COLORS.accent },
  checkboxText:       { color: COLORS.muted, fontSize: 12, flex: 1, lineHeight: 17 },
  submitBtn:          { backgroundColor: COLORS.accent, borderRadius: 12, padding: 16, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 10, marginTop: 20 },
  submitText:         { color: COLORS.primary, fontSize: 15, fontWeight: '700' },
  submitNote:         { color: COLORS.muted, fontSize: 11, textAlign: 'center', marginTop: 12 },
  successContainer:   { flex: 1, alignItems: 'center', justifyContent: 'center', padding: 32 },
  successTitle:       { fontSize: 22, fontWeight: '800', color: COLORS.text, marginTop: 16, marginBottom: 10 },
  successText:        { color: COLORS.muted, fontSize: 14, textAlign: 'center', lineHeight: 20 },
  resetBtn:           { marginTop: 24, backgroundColor: COLORS.surface, borderRadius: 10, padding: 14, borderWidth: 1, borderColor: COLORS.border },
  resetBtnText:       { color: COLORS.accent, fontSize: 14, fontWeight: '600' },
});
