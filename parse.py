import json
import uuid

import pandas as pd

# Read the Excel file
file_path = 'dataset1.csv'  # Path to the Excel file
df = pd.read_csv(file_path)

# Initialize a list to hold all the data
data_list = []

# Loop through each row in the DataFrame and create a separate entry for each question-answer pair
for index, row in df.iterrows():
    entry = {
        "tag": str(uuid.uuid4()),  # Generate a unique UUID for each row
        "patterns": [row[0]],  # Single pattern per row
        "responses": [row[1]],  # Single response per row
        "context": [""]
    }
    data_list.append(entry)

# Output the list of dictionaries

output_file = 'res1/output.json'
with open(output_file, 'w') as json_file:
    json.dump({"intents": data_list}, json_file, indent=4)

print(f"Data has been successfully saved to {output_file}")
