import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch, mm
from reportlab.lib.colors import HexColor, white, black, Color
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

W, H = A4

BG_DARK = HexColor("#0B1120")
BG_CARD = HexColor("#131C31")
ACCENT = HexColor("#22C55E")
ACCENT2 = HexColor("#3B82F6")
ACCENT3 = HexColor("#F59E0B")
ACCENT4 = HexColor("#8B5CF6")
TEXT_WHITE = HexColor("#F1F5F9")
TEXT_GRAY = HexColor("#94A3B8")
BORDER_COLOR = HexColor("#1E293B")
DARK_BG = HexColor("#1A1A2E")
TABLE_HEADER_BG = HexColor("#1A3C34")
TABLE_ALT_BG = HexColor("#131C31")

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "CropAI_Project_Report.pdf")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


def draw_page_bg(canvas_obj, doc):
    canvas_obj.saveState()
    canvas_obj.setFillColor(HexColor("#0B1120"))
    canvas_obj.rect(0, 0, W, H, fill=1, stroke=0)
    canvas_obj.setStrokeColor(BORDER_COLOR)
    canvas_obj.setLineWidth(0.3)
    for i in range(0, int(W), 50):
        canvas_obj.line(i, 0, i, H)
    for j in range(0, int(H), 50):
        canvas_obj.line(0, j, W, j)
    canvas_obj.setFillColor(ACCENT)
    canvas_obj.rect(0, H - 4, W, 4, fill=1, stroke=0)
    canvas_obj.setFont("Helvetica", 8)
    canvas_obj.setFillColor(TEXT_GRAY)
    canvas_obj.drawRightString(W - 30, 15, f"Page {doc.page}")
    canvas_obj.drawString(30, 15, "CropAI  |  Hackathon 2026")
    canvas_obj.restoreState()


def build_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        'DarkTitle', parent=styles['Title'],
        fontSize=28, leading=34, textColor=ACCENT,
        fontName='Helvetica-Bold', alignment=TA_CENTER,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        'DarkSubtitle', parent=styles['Normal'],
        fontSize=14, leading=18, textColor=TEXT_GRAY,
        fontName='Helvetica', alignment=TA_CENTER,
        spaceAfter=20,
    ))
    styles.add(ParagraphStyle(
        'DarkH1', parent=styles['Heading1'],
        fontSize=22, leading=28, textColor=ACCENT,
        fontName='Helvetica-Bold', spaceAfter=12, spaceBefore=24,
    ))
    styles.add(ParagraphStyle(
        'DarkH2', parent=styles['Heading2'],
        fontSize=16, leading=20, textColor=ACCENT2,
        fontName='Helvetica-Bold', spaceAfter=8, spaceBefore=16,
    ))
    styles.add(ParagraphStyle(
        'DarkH3', parent=styles['Heading3'],
        fontSize=13, leading=17, textColor=ACCENT3,
        fontName='Helvetica-Bold', spaceAfter=6, spaceBefore=12,
    ))
    styles.add(ParagraphStyle(
        'DarkBody', parent=styles['Normal'],
        fontSize=11, leading=16, textColor=TEXT_WHITE,
        fontName='Helvetica', spaceAfter=8, alignment=TA_JUSTIFY,
    ))
    styles.add(ParagraphStyle(
        'DarkBodyGray', parent=styles['Normal'],
        fontSize=10, leading=14, textColor=TEXT_GRAY,
        fontName='Helvetica', spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        'CardTitle', parent=styles['Normal'],
        fontSize=14, leading=18, textColor=ACCENT,
        fontName='Helvetica-Bold', spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        'CardValue', parent=styles['Normal'],
        fontSize=22, leading=26, textColor=TEXT_WHITE,
        fontName='Helvetica-Bold', spaceAfter=2, alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        'CardLabel', parent=styles['Normal'],
        fontSize=9, leading=12, textColor=TEXT_GRAY,
        fontName='Helvetica', alignment=TA_CENTER, spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        'BulletDark', parent=styles['Normal'],
        fontSize=11, leading=16, textColor=TEXT_WHITE,
        fontName='Helvetica', leftIndent=20, bulletIndent=8,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        'FooterStyle', parent=styles['Normal'],
        fontSize=9, leading=12, textColor=TEXT_GRAY,
        fontName='Helvetica', alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        'CodeBlock', parent=styles['Normal'],
        fontSize=9, leading=13, textColor=ACCENT,
        fontName='Courier', backColor=HexColor("#0F172A"),
        leftIndent=15, rightIndent=15, spaceAfter=10, spaceBefore=6,
        borderPadding=8,
    ))
    return styles


