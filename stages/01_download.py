import os
import requests

def download_file(url, filename):
    print(f"Downloading {url} to {filename}")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    with open(filename, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"Downloaded {filename}")

def main():
    os.makedirs('download', exist_ok=True)
    
    files = {
        "Table_B.csv": "https://zenodo.org/api/records/10071824/files/Table_B_chemical_information.csv/content",
        "Table_C.csv": "https://zenodo.org/api/records/10071824/files/Table_C_use_groups_and_mode_of_action_information_for_chemicals.csv/content",
        "Table_D.csv": "https://zenodo.org/api/records/10071824/files/Table_D_ecotoxicity_data_algae.csv/content",
        "Table_E.csv": "https://zenodo.org/api/records/10071824/files/Table_E_ecotoxicity_data_crustacean.csv/content",
        "Table_F.csv": "https://zenodo.org/api/records/10071824/files/Table_F_ecotoxicity_data_fish.csv/content"
    }

    for filename, url in files.items():
        download_file(url, os.path.join('download', filename))

if __name__ == "__main__":
    main()
