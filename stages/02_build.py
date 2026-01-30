import pandas as pd
import os
import pyarrow as pa
import pyarrow.parquet as pq

def load_csv(path):
    # Handle "n/a" as NaN
    return pd.read_csv(path, na_values=['n/a', 'N/A', 'NA', 'na'])

def main():
    os.makedirs('brick', exist_ok=True)
    
    # Load all tables
    print("Loading CSVs...")
    df_b = load_csv('download/Table_B.csv')
    df_c = load_csv('download/Table_C.csv')
    df_d = load_csv('download/Table_D.csv')
    df_e = load_csv('download/Table_E.csv')
    df_f = load_csv('download/Table_F.csv')
    
    # Verify IDs are unique
    if not df_b['ID'].is_unique:
        print("Warning: Duplicate IDs in Table B")
        df_b = df_b.drop_duplicates(subset=['ID'])

    # Columns to exclude from merge (except ID) to avoid duplicates
    # We keep them from Table B as the source of truth
    common_cols = ['chemical_name', 'DTXSID', 'PubChem_CID', 'InChIKey', 'S_AD', 'comment_compound', 'S_unit', 'S_comment']
    # Note: S_AD and others might be specific to tables or common. 
    # Looking at headers:
    # B: ID,chemical_name,cas_rn,protected_cas_rn,DTXSID,PubChem_CID,InChI_string,InChIKey,smiles,S,S_unit,S_comment,S_AD,comment_compound,DTXSID_mixture_network
    # C: ID,chemical_name,DTXSID,parent_or_TP,TP_of,use_group... InChIKey, comment_compound, PubChem_CID
    # D: ID,chemical_name,DTXSID,PubChem_CID,InChIKey, ...
    
    # We will drop the common identifiers from C, D, E, F
    drop_candidates = ['chemical_name', 'DTXSID', 'PubChem_CID', 'InChIKey', 'cas_rn', 'smiles', 'InChI_string', 'comment_compound']
    
    def clean_cols(df):
        cols = [c for c in df.columns if c in drop_candidates and c != 'ID']
        return df.drop(columns=cols)

    df_c = clean_cols(df_c)
    df_d = clean_cols(df_d)
    df_e = clean_cols(df_e)
    df_f = clean_cols(df_f)
    
    print("Merging tables...")
    df = df_b.copy()
    df = pd.merge(df, df_c, on='ID', how='left')
    df = pd.merge(df, df_d, on='ID', how='left')
    df = pd.merge(df, df_e, on='ID', how='left')
    df = pd.merge(df, df_f, on='ID', how='left')
    
    # Normalize columns
    df.columns = [c.lower().replace(' ', '_').replace('-', '_') for c in df.columns]
    
    # Ensure SMILES column exists and is named 'smiles'
    if 'smiles' not in df.columns:
        # Maybe it was dropped or named differently?
        # In Table B it is 'smiles'
        pass

    # Save to parquet
    out_path = 'brick/moa_aquatic_toxicity.parquet'
    print(f"Saving to {out_path} with shape {df.shape}")
    df.to_parquet(out_path, index=False)

if __name__ == "__main__":
    main()
