# 🎯 LazyScan - Automated Recon & Vulnerability Scanner

```
█░░░█ ░█▀▀█ ░█▄─░█ ░█──░█ ░█▀▀▀█ ░█▀▀█ ░█▄─░█
░█▄█░ ░█─── ░█░█░█ ░█░█░█ ░█──░█ ░█▄▄█ ░█░█░█
░█░█░ ░█▄▄█ ░█──▀█ ─░█░█─ ░█▄▄▄█ ░█─── ░█──▀█
```

**LazyScan** adalah automated reconnaissance & vulnerability scanner yang menggabungkan berbagai tools untuk melakukan scanning lengkap dengan notifikasi Telegram real-time.

Author: ryuukhagetsu

---

## 🔧 Tools yang Dibutuhkan

Pastikan tools berikut sudah terinstall di sistem:

```bash
# Install Go tools
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest  
go install -v github.com/projectdiscovery/katana/cmd/katana@latest
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
go install github.com/tomnomnom/waybackurls@latest

# Update Nuclei templates
nuclei -update-templates
```

---

## 🎯 Apa yang Dilakukan Tool Ini?

### 1. **Subdomain Enumeration** 
- **Tool:** `subfinder`
- **Fungsi:** Mencari semua subdomain dari target domain
- **Output:** `subs_{domain}.txt`

### 2. **Live Host Detection**
- **Tool:** `httpx` 
- **Fungsi:** Mengecek subdomain mana yang hidup/aktif
- **Output:** `probe_{file}.txt`

### 3. **URL Discovery**
- **Tool:** `waybackurls` + `katana`
- **Fungsi:** Mengumpulkan URL dari Wayback Machine dan crawling aktif
- **Output:** `all_urls_{target}.txt`

### 4. **URL Filtering & Classification**
- **Fungsi:** Memisahkan URL berdasarkan jenis:
  - **JavaScript files** → `js_{target}.txt`
  - **URLs dengan parameter** → `params_{target}.txt`
- **Bonus:** Re-check dengan httpx untuk pastikan URL masih hidup

### 5. **Vulnerability Scanning**
- **Tool:** `nuclei`
- **3 Jenis Scan:**
  - 🔍 **General Scan:** `nuclei -l hosts.txt -severity critical,high,medium`
  - 🟨 **JavaScript Scan:** `nuclei -l js.txt -t ~/.local/nuclei-templates/javascript/`
  - 🟥 **DAST Scan:** `nuclei -l params.txt --dast`

---

## 🚀 Cara Penggunaan

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Single Target
```bash
python main.py --single example.com
```

### Multiple Targets
```bash
echo -e "example.com\ntarget2.com\nhackerone.com" > targets.txt
python main.py --mass targets.txt
```

### Tanpa Telegram
```bash
python main.py --single example.com --no-telegram
```

---

## 📱 Konfigurasi Telegram

