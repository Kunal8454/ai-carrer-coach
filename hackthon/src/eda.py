import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "crop_data.csv")

def load_data():
    df = pd.read_csv(DATA_PATH)
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    return df

def basic_info(df):
    print("\n=== Basic Info ===")
    print(df.info())
    print("\n=== Missing Values ===")
    print(df.isnull().sum())
    print("\n=== Duplicates ===")
    print(f"Duplicated rows: {df.duplicated().sum()}")

def target_analysis(df):
    target = "label"
    print(f"\n=== Target: {target} ===")
    print(f"Unique classes: {df[target].nunique()}")
    print(df[target].value_counts())

def numerical_summary(df):
    print("\n=== Numerical Summary ===")
    print(df.describe())

def plot_crop_distribution(df):
    target = "label"
    plt.figure(figsize=(12, 5))
    df[target].value_counts().plot(kind='bar', color='green', edgecolor='black')
    plt.title("Crop Type Distribution", fontsize=14)
    plt.xlabel("Crop")
    plt.ylabel("Count")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(os.path.dirname(DATA_PATH), "crop_distribution.png"))
    plt.close()

def plot_feature_distributions(df):
    feature_cols = df.columns.drop("label")
    n = len(feature_cols)
    fig, axes = plt.subplots(2, (n + 1) // 2, figsize=(15, 8))
    axes = axes.flatten()
    for i, col in enumerate(feature_cols):
        axes[i].hist(df[col], bins=30, color='skyblue', edgecolor='black')
        axes[i].set_title(col)
    for j in range(i + 1, len(axes)):
        fig.delaxes(axes[j])
    plt.tight_layout()
    plt.savefig(os.path.join(os.path.dirname(DATA_PATH), "feature_distributions.png"))
    plt.close()

def plot_correlation_heatmap(df):
    plt.figure(figsize=(10, 8))
    numeric_df = df.select_dtypes(include=[np.number])
    sns.heatmap(numeric_df.corr(), annot=True, cmap='coolwarm', fmt='.2f')
    plt.title("Feature Correlation Heatmap")
    plt.tight_layout()
    plt.savefig(os.path.join(os.path.dirname(DATA_PATH), "correlation_heatmap.png"))
    plt.close()

def plot_boxplots_by_crop(df):
    feature_cols = df.columns.drop("label")
    target = "label"
    fig, axes = plt.subplots(2, (len(feature_cols) + 1) // 2, figsize=(18, 10))
    axes = axes.flatten()
    for i, col in enumerate(feature_cols):
        df.boxplot(column=col, by=target, ax=axes[i], rot=90, fontsize=8)
        axes[i].set_title(col)
    for j in range(i + 1, len(axes)):
        fig.delaxes(axes[j])
    plt.suptitle("")
    plt.tight_layout()
    plt.savefig(os.path.join(os.path.dirname(DATA_PATH), "boxplots_by_crop.png"))
    plt.close()

if __name__ == "__main__":
    df = load_data()
    basic_info(df)
    target_analysis(df)
    numerical_summary(df)
    plot_crop_distribution(df)
    plot_feature_distributions(df)
    plot_correlation_heatmap(df)
    plot_boxplots_by_crop(df)
    print("\n=== EDA Complete! ===")
