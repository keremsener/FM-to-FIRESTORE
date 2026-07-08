import os
import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore
from bs4 import BeautifulSoup


LANGUAGE_CHOICES = {
    "1": "tr",
    "2": "en",
    "tr": "tr",
    "turkish": "tr",
    "en": "en",
    "english": "en",
}

DEFAULT_FIREBASE_CREDENTIALS = "serviceAccountKey.json"

CATEGORY_LABELS = {
    "Teknik": {"tr": "Teknik", "en": "technical"},
    "Zihinsel": {"tr": "Zihinsel", "en": "mental"},
    "Fiziksel": {"tr": "Fiziksel", "en": "physical"},
}

ATTRIBUTE_LABELS = {
    "Bitiricilik": {"tr": "Bitiricilik", "en": "finishing"},
    "Dripling": {"tr": "Dripling", "en": "dribbling"},
    "İlk Kontrol": {"tr": "İlk Kontrol", "en": "first_touch"},
    "Kafa Vuruşu": {"tr": "Kafa Vuruşu", "en": "heading"},
    "Korner": {"tr": "Korner", "en": "corners"},
    "Markaj": {"tr": "Markaj", "en": "marking"},
    "Orta Yapma": {"tr": "Orta Yapma", "en": "crossing"},
    "Pas": {"tr": "Pas", "en": "passing"},
    "Penaltı Kullanma": {"tr": "Penaltı Kullanma", "en": "penalties"},
    "Serbest Vuruş Kullanma": {"tr": "Serbest Vuruş Kullanma", "en": "free_kick"},
    "Teknik": {"tr": "Teknik", "en": "technique"},
    "Top Kapma": {"tr": "Top Kapma", "en": "tackling"},
    "Uzaktan Şut": {"tr": "Uzaktan Şut", "en": "long_shots"},
    "Uzun Taç": {"tr": "Uzun Taç", "en": "long_throw"},
    "Agresiflik": {"tr": "Agresiflik", "en": "aggression"},
    "Cesaret": {"tr": "Cesaret", "en": "bravery"},
    "Çalışkanlık": {"tr": "Çalışkanlık", "en": "work_rate"},
    "Karar Alma": {"tr": "Karar Alma", "en": "decisions"},
    "Kararlılık": {"tr": "Kararlılık", "en": "determination"},
    "Konsantrasyon": {"tr": "Konsantrasyon", "en": "concentration"},
    "Liderlik": {"tr": "Liderlik", "en": "leadership"},
    "Önsezi": {"tr": "Önsezi", "en": "anticipation"},
    "Özel Yetenek": {"tr": "Özel Yetenek", "en": "flair"},
    "Pozisyon Alma": {"tr": "Pozisyon Alma", "en": "positioning"},
    "Soğukkanlılık": {"tr": "Soğukkanlılık", "en": "composure"},
    "Takım Oyunu": {"tr": "Takım Oyunu", "en": "teamwork"},
    "Topsuz Alan": {"tr": "Topsuz Alan", "en": "off_the_ball"},
    "Vizyon": {"tr": "Vizyon", "en": "vision"},
    "Çeviklik": {"tr": "Çeviklik", "en": "agility"},
    "Dayanıklılık": {"tr": "Dayanıklılık", "en": "stamina"},
    "Denge": {"tr": "Denge", "en": "balance"},
    "Güç": {"tr": "Güç", "en": "strength"},
    "Hız": {"tr": "Hız", "en": "pace"},
    "Hızlanma": {"tr": "Hızlanma", "en": "acceleration"},
    "Vücut Zindeliği": {"tr": "Vücut Zindeliği", "en": "natural_fitness"},
    "Zıplama": {"tr": "Zıplama", "en": "jumping"},
    "Boy": {"tr": "Boy", "en": "height"},
    "Ağırlık": {"tr": "Ağırlık", "en": "weight"},
}

NAME_FIELDS = {"name", "team"}


def prompt_for_language():
    while True:
        user_choice = input(
            "Select output language:\n"
            "1) Turkish\n"
            "2) English\n"
            "Enter 1 or 2: "
        ).strip().lower()

        selected_language = LANGUAGE_CHOICES.get(user_choice)
        if selected_language:
            return selected_language

        print("Invalid selection. Please enter 1 or 2, or type Turkish/English.")


