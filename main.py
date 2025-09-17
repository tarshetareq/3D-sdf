import requests
import csv

# Base CID for similarity search
base_cid = 2244

# URL for similarity search
similarity_url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/fastsimilarity_2d/cid/{base_cid}/cids/JSON"

# Get similar CIDs
response = requests.get(similarity_url)
if response.status_code != 200:
    raise Exception(f"Failed to retrieve data: {response.status_code}")

data = response.json()
similar_cids = data.get('IdentifierList', {}).get('CID', [])

# Prepare CSV file
csv_file = "3d.csv"
with open(csv_file, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["CID", "3D_URL"])  # header

    # Visit each 3D-Conformer URL
    for cid in similar_cids:
        url_3d = f"https://pubchem.ncbi.nlm.nih.gov/compound/{cid}#section=3D-Conformer"
        
        try:
            r = requests.get(url_3d, allow_redirects=True, timeout=10)
            final_url = r.url
            
            # Check if final URL still has #section=3D-Conformer
            if "#section=3D-Conformer" in final_url:
                writer.writerow([cid, final_url])
                print(f"Stored: {final_url}")
            else:
                print(f"Skipped (no 3D conformer): {final_url}")
                
        except requests.RequestException as e:
            print(f"Error visiting {url_3d}: {e}")

print(f"Finished. 3D-Conformer links saved in {csv_file}.")
