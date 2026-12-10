import re
from datetime import datetime
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="AtaRix AI — 7/24 VIP Concierge",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- Lüks Koyu SaaS / VIP Concierge Tasarımı ---
st.markdown(
    """
    <style>
    /* Üstteki gereksiz Streamlit butonlarını gizle (sol menü oku kalsın) */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stAppDeployButton {display: none;}
    [data-testid="stToolbar"] {right: 1rem;}

    /* Ana arka plan */
    .stApp {
        background: radial-gradient(circle at top right, #0f172a 0%, #090d16 55%, #05070c 100%);
        color: #f8fafc;
    }

    /* Üst başlık kartı */
    .hero-card {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.14), rgba(15, 23, 42, 0.85));
        border: 1px solid rgba(16, 185, 129, 0.30);
        border-radius: 18px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    .hero-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 10px;
    }
    .brand-tag {
        font-size: 12px;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: #34d399;
        font-weight: 700;
    }
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        background: rgba(16, 185, 129, 0.16);
        border: 1px solid rgba(52, 211, 153, 0.45);
        color: #6ee7b7;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }
    .hero-title {
        font-size: 26px;
        font-weight: 800;
        color: #ffffff;
        margin: 8px 0 4px 0;
        line-height: 1.2;
    }
    .hero-sub {
        font-size: 13.5px;
        color: #94a3b8;
        margin: 0;
    }

    /* İstatistik kutuları */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 12px;
        margin-bottom: 18px;
    }
    .kpi-box {
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 14px;
        padding: 12px 16px;
    }
    .kpi-label {
        font-size: 11.5px;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }
    .kpi-val {
        font-size: 20px;
        font-weight: 700;
        color: #f8fafc;
        margin-top: 2px;
    }

    /* CRM kartı */
    .crm-card {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.16), rgba(15, 23, 42, 0.92));
        border: 1px solid rgba(52, 211, 153, 0.45);
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 12px;
    }
    .crm-badge {
        display: inline-block;
        background: #10b981;
        color: #022c22;
        font-size: 11px;
        font-weight: 800;
        padding: 2px 8px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .crm-name {
        font-size: 16px;
        font-weight: 700;
        color: #ffffff;
    }
    .crm-meta {
        font-size: 13px;
        color: #cbd5e1;
        margin-top: 4px;
        line-height: 1.5;
    }
    .crm-empty {
        background: rgba(15, 23, 42, 0.65);
        border: 1px dashed rgba(148, 163, 184, 0.30);
        border-radius: 14px;
        padding: 18px;
        color: #94a3b8;
        font-size: 13.5px;
        line-height: 1.5;
    }

    /* Sohbet baloncukları */
    [data-testid="stChatMessage"] {
        background: rgba(30, 41, 59, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.14);
        border-radius: 14px;
        padding: 10px 14px;
        margin-bottom: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

PRESETS = {
    "Sağlık Turizmi (Diş / Saç / Estetik)": {
        "business": "Antalya Smile Dental Clinic",
        "details": (
            "Tedaviler: Zirkonyum/E-max Kaplama, İmplant, Hollywood Smile, Diş Beyazlatma.\n"
            "Avantajlar: VIP havalimanı transferi, 5 yıldızlı otel anlaşması, ücretsiz online doktor değerlendirmesi.\n"
            "Fiyat politikası: Kesin fiyat röntgen/fotoğraf sonrası doktor tarafından verilir; ortalama paket aralığı €2.500 - €4.500."
        ),
        "greeting": "Hello! Welcome to Antalya Smile Dental Clinic. I am your 24/7 AI Patient Coordinator. How can I help you with your treatment plan today?",
    },
    "KKTC Emlak & Villa Kiralama": {
        "business": "Kyrenia Prime Real Estate",
        "details": (
            "Portföy: Girne merkez, Karaoğlanoğlu, Alsancak ve Bellapais bölgelerinde kiralık/satılık daire ve havuzlu villalar.\n"
            "Bütçe aralığı: Kiralık £550 - £2.500/ay, Satılık £95.000'den başlayan projeler.\n"
            "Hizmet: Yerinde gösterim, online görüntülü tur ve sözleşme desteği."
        ),
        "greeting": "Merhaba! Kyrenia Prime Real Estate 7/24 VIP danışmanına hoş geldiniz. Satılık veya kiralık nasıl bir mülk arıyorsunuz? (English supported)",
    },
    "Butik Otel & Lüks Konaklama": {
        "business": "Mediterranean Boutique Hotel",
        "details": (
            "Odalar: Deniz manzaralı süitler, özel plaj erişimi, 7/24 oda servisi, VIP transfer.\n"
            "Check-in: 14:00 | Check-out: 12:00.\n"
            "Özel talepler: Balayı paketleri, akşam yemeği rezervasyonu ve yat turu organizasyonu."
        ),
        "greeting": "Welcome to Mediterranean Boutique Hotel! I am your 24/7 AI Concierge. How may I assist with your stay or reservation?",
    },
}

# --- Gizli Yönetim Paneli (Sol Üstten Açılır) ---
with st.sidebar:
    st.markdown("### ⚙️ Demo Kontrol Paneli")
    st.caption("Klinik adını değiştirip paneli kapatarak temiz ekran kaydı alabilirsin.")
    sector = st.selectbox("Sektör Şablonu", list(PRESETS.keys()))

    if "last_sector" not in st.session_state or st.session_state.last_sector != sector:
        st.session_state.last_sector = sector
        st.session_state.business_name = PRESETS[sector]["business"]
        st.session_state.business_details = PRESETS[sector]["details"]
        st.session_state.messages = [
            {"role": "assistant", "content": PRESETS[sector]["greeting"], "is_greeting": True}
        ]
        st.session_state.leads = []

    business_name = st.text_input("İşletme Adı", key="business_name")
    business_details = st.text_area("Hizmetler & Bilgiler", height=160, key="business_details")

    api_key = ""
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass

    if not api_key:
        api_key = st.text_input("Gemini API Key", type="password")

    if st.button("🔄 Sohbeti ve CRM'i Sıfırla", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": f"Hello! Welcome to {business_name}. I am your 24/7 AI Coordinator. How can I assist you today?",
                "is_greeting": True,
            }
        ]
        st.session_state.leads = []
        st.rerun()

# --- Üst Lüks Başlık ve Canlı Göstergeler ---
st.markdown(
    f"""
    <div class="hero-card">
        <div class="hero-top">
            <span class="brand-tag">⚡ AtaRix AI • Canlı Otomasyon Demosu</span>
            <span class="status-pill">● 7/24 Çevrimiçi • Instagram & WhatsApp Uyumlu</span>
        </div>
        <div class="hero-title">{business_name}</div>
        <p class="hero-sub">Gece gelen yabancı ve yerli müşteri mesajlarını saniyeler içinde yanıtlar, telefon numarasını alıp doğrudan CRM / Google Sheets tablonuza düşürür.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-box">
            <div class="kpi-label">Ort. Yanıt Hızı</div>
            <div class="kpi-val">1.8 sn</div>
        </div>
        <div class="kpi-box">
            <div class="kpi-label">Dil Desteği</div>
            <div class="kpi-val">EN / TR / DE / RU</div>
        </div>
        <div class="kpi-box">
            <div class="kpi-label">Yakalanan Müşteri</div>
            <div class="kpi-val" style="color:#34d399;">{len(st.session_state.leads)}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Ana 2 Sütun (Sohbet + Canlı CRM) ---
col_chat, col_crm = st.columns([1.65, 1], gap="medium")

with col_chat:
    st.markdown("#### 💬 WhatsApp / Instagram DM Simülasyonu")
    chat_box = st.container(height=420, border=True)
    with chat_box:
        for msg in st.session_state.messages:
            avatar = "🤖" if msg["role"] == "assistant" else "👤"
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])

