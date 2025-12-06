import pandas as pd
import math
import os

# --- 1. SETUP PATHS ---
script_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(script_dir, 'supreme.csv')

def euclidean_algorithm(a, b):
    while b:
        a, b = b, a % b
    return a

def analyze_election_data():
    print(f"--- Loading Data from: {csv_path} ---")
    
    try:
        # Load the CSV
        df = pd.read_csv(csv_path, header=0)
    except FileNotFoundError:
        print("CRITICAL ERROR: Could not find 'supreme.csv'.")
        return

    # --- 2. SMART COLUMN DETECTION ---
    # This block fixes the "IndexError" by finding columns by name, not number.
    
    print(f"Columns found in file: {list(df.columns)}")

    # We need to identify 4 key columns. We initialize them to None.
    col_county = None
    col_ward = None
    col_schimel = None
    col_crawford = None

    # Loop through headers to find matches (Case Insensitive)
    for col_name in df.columns:
        name_lower = str(col_name).lower()
        
        if "county" in name_lower:
            col_county = col_name
        elif "ward" in name_lower:
            col_ward = col_name
        elif "schimel" in name_lower:
            col_schimel = col_name
        elif "crawford" in name_lower:
            col_crawford = col_name

    # FALLBACK: If headers are missing/weird, assume standard positions based on your screenshots
    # Image 1 structure: A=County, B=Ward, D=Schimel, E=Crawford
    # Image 2 structure: A=County, B=Ward, C=Schimel, D=Crawford
    if not col_schimel:
        if len(df.columns) >= 5: # Likely Image 1 (Wider)
            print("WARNING: Could not find 'Schimel' by name. Assuming Column 4 (Index 3).")
            col_schimel = df.columns[3]
            col_crawford = df.columns[4]
        elif len(df.columns) == 4: # Likely Image 2 (Narrower)
            print("WARNING: Could not find 'Schimel' by name. Assuming Column 3 (Index 2).")
            col_schimel = df.columns[2]
            col_crawford = df.columns[3]

    # Assign standard names for easier coding below
    print(f"Using columns -> Schimel: '{col_schimel}' | Crawford: '{col_crawford}'")
    
    # Rename them safely
    df = df.rename(columns={
        col_county: 'County', 
        col_ward: 'Ward', 
        col_schimel: 'Schimel', 
        col_crawford: 'Crawford'
    })

    # --- 3. DATA CLEANING ---
    
    # Fill empty County cells (merged cells)
    df['County'] = df['County'].ffill()

    # Clean numbers (remove commas) and convert to integers
    for col in ['Schimel', 'Crawford']:
        # Force to string, remove commas, handle NaNs
        df[col] = df[col].astype(str).str.replace(',', '', regex=False)
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

    # Filter out "Total" rows and zero-vote wards
    df = df[~df['Ward'].astype(str).str.contains("Total", case=False, na=False)]
    df = df[(df['Schimel'] > 0) & (df['Crawford'] > 0)]

    print(f"Successfully cleaned data. Analyzing {len(df)} wards...\n")

    # --- 4. MATH CALCULATIONS ---
    
    # Apply Euclidean Algorithm
    df['GCD'] = df.apply(lambda row: euclidean_algorithm(row['Schimel'], row['Crawford']), axis=1)

    # Stats
    total = len(df)
    coprimes = len(df[df['GCD'] == 1])
    pct = (coprimes / total) * 100
    theory = (6 / math.pi**2) * 100

    print("--- RESULTS ---")
    print(f"Pairs Analyzed: {total}")
    print(f"Coprime Pairs:  {coprimes}")
    print(f"Your %:         {pct:.4f}%")
    print(f"Theoretical %:  {theory:.4f}%")
    print(f"Difference:     {pct - theory:.4f}%")
    
    # --- 5. ANOMALY REPORTING ---
    print("\n--- Significant Anomalies (GCD >= 10) ---")
    large_gcds = df[df['GCD'] >= 10].sort_values(by='GCD', ascending=False)
    
    if not large_gcds.empty:
        # Print top 10 to screen
        print(large_gcds[['County', 'Ward', 'Schimel', 'Crawford', 'GCD']].head(10).to_string(index=False))
        
        # Save full list to file
        out_file = os.path.join(script_dir, 'significant_results.csv')
        large_gcds.to_csv(out_file, index=False)
        print(f"\nFull list saved to: {out_file}")
    else:
        print("No large anomalies found.")

if __name__ == "__main__":
    analyze_election_data()