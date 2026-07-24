# 🌾 AI-Driven Automated Crop Type & Soil Analysis

> **Smart Farming through AI-Driven Satellite & Soil Insights**

## 📋 Project Overview

An AI-powered system that analyzes soil parameters (N, P, K, temperature, humidity, pH, rainfall) and recommends the most suitable crop to farmers. Built for a hackathon with 99.55% accuracy.

## 🚀 Tech Stack

- **Python** (pandas, numpy, matplotlib, seaborn, scikit-learn)
- **Streamlit** - Interactive Dashboard
- **Random Forest Classifier** - Tuned (300 estimators)
- **PptxGenJS** - Presentation generation

## 📊 Dataset

- **Source:** Kaggle - Crop Recommendation Dataset
- **Samples:** 2,200 | **Features:** 7 | **Crops:** 22
- **No missing values** | **Balanced dataset**

## 🏗️ Project Structure

```
hackthon/
├── app.py              # Streamlit dashboard
├── data/               # Dataset
├── models/             # Trained models (best_model.pkl, scaler, encoder)
├── src/
│   ├── data_loader.py  # Download dataset
│   ├── eda.py          # Exploratory Data Analysis
│   ├── train_model.py  # Train & evaluate models
│   ├── tune_model.py   # Hyperparameter tuning
│   └── predict.py      # Prediction script
├── ppt/                # Presentation files
└── requirements.txt
```

## 🏆 Results

| Model | Accuracy |
|-------|----------|
| **Random Forest (Tuned)** | **99.55%** |
| Gradient Boosting | 98.86% |
| Logistic Regression | 97.27% |

## 🖥️ Run the App

```bash
streamlit run app.py
```

## 📄 Presentation

`ppt/CropAI_Presentation.pptx`

## 👨‍💻 Team

**CropAI** | Hackathon 2026
