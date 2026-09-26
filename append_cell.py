import json
from pathlib import Path

notebook_path = Path("eda_train_sources.ipynb")
with open(notebook_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

new_cell = {
    "cell_type": "code",
    "metadata": {},
    "execution_count": None,
    "outputs": [],
    "source": [
        "import re\n",
        "\n",
        "def has_hindi_chars(text):\n",
        "    if pd.isna(text):\n",
        "        return False\n",
        "    # Check for Devanagari Unicode block characters\n",
        "    return bool(re.search(r'[\\u0900-\\u097F]', str(text)))\n",
        "\n",
        "# Combine sources for total calculation\n",
        "all_sources = [s1, s2, s3]\n",
        "total_indian_businesses = 0\n",
        "total_hindi_names = 0\n",
        "\n",
        "for i, s in enumerate(all_sources, 1):\n",
        "    # Filter for Indian businesses\n",
        "    indian_entities = s[s['country'] == 'India']\n",
        "    \n",
        "    # Count Hindi names\n",
        "    hindi_names_count = indian_entities['business_name'].apply(has_hindi_chars).sum()\n",
        "    \n",
        "    total_indian_businesses += len(indian_entities)\n",
        "    total_hindi_names += hindi_names_count\n",
        "    \n",
        "    if len(indian_entities) > 0:\n",
        "        pct = (hindi_names_count / len(indian_entities)) * 100\n",
        "        print(f\"Source {i}: {pct:.2f}% of Indian businesses have Hindi names ({hindi_names_count}/{len(indian_entities)})\")\n",
        "\n",
        "if total_indian_businesses > 0:\n",
        "    overall_pct = (total_hindi_names / total_indian_businesses) * 100\n",
        "    print(f\"\\nOverall: {overall_pct:.2f}% of Indian businesses across all sources have Hindi names ({total_hindi_names}/{total_indian_businesses})\")\n"
    ]
}

nb["cells"].append(new_cell)

with open(notebook_path, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=2)

print("Cell appended.")
