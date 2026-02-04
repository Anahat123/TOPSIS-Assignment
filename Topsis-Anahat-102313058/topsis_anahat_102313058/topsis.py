import sys
import pandas as pd
import numpy as np

def error(msg):
    print(f"Error: {msg}")
    sys.exit(1)

# ---------------- CORE LOGIC ----------------
def topsis(input_file, weights, impacts, output_file):

    try:
        data = pd.read_csv(input_file)
    except FileNotFoundError:
        error("Input file not found.")

    if data.shape[1] < 3:
        error("Input file must contain three or more columns.")

    try:
        matrix = data.iloc[:, 1:].astype(float)
    except ValueError:
        error("From 2nd to last columns must contain numeric values only.")

    try:
        weights = list(map(float, weights.split(',')))
    except:
        error("Weights must be numeric and separated by commas.")

    impacts = impacts.split(',')

    if len(weights) != matrix.shape[1] or len(impacts) != matrix.shape[1]:
        error("Number of weights, impacts, and criteria columns must be equal.")

    for i in impacts:
        if i not in ['+', '-']:
            error("Impacts must be either '+' or '-'.")

    norm = matrix / np.sqrt((matrix ** 2).sum())
    weighted = norm * weights

    ideal_best = []
    ideal_worst = []

    for i in range(len(impacts)):
        if impacts[i] == '+':
            ideal_best.append(weighted.iloc[:, i].max())
            ideal_worst.append(weighted.iloc[:, i].min())
        else:
            ideal_best.append(weighted.iloc[:, i].min())
            ideal_worst.append(weighted.iloc[:, i].max())

    ideal_best = np.array(ideal_best)
    ideal_worst = np.array(ideal_worst)

    dist_best = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    dist_worst = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))

    score = dist_worst / (dist_best + dist_worst)

    data['Topsis Score'] = score
    data['Rank'] = data['Topsis Score'].rank(ascending=False, method='dense').astype(int)

    data.to_csv(output_file, index=False)
    print(f"TOPSIS result saved to {output_file}")

# ---------------- CLI WRAPPER ----------------
def cli():
    if len(sys.argv) != 5:
        error(
            "Incorrect number of parameters.\n"
            "Usage: topsis <InputFile> <Weights> <Impacts> <OutputFile>"
        )

    topsis(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])

# ---------------- ENTRY ----------------
if __name__ == "__main__":
    cli()