def translate_key(key, target_language):
    if key in NAME_FIELDS:
        return key

    for _source_label, translations in CATEGORY_LABELS.items():
        if key == _source_label or key in translations.values():
            return translations.get(target_language, key)

    for _source_label, translations in ATTRIBUTE_LABELS.items():
        if key == _source_label or key in translations.values():
            return translations.get(target_language, key)

    return key


def localize_data(data, target_language):
    if isinstance(data, dict):
        localized_data = {}
        for key, value in data.items():
            localized_key = translate_key(key, target_language)
            localized_data[localized_key] = localize_data(value, target_language)
        return localized_data

    if isinstance(data, list):
        return [localize_data(item, target_language) for item in data]

    return data


class PlayerDataManager:
    def __init__(self, service_account_path, output_language):
        self.service_account_path = service_account_path
        self.output_language = output_language
        self.db_client = self._initialize_firebase()

    def _initialize_firebase(self):
        if not os.path.exists(self.service_account_path):
            raise FileNotFoundError(
                f"Firebase credentials not found: {self.service_account_path}. "
                "Copy serviceAccountKey.template.json to serviceAccountKey.json and fill in your own values."
            )

        if not firebase_admin._apps:
            credential_obj = credentials.Certificate(self.service_account_path)
            firebase_admin.initialize_app(credential_obj)
        return firestore.client()

    def parse_html_file(self, file_path):
        with open(file_path, 'r', encoding='utf-8') as file_object:
            html_content = file_object.read()

        soup_object = BeautifulSoup(html_content, 'html.parser')
        player_stats = {}
        table_elements = soup_object.find_all('table')

        for table in table_elements:
            table_rows = table.find_all('tr')
            if not table_rows:
                continue

            header_columns = table_rows[0].find_all('th')

            if header_columns and header_columns[0].text.strip():
                category_tr = header_columns[0].text.strip()
                category_en = CATEGORY_LABELS.get(category_tr, {}).get("en", category_tr)

                player_stats[category_en] = {}

                for row in table_rows[1:]:
                    columns = row.find_all('td')
                    if len(columns) == 2:
                        stat_name_tr = columns[0].text.strip()
                        stat_value = columns[1].text.strip()

                        if stat_value != '-':
                            stat_name_en = ATTRIBUTE_LABELS.get(stat_name_tr, {}).get("en", stat_name_tr)
                            player_stats[category_en][stat_name_en] = stat_value

            else:
                for row in table_rows:
                    columns = row.find_all('td')
                    if len(columns) == 2:
                        stat_name_tr = columns[0].text.strip()
                        stat_value = columns[1].text.strip()

                        if stat_value != '-':
                            stat_name_en = ATTRIBUTE_LABELS.get(stat_name_tr, {}).get("en", stat_name_tr)
                            stat_value = stat_value.replace(" cm", "").replace(" kg", "").strip()
                            player_stats[stat_name_en] = stat_value

        return localize_data(player_stats, self.output_language)

    def upload_to_firestore(self, player_document_id, player_data):
        players_collection = self.db_client.collection('players')
        document_reference = players_collection.document(player_document_id)
        document_reference.set(player_data)
        print(f"Success: Document '{player_document_id}' has been updated/added in the 'players' collection.")


if __name__ == "__main__":
    folder_path = "player_list"
    html_files_to_process = [file_name for file_name in os.listdir(folder_path) if file_name.endswith(".html")]

    selected_language = prompt_for_language()

    credentials_file = DEFAULT_FIREBASE_CREDENTIALS

    data_manager = PlayerDataManager(credentials_file, selected_language)

    for current_file in html_files_to_process:
        full_file_path = os.path.join(folder_path, current_file)

        if os.path.exists(full_file_path):
            extracted_player_name = os.path.splitext(current_file)[0].lower()

            print(f"Processing data for: {full_file_path}...")
            extracted_stats = data_manager.parse_html_file(full_file_path)

            extracted_stats["name"] = extracted_player_name.capitalize()

            data_manager.upload_to_firestore(extracted_player_name, extracted_stats)
        else:
            print(f"Error: File '{full_file_path}' does not exist. Skipping.")
