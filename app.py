import os
import joblib
import pandas as pd
import altair as alt
import streamlit as st
from sqlalchemy import create_engine
from dotenv import load_dotenv

st.set_page_config(
    page_title="Kredi Risk Değerlendirme Sistemi",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #090B10 !important;
        color: #F1F5F9 !important;
    }
    [data-testid="stSidebar"] {
        display: none;
    }
    .block-container {
        max-width: 1250px !important;
        padding-top: 2.5rem !important;
        padding-bottom: 3rem !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
    }
    h1 {
        font-size: 2.6rem !important;
        font-weight: 800 !important;
        margin-bottom: 0.4rem !important;
    }
    h2, h3 {
        font-size: 1.55rem !important;
        font-weight: 700 !important;
        margin-bottom: 1rem !important;
    }
    p, label, span, .stMarkdown {
        font-size: 1.08rem !important;
        color: #F1F5F9 !important;
    }
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] strong {
        color: #0F172A !important;
    }
    [data-testid="stForm"] {
        background-color: #111622 !important;
        border: 1px solid #1E293B !important;
        border-radius: 18px !important;
        padding: 2.8rem !important;
        box-shadow: 0 12px 36px rgba(0, 0, 0, 0.7) !important;
    }
    input, select, [data-baseweb="select"] > div {
        min-height: 46px !important;
        font-size: 1.08rem !important;
    }
    [data-testid="stMetric"] {
        background-color: #111622 !important;
        border: 1px solid #1E293B !important;
        border-radius: 16px !important;
        padding: 1.8rem !important;
    }
    div[data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-size: 2.5rem !important;
        font-weight: 800 !important;
    }
    div[data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
        font-size: 1.15rem !important;
    }
    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-size: 1.12rem !important;
        font-weight: 700 !important;
        min-height: 52px !important;
        padding: 0.8rem 1.5rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        background-color: #1D4ED8 !important;
        transform: translateY(-2px);
    }
    .summary-table {
        width: 100%;
        border-collapse: collapse;
        background-color: #111622;
        border: 1px solid #1E293B;
        border-radius: 12px;
        overflow: hidden;
        margin-top: 0.5rem;
    }
    .summary-table th {
        background-color: #1E293B;
        color: #F8FAFC;
        text-align: left;
        padding: 14px 20px;
        font-size: 1.05rem;
    }
    .summary-table td {
        padding: 12px 20px;
        border-top: 1px solid #1E293B;
        color: #E2E8F0;
        font-size: 1.02rem;
    }
    .summary-table tr:nth-child(even) {
        background-color: #0D121C;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

load_dotenv()


@st.cache_resource
def load_model_and_defaults():
    pipeline = joblib.load("loan_risk_pipeline.pkl")

    db_url = (
        f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )
    engine = create_engine(db_url)
    df = pd.read_sql("SELECT * FROM vw_ml_loan_features", engine)

    drop_cols = [c for c in ["customer_id", "application_id", "loan_approved"] if c in df.columns]
    feature_df = df.drop(columns=drop_cols)

    defaults = {}
    for col in feature_df.columns:
        if pd.api.types.is_numeric_dtype(feature_df[col]) and not pd.api.types.is_bool_dtype(feature_df[col]):
            defaults[col] = float(feature_df[col].median())
        else:
            defaults[col] = feature_df[col].mode()[0]

    return pipeline, feature_df, defaults


pipeline, feature_df, defaults = load_model_and_defaults()

if "page" not in st.session_state:
    st.session_state.page = "form"
if "form_data" not in st.session_state:
    st.session_state.form_data = defaults.copy()

if st.session_state.page == "form":
    st.title("Kredi Başvuru Risk Değerlendirme")
    st.caption("Başvuru bilgilerini doldurun ve **Risk Analizi Yap** butonuna basarak sonuç ekranına geçin.")
    st.write("")

    with st.form(key="application_entry_form"):
        current = st.session_state.form_data.copy()
        col_left, col_right = st.columns(2, gap="large")

        with col_left:
            st.subheader("Finansal Durum")

            if "monthly_income" in current:
                max_income = max(250000.0, float(feature_df["monthly_income"].max()) * 2.0)
                current["monthly_income"] = st.number_input(
                    "Aylık Gelir ($)",
                    min_value=0.0,
                    max_value=max_income,
                    value=float(min(max(current["monthly_income"], 0.0), max_income)),
                    step=250.0,
                )
                if "annual_income" in current:
                    current["annual_income"] = current["monthly_income"] * 12.0

            if "total_debt_to_income_ratio" in current:
                max_dti = max(1.50, float(round(feature_df["total_debt_to_income_ratio"].max(), 2)))
                current["total_debt_to_income_ratio"] = st.slider(
                    "Toplam Borç / Gelir Oranı (Total DTI)",
                    min_value=0.00,
                    max_value=max_dti,
                    value=float(min(max(round(current["total_debt_to_income_ratio"], 2), 0.00), max_dti)),
                    step=0.01,
                )

            if "net_worth" in current:
                min_nw = min(-500000.0, float(feature_df["net_worth"].min()))
                max_nw = max(5000000.0, float(feature_df["net_worth"].max()) * 2.0)
                current["net_worth"] = st.number_input(
                    "Net Varlık Değeri ($)",
                    min_value=min_nw,
                    max_value=max_nw,
                    value=float(min(max(current["net_worth"], min_nw), max_nw)),
                    step=1000.0,
                )

            if "employment_status" in current:
                emp_options = sorted(feature_df["employment_status"].dropna().unique().tolist())
                emp_idx = emp_options.index(current["employment_status"]) if current["employment_status"] in emp_options else 0
                current["employment_status"] = st.selectbox("İstihdam Durumu", options=emp_options, index=emp_idx)

            if "education_level" in current:
                edu_options = sorted(feature_df["education_level"].dropna().unique().tolist())
                edu_idx = edu_options.index(current["education_level"]) if current["education_level"] in edu_options else 0
                current["education_level"] = st.selectbox("Eğitim Durumu", options=edu_options, index=edu_idx)

        with col_right:
            st.subheader("Kredi ve Geçmiş")

            if "loan_amount" in current:
                max_loan = max(1000000.0, float(feature_df["loan_amount"].max()) * 2.0)
                current["loan_amount"] = st.number_input(
                    "Talep Edilen Kredi Tutarı ($)",
                    min_value=500.0,
                    max_value=max_loan,
                    value=float(min(max(current["loan_amount"], 500.0), max_loan)),
                    step=500.0,
                )

            if "interest_rate" in current:
                max_ir = max(0.50, float(round(feature_df["interest_rate"].max(), 3)))
                current["interest_rate"] = st.slider(
                    "Faiz Oranı",
                    min_value=0.01,
                    max_value=max_ir,
                    value=float(min(max(round(current["interest_rate"], 3), 0.01), max_ir)),
                    step=0.005,
                )

            if "monthly_payment_burden" in current:
                max_burden = max(1.50, float(round(feature_df["monthly_payment_burden"].max(), 2)))
                current["monthly_payment_burden"] = st.slider(
                    "Aylık Ödeme Yükü Oranı",
                    min_value=0.00,
                    max_value=max_burden,
                    value=float(min(max(round(current["monthly_payment_burden"], 2), 0.00), max_burden)),
                    step=0.01,
                )

            if "credit_score" in current:
                current["credit_score"] = st.slider(
                    "Kredi Skoru",
                    min_value=300,
                    max_value=850,
                    value=int(min(max(current["credit_score"], 300), 850)),
                )

            if "length_of_credit_history" in current:
                max_hist = max(45, int(feature_df["length_of_credit_history"].max()))
                current["length_of_credit_history"] = st.slider(
                    "Kredi Geçmişi (Yıl)",
                    min_value=0,
                    max_value=max_hist,
                    value=int(min(max(current["length_of_credit_history"], 0), max_hist)),
                )

            if "bankruptcy_history" in current:
                default_idx = 1 if int(current["bankruptcy_history"]) == 1 else 0
                bankrupt_choice = st.radio("İflas Geçmişi Var mı?", ["Hayır", "Evet"], index=default_idx, horizontal=True)
                current["bankruptcy_history"] = 1 if bankrupt_choice == "Evet" else 0

        st.write("")
        submitted = st.form_submit_button("Risk Analizi Yap", use_container_width=True)

        if submitted:
            st.session_state.form_data = current
            st.session_state.page = "result"
            st.rerun()

elif st.session_state.page == "result":
    if st.button("← Bilgileri Düzenle / Yeni Analiz"):
        st.session_state.page = "form"
        st.rerun()

    st.write("")
    st.title("Kredi Risk Analiz Raporu")
    st.caption("Logistic Regression (ROC-AUC: 0.9944) • Canlı Değerlendirme Çıktısı")
    st.divider()

    input_df = pd.DataFrame([st.session_state.form_data])[feature_df.columns]
    for col in input_df.select_dtypes(include=["bool"]).columns:
        input_df[col] = input_df[col].astype(int)

    proba = pipeline.predict_proba(input_df)[0]
    approval_prob = proba[1] * 100
    risk_prob = proba[0] * 100
    prediction = pipeline.predict(input_df)[0]

    m1, m2, m3 = st.columns(3, gap="large")
    m1.metric(label="Kredi Onay Olasılığı", value=f"%{approval_prob:.2f}")
    m2.metric(label="Risk (Red) Olasılığı", value=f"%{risk_prob:.2f}")
    m3.metric(label="Model Kararı", value="ONAY" if prediction == 1 else "RED")

    st.write("")
    st.progress(min(max(int(round(approval_prob)), 0), 100))
    st.write("")

    if approval_prob >= 70:
        st.success(f"**Düşük Risk Profili (%{approval_prob:.2f} Onay):** Başvuru finansal kriterleri güçlü şekilde karşılıyor.")
    elif approval_prob >= 35:
        st.warning(f"**Sınırda / İnceleme Gerektiren Profil (%{approval_prob:.2f} Onay):** Başvuru manuel kredi komitesi değerlendirmesine uygundur.")
    else:
        st.error(f"**Yüksek Risk Profili (%{approval_prob:.2f} Onay):** Mevcut borç/gelir oranı ve finansal göstergeler yüksek red riski işaret ediyor.")

    st.write("")

    tab1, tab2 = st.tabs(["Kararı Etkileyen Faktörler", "Başvuru Özeti"])

    with tab1:
        st.markdown("Modelin karar verirken en yüksek ağırlık verdiği **ilk 10 özellik** (Yeşil: Onayı artırır, Kırmızı: Riski artırır):")
        preprocessor = pipeline.named_steps["preprocessor"]
        model = pipeline.named_steps["model"]
        feature_names = [name.replace("num__", "").replace("cat__", "") for name in preprocessor.get_feature_names_out()]
        coefs = model.coef_[0]

        coef_df = (
            pd.DataFrame({"Özellik": feature_names, "Etki Katsayısı": coefs})
            .assign(
                Mutlak=lambda d: d["Etki Katsayısı"].abs(),
                Yön=lambda d: d["Etki Katsayısı"].apply(lambda x: "Onayı Artırır" if x >= 0 else "Riski Artırır"),
            )
            .sort_values("Mutlak", ascending=False)
            .head(10)
        )

        chart = (
            alt.Chart(coef_df)
            .mark_bar(cornerRadiusEnd=6)
            .encode(
                x=alt.X("Etki Katsayısı:Q", title="Model Katsayısı (Etki Yönü ve Büyüklüğü)"),
                y=alt.Y("Özellik:N", sort="-x", title=None),
                color=alt.Color(
                    "Yön:N",
                    scale=alt.Scale(domain=["Onayı Artırır", "Riski Artırır"], range=["#22C55E", "#EF4444"]),
                    legend=alt.Legend(title="Etki Yönü", orient="top"),
                ),
                tooltip=[
                    alt.Tooltip("Özellik:N", title="Özellik"),
                    alt.Tooltip("Etki Katsayısı:Q", title="Katsayı", format=".4f"),
                    alt.Tooltip("Yön:N", title="Etki"),
                ],
            )
            .properties(height=420, background="#111622")
            .configure_view(stroke="#1E293B", fill="#111622")
            .configure_axis(
                labelColor="#E2E8F0",
                titleColor="#94A3B8",
                gridColor="#1E293B",
                labelFontSize=13,
                labelLimit=260,
            )
            .configure_legend(labelColor="#E2E8F0", titleColor="#94A3B8")
        )
        st.altair_chart(chart, use_container_width=True)

    with tab2:
        row = input_df.iloc[0]
        summary_rows = [
            ("Aylık Gelir", f"${row['monthly_income']:,.2f}"),
            ("Toplam Borç / Gelir Oranı (Total DTI)", f"{row['total_debt_to_income_ratio']:.2f}"),
            ("Net Varlık Değeri", f"${row['net_worth']:,.2f}"),
            ("İstihdam Durumu", str(row["employment_status"])),
            ("Eğitim Durumu", str(row["education_level"])),
            ("Talep Edilen Kredi Tutarı", f"${row['loan_amount']:,.2f}"),
            ("Faiz Oranı", f"%{row['interest_rate'] * 100:.2f}"),
            ("Aylık Ödeme Yükü Oranı", f"{row['monthly_payment_burden']:.2f}"),
            ("Kredi Skoru", str(int(row["credit_score"]))),
            ("Kredi Geçmişi", f"{int(row['length_of_credit_history'])} yıl"),
            ("İflas Geçmişi", "Evet" if int(row["bankruptcy_history"]) == 1 else "Hayır"),
        ]

        rows_html = "".join(
            f"<tr><td><strong>{label}</strong></td><td>{val}</td></tr>" for label, val in summary_rows
        )
        st.markdown(
            f"""
            <table class="summary-table">
                <thead>
                    <tr>
                        <th>Başvuru Parametresi</th>
                        <th>Girilen Değer</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
            """,
            unsafe_allow_html=True,
        )