### 1. Buat Bot Telegram
1. Chat dengan [@BotFather](https://t.me/botfather)
2. Gunakan command `/newbot`
3. Ikuti instruksi dan dapatkan **Bot Token**

### 2. Dapatkan Chat ID
1. Start chat dengan bot yang sudah dibuat
2. Buka link: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
3. Cari `"chat":{"id":` di response JSON

### 3. Setup Konfigurasi

**Opsi A: Environment Variables**
```bash
export TELEGRAM_BOT_TOKEN="1234567890:ABCdefGHIjklMNOpqrsTUVwxyz"
export TELEGRAM_CHAT_ID="-1001234567890"
```

**Opsi B: File Konfigurasi**
Buat file `telegram_config.json`:
```json
{
    "bot_token": "1234567890:ABCdefGHIjklMNOpqrsTUVwxyz",
    "chat_id": "-1001234567890"
}
```

### 4. Test Telegram
```bash
# Test manual
curl -X POST "https://api.telegram.org/bot<TOKEN>/sendMessage" \
     -d "chat_id=<CHAT_ID>&text=test"
```

---

## 📋 Requirements

### requirements.txt
```
colorama>=0.4.4
requests>=2.28.0
```

### System Requirements
- **Python:** 3.8+
- **Go:** 1.19+ (untuk install tools)
- **OS:** Linux/macOS/Windows
- **RAM:** Minimal 2GB
- **Storage:** 500MB (untuk templates Nuclei)

---

## 📂 Output Structure

```
output/
└── target.com/
    ├── subs_target.com.txt              # Subdomains
    ├── probe_subs_target.com.txt        # Live hosts  
    ├── wayback_target.com.txt           # Wayback URLs
    ├── katana_target.com.txt            # Katana URLs
    ├── all_urls_target.com.txt          # Combined URLs
    ├── js_target.com.txt                # JavaScript URLs
    ├── params_target.com.txt            # Parameter URLs
    ├── nuclei_general_target.com.txt    # General vulns
    ├── nuclei_js_target.com.txt         # JS vulns
    ├── nuclei_params_target.com.txt     # DAST vulns
    └── nuclei_summary_target.com.txt    # Summary report
```

---

## 📱 Notifikasi Telegram

Tool ini akan mengirim notifikasi real-time untuk:

- 🎯 **Scan dimulai**
- 🔍 **Subfinder selesai** (X subdomains found)
- ✅ **HTTPX probe selesai** (X live hosts)  
- 🌐 **URL discovery selesai** (X URLs collected)
- 🔧 **URL filtering selesai** (X JS files, X parameter URLs)
- 🟨 **JS scan selesai** (X vulnerabilities)
- 🟥 **DAST scan selesai** (X vulnerabilities)
- 🚨 **Setiap vulnerability ditemukan** (real-time)
- 📋 **Summary report** (file dikirim ke Telegram)
- 🎉 **Scan completed** dengan total findings

---

## ⚠️ Disclaimer

Tool ini dibuat untuk **authorized security testing only**. Pastikan Anda memiliki izin sebelum melakukan scanning terhadap target yang bukan milik Anda.

**Legal Notice:**
- ✅ Gunakan hanya pada sistem yang Anda miliki atau miliki izin untuk test
- ✅ Ikuti responsible disclosure practices  
- ❌ Jangan gunakan untuk tujuan malicious
- ❌ Jangan scan target tanpa permission

---

## 📞 Support

- 📧 **Issues:** [GitHub Issues](https://github.com/ryuukhagetsu/lazyscan/issues)
- 💬 **Questions:** Create an issue dengan label "question"

---

## 📋 To-Do List

### 🔧 Tool Integrations
- [ ] **Amass Integration** - Advanced subdomain enumeration
- [ ] **Gau Integration** - Additional URL discovery from AlienVault's OTX
- [ ] **Assetfinder Integration** - Alternative subdomain finder
- [ ] **Ffuf Integration** - Directory and parameter fuzzing
- [ ] **Paramspider Integration** - Enhanced parameter discovery
- [ ] **Dalfox Integration** - Advanced XSS vulnerability scanner
- [ ] **SQLMap Integration** - Automated SQL injection testing
- [ ] **Naabu Integration** - Port scanning capabilities
- [ ] **Hakrawler Integration** - Web application discovery
- [ ] **Gospider Integration** - Fast web spider
- [ ] **Arjun Integration** - HTTP parameter discovery

### ⚡ Performance Upgrades
- [ ] **Multi-threading Support** - Parallel processing untuk speed up
- [ ] **Async HTTP Requests** - Non-blocking network operations
- [ ] **Memory Optimization** - Efficient handling untuk large datasets
- [ ] **Progress Bars** - Real-time progress indication
- [ ] **Resume Functionality** - Continue interrupted scans
- [ ] **Smart Caching** - Cache results to avoid repeated work
- [ ] **Rate Limiting Controls** - Configurable request rates
- [ ] **Batch Processing** - Process multiple targets efficiently
- [ ] **Resource Monitoring** - CPU/Memory usage tracking
- [ ] **Parallel Nuclei Scanning** - Run multiple Nuclei instances

### 🎯 Additional Features
- [ ] **Custom Wordlists** - Support untuk custom wordlist files
- [ ] **JSON Output Format** - Machine-readable output
- [ ] **HTML Report Generation** - Pretty web-based reports
- [ ] **Database Integration** - Store results in database
- [ ] **API Endpoint** - REST API untuk automation
- [ ] **Docker Support** - Containerized deployment
- [ ] **CI/CD Integration** - GitHub Actions templates
- [ ] **Web Dashboard** - Web interface untuk monitoring
- [ ] **Screenshot Integration** - Automated screenshot capture
- [ ] **Custom Nuclei Templates** - Support untuk custom templates

### 📱 Telegram Enhancements
- [ ] **Multiple Telegram Channels** - Send to different channels
- [ ] **Telegram Bot Commands** - Interactive bot controls
- [ ] **Custom Notification Filters** - Filter by severity/type
- [ ] **Telegram File Uploads** - Send scan results as files
- [ ] **Real-time Progress Updates** - Live progress in Telegram
- [ ] **Telegram Webhooks** - Webhook-based notifications

### 🔐 Security & Reliability
- [ ] **Input Validation** - Robust input sanitization
- [ ] **Error Recovery** - Better error handling & recovery
- [ ] **Logging System** - Comprehensive logging mechanism
- [ ] **Configuration Validation** - Validate configs before running
- [ ] **Backup & Restore** - Backup scan results automatically
- [ ] **SSL/TLS Verification** - Proper certificate validation

---

**Happy Hunting! 🎯**

*Made with ❤️ by ryuukhagetsu*