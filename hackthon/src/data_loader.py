import os
import pandas as pd
import kagglehub

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)


def download_crop_data():
    """Download the crop recommendation dataset from Kaggle and save it locally."""
    try:
        path = kagglehub.dataset_download("atharvaingle/crop-recommendation-dataset")
    except Exception as e:
        print(f"Error downloading dataset: {e}")
        return None

    files = os.listdir(path)
    print(f"Downloaded files: {files}")

    csv_files = [f for f in files if f.endswith('.csv')]
    if not csv_files:
        print(f"Error: No CSV files found in downloaded path: {path}")
        return None

    csv_path = os.path.join(path, csv_files[0])
    df = pd.read_csv(csv_path)
    df.to_csv(os.path.join(DATA_DIR, "crop_data.csv"), index=False)
    print(f"Dataset saved to data/crop_data.csv | Shape: {df.shape}")
    return df


if __name__ == "__main__":
    df = download_crop_data()
    if df is not None:
        print(df.head())
