# OCI Security List Kuralları — HTTPS / Let's Encrypt

**Tarih:** 25.12.2026  
**Amaç:** Oracle Always Free sunucusunda (92.6.72.58) Let's Encrypt sertifikası almak ve HTTPS aktive etmek için gereken ingress kuralları.

## Mevcut Durum

| Port | Durum | Not |
|------|-------|-----|
| 8080 | Açık (OCI + iptables) | Eski servis `saha-karar.service` |
| 8081 | Internal only | Yeni servis `saha-karar-new.service` |
| 80 | **Kapalı (OCI)** | Let's Encrypt ACME challenge için gerekli |
| 443 | **Kapalı (OCI)** | HTTPS trafiği için gerekli |

## Eklenmesi Gereken Ingress Kuralları

### Kural 1: HTTP (Port 80)

| Alan | Değer |
|------|-------|
| Source CIDR | `0.0.0.0/0` |
| IP Protocol | TCP |
| Source Port Range | (boş bırak) |
| Destination Port Range | `80` |
| Description | `HTTP - Nginx / Let's Encrypt ACME challenge` |

### Kural 2: HTTPS (Port 443)

| Alan | Değer |
|------|-------|
| Source CIDR | `0.0.0.0/0` |
| IP Protocol | TCP |
| Source Port Range | (boş bırak) |
| Destination Port Range | `443` |
| Description | `HTTPS - Nginx TLS / Let's Encrypt` |

## OCI Console Adımları

1. [OCI Console](https://cloud.oracle.com) → Giriş yap
2. **Networking** → **Virtual Cloud Networks**
3. VCN'i seç (muhtemelen `saha-karar-vcn` veya varsayılan)
4. **Security Lists** → **Default Security List** tıkla
5. **Add Ingress Rules** butonuna bas
6. Yukarıdaki 2 kuralı ekle
7. **Save**

## CLI ile (OCI CLI kuruluysa)

```bash
# Security List ID'yi bul
oci network security-list list --compartment-id <COMPARTMENT_ID>

# Kuralları ekle
oci network security-list update \
  --security-list-id <SECURITY_LIST_ID> \
  --ingress-security-rules '[
    {"source":"0.0.0.0/0","protocol":"6","sourcePort":null,"destinationPort":80,"description":"HTTP - Nginx / Let's Encrypt ACME challenge"},
    {"source":"0.0.0.0/0","protocol":"6","sourcePort":null,"destinationPort":443,"description":"HTTPS - Nginx TLS / Let's Encrypt"}
  ]'
```

## Doğrulama

Kurallar eklendikten sonra sunucudan test:

```bash
# Dışarıdan port 80 erişimi (yerel makineden)
curl -I http://92.6.72.58:80/

# Let's Encrypt sertifikası iste
ssh -i ~/.ssh/saha_karar_oci ubuntu@92.6.72.58 \
  "sudo certbot --nginx -d api.92-6-72-58.sslip.io --non-interactive --agree-tos --email admin@saha-karar.example.com --redirect"

# HTTPS sağlık kontrolü
curl https://api.92-6-72-58.sslip.io/health
```

## Sonraki Adımlar (Kurallar eklenince)

1. `certbot --nginx -d api.92-6-72-58.sslip.io` çalıştır
2. `certbot --nginx -d app.92-6-72-58.sslip.io` çalıştır (web için)
3. HTTPS sağlık kontrolü yap
4. Android `network_security_config.xml`'i HTTPS için güncelle
5. `ERTELENEN_KARARLAR.md` EK-01'i güncelle (alan adı henüz yok, sslip.io kullanılıyor)
