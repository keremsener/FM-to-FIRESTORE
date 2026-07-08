# FM to Firestore

This project parses player attributes from HTML files in the `player_list/` folder and uploads the results to a Firestore `players` collection.

## Features

- Reads every `.html` file inside `player_list/`
- Prompts for the output language at runtime
- Stores player data in either Turkish or English keys
- Keeps sensitive Firebase credentials out of the repository by using a template file

## Folder Structure

- `players.py` is the main script
- `player_list/` contains the source HTML files to import
- `serviceAccountKey.template.json` is a shareable Firebase credential template

## Setup

1. Install the Python dependencies:

   ```bash
   pip install firebase-admin beautifulsoup4
   ```

2. Create your local Firebase credentials file:

   - Copy `serviceAccountKey.template.json` to `serviceAccountKey.json`
   - Fill in your own Firebase service account values
   - Keep `serviceAccountKey.json` private

3. Put your player HTML files into the `player_list/` folder.

## Usage

Run the script:

```bash
python players.py
```

When the script starts, it asks which language to use:

- Turkish stores keys like `agresiflik`, `cesaret`, and `boy`
- English stores keys like `aggression`, `bravery`, and `height`

The script uploads each player as a document in the Firestore `players` collection. The document id is derived from the HTML file name.

## Credentials

Do not commit `serviceAccountKey.json` to GitHub. The repository includes `serviceAccountKey.template.json` so other users can create their own local credentials file without exposing your private Firebase data.

## Notes

- The script expects the `player_list/` directory to exist next to `players.py`
- The HTML files in this project use Turkish source labels, and the script translates them based on the language you choose at runtime