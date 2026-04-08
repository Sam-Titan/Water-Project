import pandas as pd
import numpy as np

def convert_to_csv(input_file, output_file):
    """
    Converts an Excel file to CSV format.

    Parameters:
    input_file (str): Path to the input Excel file.
    outfut_file (str): Path to the output CSV file.
    """
    df = pd.read_excel(input_file)
    df.to_csv(output_file, index=False)

def clean_data(input_file, output_file):
    """
    Cleans the groundwater dataset:
    - Removes duplicates
    - Handles missing values
    - Normalizes district names
    - Converts ranges to numeric
    - Standardizes values between 0 and 1
    - Aggregates mean/median per district
    - Drops Uttarakhand
    """
    df = pd.read_csv(input_file)
    df = df[~df["District"].astype(str).str.strip().str.lower().eq("district")]

    # Remove duplicates, replace "-", fill NaN
    df = df.drop_duplicates(ignore_index=True)
    df = df.replace("-", np.nan)

    # Fix column names
    df = df.rename(columns={"EC (µS/cm at": "EC (µS/cm at 25 °C)"})

    # Drop Uttarakhand
    if 'State' in df.columns:
        df['State'] = df['State'].astype(str).str.strip().str.title()
        df = df[df["State"] != "Uttarakhand"]
    
    df['District'] = df['District'].astype(str).str.strip().str.title().str.replace(r'\s*/\s*', '/', regex=True)
    # Normalize district names
    district_map = {
        "Allahabad": "Prayagraj",
        "Allahabad/Prayagraj": "Prayagraj",
        "Varanasi (Kashi)": "Varanasi",
        "Benares": "Varanasi",
        "Faizabad/Ayodhya": "Ayodhya",
        "Lakhimpur": "Lakhimpur Kheri",
        "Maunath": "Maunath Bhanjan"
    }
    if 'District' in df.columns:
        df['District'] = df['District'].replace(district_map)

    # Numeric columns
    numeric_cols = [
        "pH", "EC (µS/cm at 25 °C)", "CO3 (mg/L)", "HCO3 (mg/L)",
        "Cl (mg/L)", "F (mg/L)", "SO4 (mg/L)", "NO3 (mg/L)",
        "PO4 (mg/L)", "Total Hardness (mg/L)", "Ca (mg/L)", "Mg (mg/L)",
        "Na (mg/L)", "K (mg/L)", "Fe (ppm)", "As (ppb)", "U (ppb)"
    ]
    
    # Clean + scale numeric columns
    for col in numeric_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.replace(r'[^0-9.\-]', '', regex=True)
            df[col] = df[col].apply(
                lambda x: (sum(map(float, x.split('-'))) / 2) if '-' in x and x.strip() != '' 
                        else (float(x) if x.strip() != '' else np.nan)
            )    
    # Aggregate mean/median per district
    agg_dict = {col: ['mean', 'median'] for col in numeric_cols if col in df.columns}

    if 'Latitude' in df.columns:
        agg_dict['Latitude'] = ['mean']
    if 'Longitude' in df.columns:
        agg_dict['Longitude'] = ['mean']

    for col in agg_dict.keys():
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df_agg = df.groupby("District").agg(agg_dict).reset_index()

    # Flatten columns
    df_agg.columns = [
        "_".join(col).strip("_") if isinstance(col, tuple) else col
        for col in df_agg.columns
    ]

    # ---- SCALING (DISTRICT LEVEL ONLY) ----
    for col in numeric_cols:
        mean_col = f"{col}_mean"
        if mean_col in df_agg.columns:
            min_val = df_agg[mean_col].min()
            max_val = df_agg[mean_col].max()
            df_agg[f"{mean_col}_scaled"] = (
                (df_agg[mean_col] - min_val) / (max_val - min_val)
                if max_val > min_val else 0.0
            )

    df_agg.to_csv(output_file, index=False)
    return df, df_agg


if __name__ == "__main__":
    # convert_to_csv("UP_ground_water_Data_2023 (1).xlsx", "UP_ground_water_Data_2023.csv")
    clean_data("UP_ground_water_Data_2023.csv", "UP_ground_water_Data_Cleaned.csv")

