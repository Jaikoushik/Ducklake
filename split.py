import pandas as pd
import math

# Path to your large CSV
input_file = "TMDB_movie_dataset_v11.csv"

# Number of output files you want
num_splits = 15

# Read the CSV
df = pd.read_csv(input_file)

# Calculate number of rows per split
rows_per_file = math.ceil(len(df) / num_splits)

# Split and save
for i in range(num_splits):
    start = i * rows_per_file
    end = start + rows_per_file
    df_chunk = df[start:end]

    output_filename = f"split_{i+1}.csv"
    df_chunk.to_csv(output_filename, index=False)

    print(f"Created {output_filename} with {len(df_chunk)} rows")
