import React, { useState } from 'react';
import {
  ActivityIndicator,
  Image,
  SafeAreaView,
  ScrollView,
  Share,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import * as Location from 'expo-location';
import {
  UserRole,
  createMobileSession,
  fetchNarratedReport,
  submitK1Measurement,
  uploadFieldPhoto,
} from './src/api/oracleClient';

export default function App() {
  const [role, setRole] = useState<UserRole>('eksper');
  const [address, setAddress] = useState('İstanbul Kadıköy Örnek Daire');
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [gpsText, setGpsText] = useState('GPS alınmadı (test_bypass)');
  const [photoUri, setPhotoUri] = useState<string | null>(null);
  const [earthOhm, setEarthOhm] = useState('');
  const [decision, setDecision] = useState<string>('Bekliyor');
  const [reportText, setReportText] = useState<string>('');
  const [busy, setBusy] = useState(false);

  async function handleStartSession() {
    setBusy(true);
    try {
      const perm = await Location.requestForegroundPermissionsAsync();
      if (perm.status === 'granted') {
        const pos = await Location.getCurrentPositionAsync({});
        setGpsText(`${pos.coords.latitude.toFixed(5)}, ${pos.coords.longitude.toFixed(5)}`);
      }
      const res = await createMobileSession(address, role);
      setSessionId(res.session_id);
      setDecision(`Oturum açıldı (${res.location_gate?.location_stamp || 'test_bypass'})`);
    } catch (e: any) {
      setDecision('Hata: ' + e.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleCapturePhoto() {
    if (!sessionId) return;
    const perm = await ImagePicker.requestCameraPermissionsAsync();
    if (perm.status !== 'granted') return;
    const picked = await ImagePicker.launchCameraAsync({ quality: 0.8 });
    if (picked.canceled || !picked.assets?.[0]?.uri) return;
    const uri = picked.assets[0].uri;
    setPhotoUri(uri);
    setBusy(true);
    try {
      const out = await uploadFieldPhoto(sessionId, uri, 'pano');
      setDecision(`${out.evaluation.decision_code} · ${out.evaluation.findings?.length || 0} bulgu (${out.model})`);
    } catch (e: any) {
      setDecision('Analiz hatası: ' + e.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleSaveK1AndReport() {
    if (!sessionId) return;
    setBusy(true);
    try {
      if (earthOhm.trim()) {
        await submitK1Measurement(sessionId, Number(earthOhm));
      }
      const rep = await fetchNarratedReport(sessionId, role, role === 'eksper' ? 'L3' : 'L2');
      setReportText(rep.narrated_markdown || rep.report_markdown || '');
    } catch (e: any) {
      setReportText('Rapor hatası: ' + e.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleShare() {
    if (!reportText) return;
    await Share.share({ message: reportText, title: 'Saha Karar Raporu' });
  }

  return (
    <SafeAreaView style={styles.root}>
      <View style={styles.header}>
        <Text style={styles.brand}>Saha Karar Mobil</Text>
        <Text style={styles.sub}>Tek Elde Çekim · GPS · Canlı Oracle Çekirdek</Text>
      </View>

      <ScrollView contentContainerStyle={styles.body}>
        <View style={styles.card}>
          <Text style={styles.label}>Üye Rolü</Text>
          <View style={styles.row}>
            {(['alici', 'emlakci', 'eksper'] as UserRole[]).map((r) => (
              <TouchableOpacity
                key={r}
                style={[styles.chip, role === r && styles.chipActive]}
                onPress={() => setRole(r)}
              >
                <Text style={[styles.chipText, role === r && styles.chipTextActive]}>{r.toUpperCase()}</Text>
              </TouchableOpacity>
            ))}
          </View>
          <Text style={styles.label}>Adres</Text>
          <TextInput style={styles.input} value={address} onChangeText={setAddress} />
          <Text style={styles.meta}>Konum: {gpsText}</Text>
          <TouchableOpacity style={styles.btnPrimary} onPress={handleStartSession} disabled={busy}>
            <Text style={styles.btnPrimaryText}>{sessionId ? `Aktif: ${sessionId}` : '1. Oturumu Başlat'}</Text>
          </TouchableOpacity>
        </View>

        <View style={styles.card}>
          <Text style={styles.label}>2. Kamera Çekimi ve Canlı AI Analizi</Text>
          {photoUri ? <Image source={{ uri: photoUri }} style={styles.preview} /> : null}
          <Text style={styles.meta}>Durum: {decision}</Text>
          <TouchableOpacity
            style={[styles.btnPrimary, !sessionId && styles.disabled]}
            onPress={handleCapturePhoto}
            disabled={!sessionId || busy}
          >
            <Text style={styles.btnPrimaryText}>Fotoğraf Çek ve Analiz Et</Text>
          </TouchableOpacity>
        </View>

        <View style={styles.card}>
          <Text style={styles.label}>3. Hızlı K1 Ölçümü ve Rapor</Text>
          <TextInput
            style={styles.input}
            placeholder="Topraklama (Ohm), örn: 21"
            keyboardType="decimal-pad"
            value={earthOhm}
            onChangeText={setEarthOhm}
          />
          <View style={styles.row}>
            <TouchableOpacity
              style={[styles.btnDark, !sessionId && styles.disabled, { flex: 1 }]}
              onPress={handleSaveK1AndReport}
              disabled={!sessionId || busy}
            >
              <Text style={styles.btnDarkText}>Rapor Üret</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={[styles.btnPrimary, !reportText && styles.disabled, { flex: 1 }]}
              onPress={handleShare}
              disabled={!reportText}
            >
              <Text style={styles.btnPrimaryText}>Paylaş</Text>
            </TouchableOpacity>
          </View>
          {busy ? <ActivityIndicator style={{ marginTop: 10 }} color="#161D21" /> : null}
          {reportText ? <Text style={styles.report}>{reportText}</Text> : null}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: '#EEF2F6' },
  header: { backgroundColor: '#161D21', padding: 16, borderBottomWidth: 2, borderBottomColor: '#DDFE52' },
  brand: { color: '#FFFFFF', fontSize: 18, fontWeight: '700' },
  sub: { color: '#CBD5E1', fontSize: 12, marginTop: 2 },
  body: { padding: 14, gap: 12 },
  card: { backgroundColor: '#FFFFFF', borderRadius: 12, padding: 14, borderWidth: 1, borderColor: '#D5DDE5', gap: 10 },
  label: { fontSize: 13, fontWeight: '700', color: '#161D21' },
  meta: { fontSize: 12, color: '#475569' },
  input: { borderWidth: 1, borderColor: '#94A3B8', borderRadius: 8, padding: 10, fontSize: 15, backgroundColor: '#FFFFFF' },
  row: { flexDirection: 'row', gap: 8 },
  chip: { flex: 1, paddingVertical: 10, borderRadius: 8, borderWidth: 1, borderColor: '#94A3B8', alignItems: 'center' },
  chipActive: { backgroundColor: '#161D21', borderColor: '#161D21' },
  chipText: { fontSize: 12, fontWeight: '700', color: '#161D21' },
  chipTextActive: { color: '#DDFE52' },
  btnPrimary: { backgroundColor: '#DDFE52', borderWidth: 1, borderColor: '#161D21', borderRadius: 10, minHeight: 48, alignItems: 'center', justifyContent: 'center' },
  btnPrimaryText: { color: '#161D21', fontWeight: '700', fontSize: 15 },
  btnDark: { backgroundColor: '#161D21', borderRadius: 10, minHeight: 48, alignItems: 'center', justifyContent: 'center' },
  btnDarkText: { color: '#FFFFFF', fontWeight: '700', fontSize: 15 },
  disabled: { opacity: 0.45 },
  preview: { width: '100%', height: 200, borderRadius: 8, backgroundColor: '#161D21' },
  report: { marginTop: 8, fontSize: 13, color: '#161D21', lineHeight: 19 },
});