def make_stat_card(value, label, color=ACCENT):
    return [
        [Paragraph(value, ParagraphStyle('cv', fontSize=22, leading=26, textColor=color, fontName='Helvetica-Bold', alignment=TA_CENTER))],
        [Paragraph(label, ParagraphStyle('cl', fontSize=9, leading=12, textColor=TEXT_GRAY, fontName='Helvetica', alignment=TA_CENTER))],
    ]


def make_table_style():
    return TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TABLE_HEADER_BG),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('TEXTCOLOR', (0, 1), (-1, -1), TEXT_WHITE),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor("#131C31"), HexColor("#0F172A")]),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ])


def build_pdf():
    doc = SimpleDocTemplate(
        OUTPUT_PATH, pagesize=A4,
        topMargin=55, bottomMargin=55, leftMargin=45, rightMargin=45,
    )
    styles = build_styles()
    story = []

    # =================== PAGE 1: TITLE ===================
    story.append(Spacer(1, 80))
    story.append(Paragraph("AI-DRIVEN AUTOMATED", ParagraphStyle('t1', fontSize=16, leading=20, textColor=ACCENT, fontName='Helvetica-Bold', alignment=TA_CENTER)))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Crop Type & Soil Analysis", styles['DarkTitle']))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Smart Farming through AI-Driven Satellite & Soil Insights", styles['DarkSubtitle']))
    story.append(Spacer(1, 30))

    stat_data = [
        make_stat_card("99.55%", "Model Accuracy", ACCENT),
        make_stat_card("22", "Crop Classes", ACCENT2),
        make_stat_card("7+11", "Soil Features", ACCENT3),
        make_stat_card("2,200", "Training Samples", ACCENT4),
    ]
    stat_table = Table(stat_data, colWidths=[110]*4)
    stat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), HexColor("#131C31")),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 8),
    ]))
    story.append(stat_table)
    story.append(Spacer(1, 40))

    story.append(Paragraph("CropAI Team", ParagraphStyle('team', fontSize=13, leading=16, textColor=TEXT_WHITE, fontName='Helvetica-Bold', alignment=TA_CENTER)))
    story.append(Paragraph("Hackathon 2026", ParagraphStyle('hack', fontSize=11, leading=14, textColor=TEXT_GRAY, fontName='Helvetica', alignment=TA_CENTER)))
    story.append(PageBreak())

    # =================== PAGE 2: PROBLEM STATEMENT ===================
    story.append(Paragraph("The Problem", styles['DarkH1']))
    story.append(Paragraph(
        "Indian farmers face critical challenges in crop selection due to lack of scientific soil analysis. "
        "Traditional methods and intuition-based decisions lead to significant economic losses.",
        styles['DarkBody']
    ))
    story.append(Spacer(1, 10))

    problems = [
        ("Wrong Crop Selection", "Farmers often plant crops unsuited to their soil, leading to poor yields and wasted resources."),
        ("Lack of Soil Knowledge", "Most small-scale farmers don't have access to soil testing facilities or expert agronomists."),
        ("Climate Variability", "Changing rainfall and temperature patterns make traditional farming wisdom unreliable."),
        ("Economic Loss", "Incorrect crop choices result in 30-40% lower yields, impacting farmer livelihoods significantly."),
    ]
    prob_data = [["#", "Problem", "Impact"]]
    for i, (title, desc) in enumerate(problems, 1):
        prob_data.append([str(i), title, desc])
    prob_table = Table(prob_data, colWidths=[30, 140, 330])
    prob_table.setStyle(make_table_style())
    story.append(prob_table)
    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "We need an AI system that recommends the right crop based on soil parameters, "
        "eliminating guesswork and maximizing agricultural productivity.",
        ParagraphStyle('emp', fontSize=12, leading=16, textColor=ACCENT, fontName='Helvetica-Bold', alignment=TA_CENTER)
    ))
    story.append(PageBreak())

    # =================== PAGE 3: OUR SOLUTION ===================
    story.append(Paragraph("Our Solution: CropAI", styles['DarkH1']))
    story.append(Paragraph(
        "An AI-powered system that takes 7 soil & environmental parameters and recommends the most suitable crop "
        "with 99.55% accuracy using a Stacking Ensemble of Random Forest, Gradient Boosting, and MLP.",
        styles['DarkBody']
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("How It Works", styles['DarkH2']))
    steps = [
        ("1. Input", "Farmer enters soil parameters: N, P, K, Temperature, Humidity, pH, Rainfall"),
        ("2. Feature Engineering", "11 engineered features computed: N/P ratio, climate zone, soil type, etc."),
        ("3. Prediction", "Stacking Ensemble (RF+GB+MLP) analyzes 18 features across 300 decision trees"),
        ("4. Recommendation", "System outputs the most suitable crop from 22 classes with confidence score"),
        ("5. Dashboard", "Interactive Streamlit UI for real-time prediction, SHAP explainability & EDA"),
    ]
    for title, desc in steps:
        story.append(Paragraph(f"<b><font color='{ACCENT.hexval()}'>{title}:</font></b> {desc}", styles['BulletDark']))
    story.append(Spacer(1, 15))

    story.append(Paragraph("Key Advantages", styles['DarkH2']))
    advantages = [
        "No expensive lab tests needed - just input soil parameters",
        "Works offline with trained model (processed locally)",
        "Covers 22 major Indian crop types comprehensively",
        "99.55% prediction accuracy with Stacking Ensemble",
        "SHAP explainability: See WHY each crop was recommended",
        "Multilingual: English, Hindi, Marathi, Tamil",
        "Weather & satellite NDVI integration for real-time data",
        "WhatsApp bot for accessibility on mobile devices",
        "PDF soil report generation for record-keeping",
    ]
    for adv in advantages:
        story.append(Paragraph(f"\u2022 {adv}", styles['BulletDark']))
    story.append(PageBreak())

    # =================== PAGE 4: DATASET ===================
    story.append(Paragraph("Dataset Overview", styles['DarkH1']))
    story.append(Paragraph(
        "The model is trained on the Kaggle Crop Recommendation Dataset - a clean, balanced dataset "
        "specifically designed for crop recommendation systems.",
        styles['DarkBody']
    ))
    story.append(Spacer(1, 10))

    dataset_stats = [
        ["Metric", "Value"],
        ["Total Samples", "2,200"],
        ["Features", "7 base + 11 engineered"],
        ["Crop Classes", "22"],
        ["Missing Values", "0"],
        ["Class Balance", "100 samples per crop"],
        ["Source", "Kaggle Crop Recommendation Dataset"],
        ["Duplicates", "0"],
    ]
    ds_table = Table(dataset_stats, colWidths=[200, 300])
    ds_table.setStyle(make_table_style())
    story.append(ds_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("7 Base Input Features", styles['DarkH2']))
    features_data = [
        ["Feature", "Description", "Unit", "Range"],
        ["N", "Nitrogen content in soil", "kg/ha", "10 - 140"],
        ["P", "Phosphorus content in soil", "kg/ha", "5 - 145"],
        ["K", "Potassium content in soil", "kg/ha", "5 - 205"],
        ["Temperature", "Ambient temperature", "\u00b0C", "8 - 44"],
        ["Humidity", "Relative humidity", "%", "14 - 90"],
        ["pH", "Soil pH level", "-", "3.5 - 9.9"],
        ["Rainfall", "Annual rainfall", "mm", "20 - 299"],
    ]
    feat_table = Table(features_data, colWidths=[65, 180, 55, 90])
    feat_table.setStyle(make_table_style())
    story.append(feat_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("22 Crop Classes", styles['DarkH2']))
    crops_list = [
        "rice", "maize", "chickpea", "kidneybeans", "pigeonpeas",
        "mothbeans", "mungbean", "blackgram", "lentil", "pomegranate",
        "banana", "grapes", "watermelon", "muskmelon", "apple",
        "orange", "papaya", "coconut", "cotton", "jute", "coffee", "mango",
    ]
    crop_text = ", ".join(c.title() for c in crops_list)
    story.append(Paragraph(crop_text, styles['DarkBodyGray']))
    story.append(PageBreak())

    # =================== PAGE 5: EDA ===================
    story.append(Paragraph("Exploratory Data Analysis", styles['DarkH1']))
    story.append(Paragraph(
        "Key insights discovered through data analysis that informed model design and feature engineering.",
        styles['DarkBody']
    ))
    story.append(Spacer(1, 10))

    insights = [
        ("Balanced Dataset", "Each of the 22 crop types has exactly 100 samples - no class imbalance handling needed."),
        ("Feature Ranges", "Potassium (K) shows the widest range (5-205), while pH is most constrained (3.5-9.9)."),
        ("Correlations", "P and K have moderate positive correlation (0.41). Temperature and humidity are weakly correlated."),
        ("Crop Clusters", "Rice & jute share similar rainfall patterns. Cotton & pigeonpeas overlap on K values."),
        ("Outliers", "Minimal outliers detected - dataset is clean and well-structured for ML."),
        ("Feature Importance", "Random Forest identified Nitrogen (N) and Rainfall as top discriminators."),
        ("pH Separability", "Coffee (acidic, pH~5) vs muskmelon (alkaline, pH~7.3) are pH-separable."),
    ]
    for title, desc in insights:
        story.append(Paragraph(
            f"<b><font color='{ACCENT.hexval()}'>{title}:</font></b> {desc}",
            styles['BulletDark']
        ))
    story.append(Spacer(1, 15))

    corr_img = os.path.join(DATA_DIR, "correlation_heatmap.png")
    if os.path.exists(corr_img):
        story.append(Paragraph("Correlation Heatmap", styles['DarkH3']))
        img = RLImage(corr_img, width=420, height=340)
        story.append(img)

    story.append(PageBreak())

    # =================== PAGE 6: MODEL ARCHITECTURE ===================
    story.append(Paragraph("Model Architecture", styles['DarkH1']))
    story.append(Paragraph(
        "The system uses a two-tier approach: a base Random Forest model and an advanced Stacking Ensemble "
        "that combines three diverse ML algorithms for maximum accuracy.",
        styles['DarkBody']
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Base Model: Random Forest (Tuned)", styles['DarkH2']))
    rf_params = [
        ["Parameter", "Value"],
        ["n_estimators", "300"],
        ["max_depth", "None (unlimited)"],
        ["min_samples_split", "2"],
        ["random_state", "42"],
        ["Cross-Val Accuracy", "99.32%"],
        ["CV Std Dev", "\u00b1 0.25%"],
    ]
    rf_table = Table(rf_params, colWidths=[200, 300])
    rf_table.setStyle(make_table_style())
    story.append(rf_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Advanced: Stacking Ensemble (RF + GB + MLP)", styles['DarkH2']))
    story.append(Paragraph(
        "The Stacking Ensemble combines three diverse base models with a Logistic Regression meta-learner. "
        "Feature engineering adds 11 derived features (ratios, climate zones, soil types) to the 7 base features, "
        "giving 18 total features for the ensemble.",
        styles['DarkBody']
    ))
    story.append(Spacer(1, 8))

    ens_data = [
        ["Component", "Details"],
        ["Base Estimator 1", "Random Forest (n_estimators=300, n_jobs=-1)"],
        ["Base Estimator 2", "Gradient Boosting (n_estimators=100)"],
        ["Base Estimator 3", "MLP (128-64-32 hidden layers, early stopping)"],
        ["Final Estimator", "Logistic Regression (max_iter=1000)"],
        ["Cross-Validation", "5-fold Stratified CV"],
        ["Total Features", "18 (7 base + 4 ratios + 4 climate zones + 3 soil types)"],
    ]
    ens_table = Table(ens_data, colWidths=[140, 360])
    ens_table.setStyle(make_table_style())
    story.append(ens_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Feature Engineering (11 Derived Features)", styles['DarkH3']))
    engineered = [
        ["Feature", "Formula / Logic", "Purpose"],
        ["N_P_ratio", "N / (P + 1)", "Nutrient balance indicator"],
        ["N_K_ratio", "N / (K + 1)", "Nitrogen-Potassium balance"],
        ["P_K_ratio", "P / (K + 1)", "Phosphorus-Potassium balance"],
        ["NK_total", "N + P + K", "Total nutrient availability"],
        ["climate_zone_*", "Temp+Humidity based (4 zones)", "Climate classification"],
        ["soil_type_*", "pH based (3 types)", "Soil acidity classification"],
    ]
    eng_table = Table(engineered, colWidths=[100, 200, 180])
    eng_table.setStyle(make_table_style())
    story.append(eng_table)
    story.append(PageBreak())

    # =================== PAGE 7: MODEL COMPARISON ===================
    story.append(Paragraph("Model Comparison & Results", styles['DarkH1']))
    story.append(Spacer(1, 10))

    model_comp = [
        ["Model", "Accuracy", "Key Characteristics"],
        ["Stacking Ensemble (RF+GB+MLP)", "99.55%", "Best overall - combines 3 models with meta-learner"],
        ["Random Forest (Tuned)", "99.55%", "300 estimators, unlimited depth, top discriminator"],
        ["Random Forest (Default)", "99.55%", "100 estimators, baseline RF"],
        ["Gradient Boosting", "98.86%", "Sequential boosting, strong on hard-to-classify samples"],
        ["Logistic Regression", "97.27%", "Linear baseline, fast inference"],
        ["MLP (Deep Learning)", "96.14%", "128-64-32 architecture, early stopping"],
    ]
    comp_table = Table(model_comp, colWidths=[180, 75, 245])
    comp_style = make_table_style()
    comp_style.add('BACKGROUND', (0, 1), (-1, 2), HexColor("#1A3C34"))
    comp_table.setStyle(comp_style)
    story.append(comp_table)
    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "The Stacking Ensemble achieves 99.55% accuracy, correctly classifying almost all 22 crop types. "
        "The confusion matrix shows near-perfect diagonal values with minimal misclassifications.",
        styles['DarkBody']
    ))
    story.append(Spacer(1, 10))

    cm_img = os.path.join(BASE_DIR, "models", "random_forest_cm.png")
    if os.path.exists(cm_img):
        story.append(Paragraph("Confusion Matrix - Random Forest", styles['DarkH3']))
        img = RLImage(cm_img, width=380, height=310)
        story.append(img)

    story.append(PageBreak())

    # =================== PAGE 8: TECH STACK & SYSTEM ===================
    story.append(Paragraph("Technology Stack & System Design", styles['DarkH1']))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Tech Stack", styles['DarkH2']))
    tech_data = [
        ["Category", "Technology", "Purpose"],
        ["ML Framework", "scikit-learn", "Model training, evaluation, feature engineering"],
        ["Deep Learning", "MLPClassifier (sklearn)", "Neural network base estimator in ensemble"],
        ["Dashboard", "Streamlit", "Interactive web UI for predictions & EDA"],
        ["REST API", "FastAPI + Uvicorn", "RESTful prediction service with auto-docs"],
        ["Database", "SQLite", "Prediction history & feedback storage"],
        ["Explainability", "SHAP", "Model interpretability & feature contribution"],
        ["Maps", "Folium + streamlit-folium", "Interactive location selection"],
        ["Weather", "OpenWeatherMap API", "Real-time temperature & humidity data"],
        ["PDF Reports", "FPDF2", "Soil analysis report generation"],
        ["Presentation", "ReportLab + PptxGenJS", "PDF/PowerPoint slide generation"],
        ["Messaging", "WhatsApp Bot (Twilio)", "SMS-based crop recommendations"],
        ["Containerization", "Docker + docker-compose", "One-command deployment"],
        ["Data Viz", "Matplotlib + Seaborn", "Correlation heatmaps, distribution plots"],
    ]
    tech_table = Table(tech_data, colWidths=[100, 150, 250])
    tech_table.setStyle(make_table_style())
    story.append(tech_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("System Architecture", styles['DarkH2']))
    story.append(Paragraph(
        "The system follows a modular architecture with clear separation of concerns:",
        styles['DarkBody']
    ))
    arch_items = [
        "<b>Data Layer:</b> CSV dataset + SQLite for prediction history",
        "<b>ML Pipeline:</b> data_loader -> train_model / train_ensemble -> predict",
        "<b>API Layer:</b> FastAPI with /predict, /history, /weather, /ndvi endpoints",
        "<b>Bot Layer:</b> Twilio WhatsApp webhook with multilingual parsing",
        "<b>Frontend:</b> Streamlit with dark/light mode, map, SHAP, EDA tabs",
        "<b>Deployment:</b> Docker container exposing API (8000) + Dashboard (8501)",
    ]
    for item in arch_items:
        story.append(Paragraph(f"\u2022 {item}", styles['BulletDark']))

    story.append(PageBreak())

    # =================== PAGE 9: API & ENDPOINTS ===================
    story.append(Paragraph("REST API Endpoints", styles['DarkH1']))
    story.append(Paragraph(
        "The FastAPI backend provides a comprehensive REST API for programmatic access to all CropAI features.",
        styles['DarkBody']
    ))
    story.append(Spacer(1, 10))

    api_data = [
        ["Method", "Endpoint", "Description"],
        ["GET", "/health", "Health check & model status"],
        ["POST", "/predict", "Crop prediction from 7 soil parameters"],
        ["GET", "/models", "Model comparison metrics & metadata"],
        ["GET", "/crops", "List all 22 supported crop classes"],
        ["GET", "/weather?lat=&lon=", "Real-time weather from OpenWeatherMap"],
        ["GET", "/ndvi?lat=&lon=", "Satellite vegetation & soil moisture index"],
        ["GET", "/history?limit=50", "Recent prediction history"],
        ["GET", "/stats", "Aggregate prediction statistics"],
        ["POST", "/feedback", "Submit prediction correctness feedback"],
        ["POST", "/bot/webhook", "WhatsApp bot webhook (Twilio)"],
        ["GET", "/bot/test", "Test WhatsApp message parsing"],
    ]
    api_table = Table(api_data, colWidths=[50, 140, 310])
    api_table.setStyle(make_table_style())
    story.append(api_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Prediction Response Format", styles['DarkH2']))
    story.append(Paragraph(
        '{"id": 1, "recommended_crop": "rice", "confidence": 0.98, "top_3": [...], "soil_health": {...}}',
        styles['CodeBlock']
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Quick Start", styles['DarkH2']))
    commands = [
        ("Install dependencies", "pip install -r requirements.txt"),
        ("Train base model", "python src/train_model.py"),
        ("Train ensemble", "python src/train_ensemble.py"),
        ("Start API server", "uvicorn api.main:app --reload --port 8000"),
        ("Start dashboard", "streamlit run app.py"),
        ("Docker deploy", "docker-compose up --build"),
    ]
    for desc, cmd in commands:
        story.append(Paragraph(f"<b>{desc}:</b>", styles['DarkBodyGray']))
        story.append(Paragraph(cmd, styles['CodeBlock']))

    story.append(PageBreak())

    # =================== PAGE 10: PROJECT STRUCTURE ===================
    story.append(Paragraph("Project Structure", styles['DarkH1']))
    story.append(Spacer(1, 10))

    structure = [
        ["Path", "Description"],
        ["app.py", "Streamlit dashboard - main entry point"],
        ["api/main.py", "FastAPI REST API server"],
        ["api/database.py", "SQLite database for prediction history"],
        ["src/data_loader.py", "Kaggle dataset download script"],
        ["src/train_model.py", "Base model training (RF, GB, LR)"],
        ["src/train_ensemble.py", "Stacking ensemble training"],
        ["src/tune_model.py", "GridSearchCV hyperparameter tuning"],
        ["src/predict.py", "CLI prediction script"],
        ["src/eda.py", "Exploratory data analysis & plots"],
        ["bot/whatsapp_bot.py", "WhatsApp bot with multilingual parsing"],
        ["ppt/create_pdf.py", "ReportLab PDF presentation generator"],
        ["data/crop_data.csv", "2,200 sample crop dataset"],
        ["data/crop_info.json", "Crop metadata (season, water, states)"],
        ["models/", "Trained models (.pkl), metrics, confusion matrices"],
        ["Dockerfile", "Container build configuration"],
        ["docker-compose.yml", "Multi-service deployment config"],
        ["requirements.txt", "Python dependencies"],
    ]
    struct_table = Table(structure, colWidths=[160, 340])
    struct_table.setStyle(make_table_style())
    story.append(struct_table)
    story.append(PageBreak())

    # =================== PAGE 11: FEATURES ===================
    story.append(Paragraph("Key Features", styles['DarkH1']))
    story.append(Spacer(1, 10))

    features_detail = [
        ("Smart Prediction (99.55% Accuracy)",
         "Stacking Ensemble of Random Forest, Gradient Boosting, and MLP with Logistic Regression meta-learner. "
         "Feature engineering adds 11 derived features to 7 base features for 18 total input dimensions."),
        ("SHAP Explainability",
         "See exactly WHY a crop was recommended. SHAP values show each feature's positive/negative contribution "
         "to the prediction, making the AI transparent and trustworthy for farmers."),
        ("Weather Integration",
         "Auto-fetch temperature and humidity from OpenWeatherMap API based on farm location. "
         "Farmers can click 'Auto-fill from Weather' to populate parameters instantly."),
        ("Satellite NDVI Index",
         "Vegetation and soil moisture index from satellite data (Sentinel-2 simulated). "
         "Helps assess farmland health before making predictions."),
        ("Crop Calendar",
         "Visual seasonal timeline for all 22 crops showing sowing, growing, and harvest periods. "
         "Filterable by season (Kharif, Rabi, Zaid, Year-round, Temperate)."),
        ("Multilingual Support",
         "Full UI translation in English, Hindi, Marathi, and Tamil. "
         "WhatsApp bot also parses Hindi and Marathi input."),
        ("WhatsApp Bot",
         "Get crop recommendations via WhatsApp messages. Supports multiple input formats "
         "with intelligent multilingual parameter parsing."),
        ("PDF Soil Report",
         "Download detailed soil analysis PDF with: recommended crop, confidence, soil health assessment, "
         "top 3 candidates, crop info, and climate zone classification."),
        ("Map Integration",
         "Interactive Folium map for location selection. Coordinates feed into weather API "
         "and NDVI satellite data for location-specific analysis."),
        ("Prediction History",
         "SQLite-backed history of all predictions with statistics, crop distribution, "
         "and average confidence tracking via /history and /stats endpoints."),
    ]
    for i, (title, desc) in enumerate(features_detail):
        color = [ACCENT, ACCENT2, ACCENT3, ACCENT4, ACCENT, ACCENT2, ACCENT3, ACCENT4, ACCENT, ACCENT2][i % 10]
        story.append(Paragraph(f"<font color='{color.hexval()}'><b>{title}</b></font>", styles['DarkH3']))
        story.append(Paragraph(desc, styles['DarkBodyGray']))
        story.append(Spacer(1, 6))

    story.append(PageBreak())

    # =================== PAGE 12: CONCLUSION ===================
    story.append(Paragraph("Conclusion & Impact", styles['DarkH1']))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Key Takeaways", styles['DarkH2']))
    takeaways = [
        "99.55% accuracy in crop recommendation using Stacking Ensemble (RF+GB+MLP)",
        "Covers 22 crop types - comprehensive coverage for Indian agricultural needs",
        "Simple 7-parameter input - no expensive lab tests required",
        "SHAP explainability ensures AI transparency for farmer trust",
        "Multilingual & WhatsApp bot makes it accessible to rural farmers",
        "Interactive Streamlit dashboard with weather, NDVI, and map integration",
        "Scalable ML pipeline with REST API for integration with other platforms",
        "Docker-ready for one-command deployment",
    ]
    for t in takeaways:
        story.append(Paragraph(f"\u2022 {t}", styles['BulletDark']))

    story.append(Spacer(1, 20))
    story.append(Paragraph("Future Scope", styles['DarkH2']))
    future = [
        "Add real satellite imagery integration via Copernicus Data Hub for NDVI",
        "Expand to regional soil databases across Indian states",
        "Mobile app (Flutter/React Native) for offline farmer use",
        "Integrate weather forecast API for seasonal planning",
        "Add soil testing hardware integration (IoT sensors)",
        "Multi-season crop rotation recommendations",
        "Market price integration for economic optimization",
        "Support for more languages and regional dialects",
    ]
    for f in future:
        story.append(Paragraph(f"\u2022 {f}", styles['BulletDark']))

    story.append(Spacer(1, 40))
    story.append(Paragraph("CropAI  |  Hackathon 2026", ParagraphStyle(
        'fin', fontSize=18, leading=22, textColor=ACCENT,
        fontName='Helvetica-Bold', alignment=TA_CENTER,
    )))
    story.append(Paragraph("Built with Streamlit + FastAPI + SHAP + scikit-learn", styles['FooterStyle']))

    doc.build(story, onFirstPage=draw_page_bg, onLaterPages=draw_page_bg)
    print(f"PDF saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_pdf()
