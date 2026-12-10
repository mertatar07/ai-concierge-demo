import re
from datetime import datetime
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="AI Concierge & Randevu Asistanı",
    page_icon="⚡",
    layout="wide",
)

PRESETS = {
    "Sağlık Turizmi (Diş / Saç / Estetik)": {
        "business": "Antalya Smile Dental Clinic",
        "details": (
            "Tedaviler: Zirkonyum/E-max Kaplama, İmplant, Hollywood Smile, Diş Beyazlatma.\n"
            "Avantajlar: VIP havalimanı transferi, 5 yıldızlı otel anlaşması, ücretsiz online doktor değerlendirmesi.\n"
            "Fiyat politikası: Kesin fiyat röntgen/fotoğraf sonrası doktor tarafından verilir; ortalama paket aralığı €2.500 - €4.500."
        ),
        "greeting": "Hello! Welcome to Antalya Smile Dental Clinic. How can I assist you with your treatment plan today? / Merhaba, nasıl yardımcı olabilirim?",
    },
    "KKTC Emlak & Villa Kiralama": {
        "business": "Kyrenia Prime Real Estate",
        "details": (
            "Portföy: Girne merkez, Karaoğlanoğlu, Alsancak ve Bellapais bölgelerinde kiralık/satılık daire ve havuzlu villalar.\n"
            "Bütçe aralığı: Kiralık £550 - £2.500/ay, Satılık £95.000'den başlayan projeler.\n"
            "Hizmet: Yerinde gösterim, online görüntülü tur ve sözleşme desteği."
        ),
        "greeting": "Merhaba! Kyrenia Prime Real Estate 7/24 asistanına hoş geldiniz. Satılık veya kiralık nasıl bir mülk arıyorsunuz? (English supported)",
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

# --- Yan Menü (Müşteriye Özel 10 Saniyede Özelleştirme Paneli) ---
with st.sidebar:
    st.header("⚙️ İşletme Ayarları (Demo Paneli)")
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
                "content": f"Hello! Welcome to {business_name}. I'm our 24/7 AI assistant. How can I help you today?",
                "is_greeting": True,
            }
        ]
        st.session_state.leads = []
        st.rerun()

# --- Ana Ekran ---
st.title(f"⚡ {business_name} — 7/24 AI Asistan")
st.caption("Çok dilli anlık yanıt • Gece gelen talepleri yakalama • Otomatik CRM kaydı")

col_chat, col_crm = st.columns([2, 1], gap="large")

with col_chat:
    st.subheader("💬 Canlı Müşteri Sohbeti")
    chat_box = st.container(height=460)
    with chat_box:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

with col_crm:
    st.subheader("📋 Otomatik CRM Kayıtları")
    st.info("Müşteri adını ve WhatsApp/telefon bilgisini paylaştığında kayıt otomatik buraya ve Google Sheets'e düşer.")
    if st.session_state.leads:
        st.success(f"Toplam Yakalanan Talep: {len(st.session_state.leads)}")
        st.dataframe(st.session_state.leads, use_container_width=True, hide_index=True)
    else:
        st.caption("Henüz yeni müşteri numarası yakalanmadı. Sohbette test için bir telefon numarası yazın.")

# --- Mesaj Gönderme ve Yapay Zeka Yanıtı ---
user_prompt = st.chat_input("Müşteri gibi mesaj yazın (EN / TR / DE / RU)...")

if user_prompt:
    if not api_key:
        st.error("Devam etmek için sol menüden veya Streamlit Secrets üzerinden GEMINI_API_KEY ekleyin.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": user_prompt})

    system_instruction = f"""
Sen "{business_name}" adlı işletmenin 7/24 çalışan, kibar, profesyonel ve satış odaklı yapay zeka asistanısın.
İşletme bilgileri:
{business_details}

GÖREV KURALLARIN:
1. Müşteri hangi dilde yazarsa (İngilizce, Türkçe, Almanca, Rusça vb.) KESİNLİKLE aynı dilde cevap ver.
2. Cevapların kısa, net, güven verici ve insani olsun (en fazla 3-4 cümle).
3. Kesin tıbbi/hukuki taahhüt verme; genel bilgi verip uzmanın ücretsiz değerlendirme yapacağını belirt.
4. Müşterinin ilgisini çekince adım adım şu 3 bilgiyi topla: Adı, ilgilendiği hizmet/tarih ve WhatsApp/telefon numarası.
5. Müşteri telefon numarası, WhatsApp veya e-posta bilgisini paylaştığı AN, ona kibarca kaydının alındığını ve ekibin hemen ulaşacağını söyle VE cevabının en son satırına SADECE şu gizli etiketi ekle:
[LEAD|Müşteri Adı (bilinmiyorsa Belirtilmedi)|Telefon veya E-posta|Kısa Talep Özeti]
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
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=api_contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.4,
            ),
        )
        full_reply = response.text or "Şu an yanıt üretemedim, lütfen tekrar deneyin."

        lead_match = re.search(r"\[LEAD\|(.*?)\|(.*?)\|(.*?)\]", full_reply)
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
        else:
            clean_reply = full_reply

        st.session_state.messages.append({"role": "assistant", "content": clean_reply})
        st.rerun()

    except Exception as e:
        st.error(f"Bağlantı hatası: {e}")
    
