import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- VERİ DOSYASI KONTROLÜ ---
# Verilerin kaydedileceği dosya yolu
DATA_FILE = "nakit_verileri.csv"

# Eğer dosya yoksa veya yapısı eskiyse (ID sütunu yoksa) yeniden oluştur
def veriyi_hazirla():
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=["ID", "Tarih", "Kullanıcı", "İşlem İsmi", "Tür", "Tutar"])
        df.to_csv(DATA_FILE, index=False)
    else:
        # Mevcut dosyayı kontrol et, ID sütunu yoksa güncelle
        temp_df = pd.read_csv(DATA_FILE)
        if "ID" not in temp_df.columns:
            st.warning("Eski veri formatı algılandı. Dosya yeni sisteme güncelleniyor...")
            temp_df.insert(0, "ID", range(len(temp_df)))
            temp_df.to_csv(DATA_FILE, index=False)

veriyi_hazirla()

# --- UYGULAMA ARAYÜZÜ ---
st.set_page_config(page_title="Inker Nakit Takip", layout="wide")
st.title("💸 Inker Nakit Ödeme Takip Sistemi")

# --- KULLANICI SEÇİMİ (İsim Güncellendi) ---
kullanicilar = ["Inker", "Mehmet", "Ayşe"]
aktif_kullanici = st.sidebar.selectbox("Kullanıcı Seçiniz:", kullanicilar)
st.sidebar.info(f"Aktif Kullanıcı: **{aktif_kullanici}**")

# --- YENİ İŞLEM EKLEME ---
with st.expander("➕ Yeni İşlem Ekle"):
    col1, col2 = st.columns(2)
    with col1:
        tarih = st.date_input("İşlem Tarihi", datetime.now())
        islem_ismi = st.text_input("İşlem İsmi (Örn: Ofis Kirası)")
    with col2:
        tur = st.selectbox("İşlem Türü", ["Gelir", "Gider"])
        tutar = st.number_input("Tutar (TL)", min_value=0.0, step=0.01)
    
    if st.button("Kaydet"):
        # Benzersiz ID oluşturma
        islem_id = datetime.now().strftime("%Y%m%d%H%M%S")
        yeni_veri = pd.DataFrame([[islem_id, tarih, aktif_kullanici, islem_ismi, tur, tutar]], 
                                 columns=["ID", "Tarih", "Kullanıcı", "İşlem İsmi", "Tür", "Tutar"])
        yeni_veri.to_csv(DATA_FILE, mode='a', header=False, index=False)
        st.success("İşlem başarıyla kaydedildi!")
        st.rerun()

# --- LİSTELEME VE SİLME ---
st.divider()
df = pd.read_csv(DATA_FILE)

if not df.empty:
    df['Tarih'] = pd.to_datetime(df['Tarih'])
    
    # Ay Filtresi
    secili_ay = st.selectbox("Görüntülenecek Ay", range(1, 13), index=datetime.now().month - 1)
    filtreli_df = df[df['Tarih'].dt.month == secili_ay].copy()

    st.subheader(f"{secili_ay}. Ay İşlem Listesi")
    
    if not filtreli_df.empty:
        # Tabloyu Göster (ID'yi kullanıcıya gösterme)
        st.dataframe(filtreli_df.drop(columns=["ID"]).sort_values(by="Tarih", ascending=False), use_container_width=True)

        # SİLME BÖLÜMÜ
        st.write("---")
        with st.expander("🗑️ Kayıt Sil"):
            # Silme işlemi için seçenek listesi oluştur
            secenekler = filtreli_df.index.tolist()
            silinecek_index = st.selectbox(
                "Silinecek işlemi seçin:", 
                options=secenekler,
                format_func=lambda x: f"{filtreli_df.loc[x, 'İşlem İsmi']} - {filtreli_df.loc[x, 'Tutar']} TL ({filtreli_df.loc[x, 'Tarih'].strftime('%d.%m.%Y')})"
            )
            
            if st.button("Seçili Kaydı Tamamen Sil", type="primary"):
                # Seçilen satırı drop et (sil) ve kaydet
                df = df.drop(silinecek_index)
                df.to_csv(DATA_FILE, index=False)
                st.warning("Kayıt başarıyla silindi!")
                st.rerun()
    else:
        st.info(f"{secili_ay}. ay için henüz bir kayıt bulunmuyor.")

    # Özet İstatistikler (Sidebarda)
    gelir = filtreli_df[filtreli_df['Tür'] == 'Gelir']['Tutar'].sum()
    gider = filtreli_df[filtreli_df['Tür'] == 'Gider']['Tutar'].sum()
    st.sidebar.divider()
    st.sidebar.metric("Aylık Gelir", f"{gelir:,.2f} TL")
    st.sidebar.metric("Aylık Gider", f"{gider:,.2f} TL")
    st.sidebar.metric("Net Durum", f"{gelir - gider:,.2f} TL")
else:
    st.info("Henüz sisteme hiçbir veri girişi yapılmadı.")