import pubchempy as pcp
import pandas as pd

def get_smiles(cid):
    """Get SMILES string for a given compound CID"""
    try:
        compound = pcp.Compound.from_cid(cid)
        return compound.isomeric_smiles
    except Exception as e:
        print(f"Error retrieving SMILES for CID {cid}: {e}")
        return None

def process_csv_smiles(input_file='score.csv', output_file='score_with_smiles.csv'):
    """
    Read CIDs from CSV file and add SMILES column
    
    Parameters:
    input_file (str): Path to input CSV file containing Compound CID column
    output_file (str): Path to output CSV file with SMILES column added
    """
    
    # Read the CSV file
    try:
        df = pd.read_csv(input_file)
        print(f"Loaded CSV with {len(df)} rows")
    except FileNotFoundError:
        print(f"Error: {input_file} not found")
        return
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return
    
    # Check if 'Compound CID' column exists (adjust column name as needed)
    cid_column = None
    possible_names = ['Compound CID', 'CID', 'compound_cid', 'CompoundCID', 'Compound_CID']
    
    for col_name in possible_names:
        if col_name in df.columns:
            cid_column = col_name
            break
    
    if cid_column is None:
        print("Available columns:", df.columns.tolist())
        print("Error: Could not find CID column. Please check column name.")
        return
    
    print(f"Using column: {cid_column}")
    
    # Initialize SMILES column
    df['SMILES'] = None
    
    # Process each CID
    total_cids = len(df)
    for index, row in df.iterrows():
        cid = row[cid_column]
        
        # Skip if CID is NaN or invalid
        if pd.isna(cid):
            continue
            
        try:
            cid = int(cid)  # Ensure CID is integer
            smiles = get_smiles(cid)
            df.at[index, 'SMILES'] = smiles
            
            # Progress indicator
            if (index + 1) % 10 == 0 or (index + 1) == total_cids:
                print(f"Processed {index + 1}/{total_cids} compounds")
                
        except ValueError:
            print(f"Invalid CID at row {index + 1}: {cid}")
            continue
    
    # Save the updated DataFrame
    try:
        df.to_csv(output_file, index=False)
        print(f"Results saved to {output_file}")
        
        # Print summary
        successful_smiles = df['SMILES'].notna().sum()
        print(f"Summary: {successful_smiles}/{total_cids} SMILES retrieved successfully")
        
    except Exception as e:
        print(f"Error saving CSV: {e}")
    
    return df

# Main execution
if __name__ == "__main__":
    # Process the CSV file
    df_result = process_csv_smiles('score.csv', 'score_with_smiles.csv')
    
    # Display first few rows if successful
    if df_result is not None:
        print("\nFirst 5 rows with SMILES:")
        print(df_result.head())