with col_crm:
    st.markdown("#### 📋 Canlı CRM & Google Sheets Akışı")
    if st.session_state.leads:
        for lead in reversed(st.session_state.leads):
            st.markdown(
                f"""
                <div class="crm-card">
                    <span class="crm-badge">🔥 YENİ SICAK TALEP • {lead['Saat']}</span>
                    <div class="crm-name">{lead['Müşteri']}</div>
                    <div class="crm-meta">
                        📱 <b>İletişim:</b> {lead['İletişim']}<br>
                        🎯 <b>Talep:</b> {lead['Talep']}<br>
                        ✅ <i>Google Sheets & WhatsApp ekibine iletildi</i>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            """
            <div class="crm-empty">
                <b>Otomatik Kayıt Bekleniyor...</b><br><br>
                Müşteri sohbette adını ve WhatsApp / telefon numarasını yazdığı saniye kaydı otomatik olarak buraya ve kliniğinizin <b>Google Sheets</b> tablosuna düşer.
            </div>
            """,
            unsafe_allow_html=True,
        )

# --- Mesaj Gönderme ve Yapay Zeka ---
user_prompt = st.chat_input("Müşteri gibi yazın (Örn: Hi, I want dental veneers next month)...")

if user_prompt:
    if not api_key:
        st.error("Sol menüden veya Streamlit Secrets üzerinden GEMINI_API_KEY ekleyin.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": user_prompt})

    system_instruction = f"""
Sen "{business_name}" adlı işletmenin 7/24 çalışan, kibar, lüks marka diline sahip ve satış odaklı yapay zeka asistanısın.
İşletme bilgileri:
{business_details}

GÖREV KURALLARIN:
1. Müşteri hangi dilde yazarsa (İngilizce, Türkçe, Almanca, Rusça vb.) KESİNLİKLE aynı dilde cevap ver.
2. Cevapların kısa, net, güven verici ve insani olsun (en fazla 3-4 cümle).
3. Kesin tıbbi/hukuki taahhüt verme; genel bilgi verip uzmanın ücretsiz değerlendirme yapacağını belirt.
4. Müşterinin ilgisini çekince adım adım şu 3 bilgiyi topla: Adı, ilgilendiği hizmet/tarih ve WhatsApp/telefon numarası.
5. Müşteri telefon numarası, WhatsApp veya e-posta bilgisini paylaştığı AN, ona kibarca kaydının alındığını ve uzman ekibin en kısa sürede ulaşacağını söyle VE cevabının en son satırına SADECE şu gizli etiketi ekle:
[LEAD|Müşteri Adı (bilinmiyorsa Potansiyel Müşteri)|Telefon veya E-posta|Kısa Talep Özeti]
Müşteri henüz iletişim bilgisi vermediyse bu etiketi ASLA yazma.
"""

    api_contents = []
    for m in st.session_state.messages:
        if m.get("is_greeting"):
            continue
        role = "user" if m["role"] == "user" else "model"
        api_contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=m["content"])],
            )
        )

    try:
        with st.spinner("AtaRix AI yanıt hazırlıyor..."):
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=api_contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.4,
                ),
            )
            full_reply = response.text or "Şu an yanıt üretemedim, lütfen tekrar deneyin."

        lead_match = re.search(r"\[LEAD\|(.*?)\|(.*?)\|(.*?)\]", full_reply)
        phone_fallback = re.search(r"(\+?\d[\d\s\-\(\)]{7,}\d)", user_prompt)

        if lead_match:
            st.session_state.leads.append(
                {
                    "Saat": datetime.now().strftime("%H:%M"),
                    "Müşteri": lead_match.group(1).strip(),
                    "İletişim": lead_match.group(2).strip(),
                    "Talep": lead_match.group(3).strip(),
                }
            )
            clean_reply = re.sub(r"\[LEAD\|.*?\]", "", full_reply).strip()
        elif phone_fallback:
            st.session_state.leads.append(
                {
                    "Saat": datetime.now().strftime("%H:%M"),
                    "Müşteri": "Potansiyel Müşteri",
                    "İletişim": phone_fallback.group(1).strip(),
                    "Talep": "Online Değerlendirme / Fiyat Talebi",
                }
            )
            clean_reply = full_reply
        else:
            clean_reply = full_reply

        st.session_state.messages.append({"role": "assistant", "content": clean_reply})
        st.rerun()

    except Exception as e:
        st.session_state.messages.pop()
        st.error(f"Bağlantı hatası: {e}")
