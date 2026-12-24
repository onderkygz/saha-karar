import React, { useRef, useState } from 'react';
import {
  PanResponder,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';
import Svg, { Line, Polyline, Rect, Text as SvgText } from 'react-native-svg';

const ORACLE_API_BASE = 'http://92.6.72.58:8080';

export default function TabletApp() {
  const [strokes, setStrokes] = useState<string[]>([]);
  const [currentStroke, setCurrentStroke] = useState<string>('');
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [status, setStatus] = useState('Plan-Saha çizim masası hazır');
  const [reportText, setReportText] = useState('');

  const panResponder = useRef(
    PanResponder.create({
      onStartShouldSetPanResponder: () => true,
      onPanResponderGrant: (evt) => {
        const { locationX, locationY } = evt.nativeEvent;
        setCurrentStroke(`${locationX.toFixed(1)},${locationY.toFixed(1)}`);
      },
      onPanResponderMove: (evt) => {
        const { locationX, locationY } = evt.nativeEvent;
        setCurrentStroke((prev) => `${prev} ${locationX.toFixed(1)},${locationY.toFixed(1)}`);
      },
      onPanResponderRelease: () => {
        setCurrentStroke((prev) => {
          if (prev.includes(' ')) setStrokes((all) => [...all, prev]);
          return '';
        });
      },
    })
  ).current;

  async function startTabletSession() {
    setStatus('Oracle oturumu açılıyor...');
    try {
      const res = await fetch(`${ORACLE_API_BASE}/api/v1/sessions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          address: 'Tablet Plan-Saha İncelemesi',
          user_role: 'eksper',
          client_platform: 'tablet',
        }),
      });
      const data = await res.json();
      setSessionId(data.session_id);
      setStatus(`Aktif oturum: ${data.session_id} (${data.location_gate?.location_stamp})`);
    } catch (e: any) {
      setStatus('Bağlantı hatası: ' + e.message);
    }
  }

  async function fetchReport() {
    if (!sessionId) return;
    setStatus('Mod B raporu üretiliyor...');
    try {
      const res = await fetch(`${ORACLE_API_BASE}/api/v1/sessions/${sessionId}/report?level=L3&lang=eksper&narrate=true`);
      const data = await res.json();
      setReportText(data.narrated_markdown || data.report_markdown || '');
      setStatus(`Rapor hazır (${data.narration_model})`);
    } catch (e: any) {
      setStatus('Rapor hatası: ' + e.message);
    }
  }

  return (
    <SafeAreaView style={styles.root}>
      <View style={styles.topbar}>
        <View>
          <Text style={styles.title}>Saha Karar Tablet · Stylus Plan-Saha Masası</Text>
          <Text style={styles.sub}>{status}</Text>
        </View>
        <View style={styles.row}>
          <TouchableOpacity style={styles.btnDark} onPress={() => setStrokes((s) => s.slice(0, -1))}>
            <Text style={styles.btnDarkText}>Geri Al ({strokes.length})</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.btnPrimary} onPress={startTabletSession}>
            <Text style={styles.btnPrimaryText}>{sessionId ? 'Oturum Aktif' : 'Oturum Başlat'}</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.btnDark} onPress={fetchReport} disabled={!sessionId}>
            <Text style={styles.btnDarkText}>L3 Rapor Üret</Text>
          </TouchableOpacity>
        </View>
      </View>

      <View style={styles.split}>
        <View style={styles.leftPane} {...panResponder.panHandlers}>
          <Text style={styles.paneTitle}>Kat Planı (Kalem / Stylus Serbest Çizim · Ölçek Tanımsız)</Text>
          <Svg width="100%" height="100%" viewBox="0 0 640 420">
            <Rect x="20" y="20" width="600" height="380" fill="#FFFFFF" stroke="#161D21" strokeWidth="4" />
            <Line x1="280" y1="20" x2="280" y2="400" stroke="#161D21" strokeWidth="3" />
            <Line x1="20" y1="210" x2="620" y2="210" stroke="#161D21" strokeWidth="3" />
            <SvgText x="36" y="48" fill="#475569" fontSize="13" fontWeight="700">HOL / DAİRE PANOSU</SvgText>
            <SvgText x="300" y="48" fill="#475569" fontSize="13" fontWeight="700">MUTFAK / PRİZ GRUBU</SvgText>
            <SvgText x="36" y="240" fill="#475569" fontSize="13" fontWeight="700">SAYAÇ / TOPRAKLAMA</SvgText>
            <SvgText x="300" y="240" fill="#475569" fontSize="13" fontWeight="700">SALON</SvgText>
            {strokes.map((pts, i) => (
              <Polyline key={i} points={pts} fill="none" stroke="#161D21" strokeWidth="3.5" strokeLinecap="round" />
            ))}
            {currentStroke ? (
              <Polyline points={currentStroke} fill="none" stroke="#991B1B" strokeWidth="3.5" strokeLinecap="round" />
            ) : null}
          </Svg>
        </View>

        <ScrollView style={styles.rightPane} contentContainerStyle={{ gap: 10 }}>
          <Text style={styles.paneTitle}>Teyit ve Rapor Paneli (Bağımsız Tablet Akışı)</Text>
          <Text style={styles.bodyText}>
            Bu istemci iPad ve Android tabletler için yatay bölünmüş ekran ve Stylus/Kalem çizimi üzerine tasarlanmıştır.
            Çekim, teyit ve L3 rapor üretimi tek başına bu tablette tamamlanabilir.
          </Text>
          {reportText ? <Text style={styles.reportBox}>{reportText}</Text> : null}
        </ScrollView>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: '#EEF2F6' },
  topbar: { backgroundColor: '#161D21', padding: 14, borderBottomWidth: 2, borderBottomColor: '#DDFE52', flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  title: { color: '#FFFFFF', fontSize: 16, fontWeight: '700' },
  sub: { color: '#CBD5E1', fontSize: 12, marginTop: 2 },
  row: { flexDirection: 'row', gap: 8 },
  split: { flex: 1, flexDirection: 'row', padding: 12, gap: 12 },
  leftPane: { flex: 1.4, backgroundColor: '#FFFFFF', borderRadius: 12, borderWidth: 1, borderColor: '#D5DDE5', padding: 10 },
  rightPane: { flex: 0.9, backgroundColor: '#FFFFFF', borderRadius: 12, borderWidth: 1, borderColor: '#D5DDE5', padding: 14 },
  paneTitle: { fontSize: 14, fontWeight: '700', color: '#161D21', marginBottom: 8 },
  bodyText: { fontSize: 13, color: '#475569', lineHeight: 19 },
  reportBox: { fontSize: 12.5, color: '#161D21', lineHeight: 18, backgroundColor: '#F8FAFC', padding: 10, borderRadius: 8 },
  btnPrimary: { backgroundColor: '#DDFE52', paddingHorizontal: 14, paddingVertical: 10, borderRadius: 8 },
  btnPrimaryText: { color: '#161D21', fontWeight: '700', fontSize: 13 },
  btnDark: { backgroundColor: '#222C32', paddingHorizontal: 12, paddingVertical: 10, borderRadius: 8, borderWidth: 1, borderColor: '#475569' },
  btnDarkText: { color: '#FFFFFF', fontWeight: '700', fontSize: 13 },
});
