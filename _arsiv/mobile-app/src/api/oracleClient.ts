export const ORACLE_API_BASE = 'http://92.6.72.58:8080';

export type UserRole = 'alici' | 'emlakci' | 'eksper';

export async function createMobileSession(address: string, userRole: UserRole) {
  const res = await fetch(`${ORACLE_API_BASE}/api/v1/sessions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      address,
      user_role: userRole,
      facility_class: 'konut',
      earthing_system: 'TT',
      supply_phase: '1F_230V',
      client_platform: 'mobile',
    }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function uploadFieldPhoto(sessionId: string, uri: string, photoType = 'pano') {
  const form = new FormData();
  form.append('file', {
    uri,
    name: `saha_${Date.now()}.jpg`,
    type: 'image/jpeg',
  } as unknown as Blob);
  form.append('photo_type', photoType);

  const res = await fetch(`${ORACLE_API_BASE}/api/v1/sessions/${sessionId}/vision/upload`, {
    method: 'POST',
    body: form,
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function submitK1Measurement(sessionId: string, earthOhm?: number, megerMOhm?: number) {
  const measurements: Record<string, number> = {};
  if (typeof earthOhm === 'number' && !Number.isNaN(earthOhm)) measurements.earth_resistance_ohm = earthOhm;
  if (typeof megerMOhm === 'number' && !Number.isNaN(megerMOhm)) measurements.meger_insulation_mohm = megerMOhm;

  const res = await fetch(`${ORACLE_API_BASE}/api/v1/sessions/${sessionId}/evidence`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ measurements }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function fetchNarratedReport(sessionId: string, lang: UserRole, level: 'L2' | 'L3' = 'L2') {
  const res = await fetch(
    `${ORACLE_API_BASE}/api/v1/sessions/${sessionId}/report?level=${level}&lang=${lang}&narrate=true`
  );
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
