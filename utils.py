import firebase_admin
from firebase_admin import firestore
import firebase  # ton fichier firebase.py qui initialise Firebase

db = firestore.client()

# ===================== FONCTIONS EXISTANTES =====================

def load_data():
    """
    Charge toutes les données depuis Firestore.
    Retourne un dictionnaire au même format que ton ancien JSON.
    """
    users_ref = db.collection("users")
    docs = users_ref.stream()
    data = {}
    for doc in docs:
        data[doc.id] = doc.to_dict()  # chaque doc correspond à un user_id
    return data


def save_data(data):
    """
    Enregistre toutes les données dans Firestore.
    data doit avoir la structure {user_id: {char_name: {...}}}
    """
    users_ref = db.collection("users")
    for user_id, chars in data.items():
        users_ref.document(user_id).set(chars)


def get_user_char(user_id, char_name):
    """
    Récupère un personnage spécifique d’un utilisateur.
    """
    doc_ref = db.collection("users").document(str(user_id))
    doc = doc_ref.get()
    if doc.exists:
        chars = doc.to_dict()
        return chars.get(char_name.lower())
    return None


def save_user_char(user_id, char_name, char_data):
    """
    Sauvegarde ou met à jour un personnage spécifique.
    """
    doc_ref = db.collection("users").document(str(user_id))
    doc = doc_ref.get()
    if doc.exists:
        chars = doc.to_dict()
    else:
        chars = {}
    chars[char_name.lower()] = char_data
    doc_ref.set(chars)


# ===================== VÉRIFICATION DE LA BASE =====================

import firebase_admin
from firebase_admin import firestore
import firebase  # ton fichier firebase.py qui initialise Firebase

db = firestore.client()

def check_and_fix_database():
    """
    Vérifie chaque utilisateur dans Firestore et chaque personnage.
    Ajoute les champs manquants (inventory, affiliation, etc.) si besoin.
    """
    print("🔍 Vérification de la base de données Firestore...")

    users_ref = db.collection("users")
    users = list(users_ref.stream())

    if not users:
        print("⚠️ Aucun utilisateur trouvé dans Firestore.")
        return

    updated_count = 0
    total_users = len(users)

    for user_doc in users:
        user_id = user_doc.id
        user_data = user_doc.to_dict()

        if not user_data:
            print(f"⚠️ Utilisateur {user_id} vide, aucun personnage trouvé.")
            continue

        print(f"👤 Vérification de l'utilisateur {user_id} (personnages : {list(user_data.keys())})")

        modified = False

        for char_name, char_data in user_data.items():
            if not isinstance(char_data, dict):
                continue  # ignore tout ce qui n'est pas un personnage

            print(f"   🧾 Vérif du personnage : {char_name}")
            default_fields = {
                "nom": char_name.upper(),
                "Salaire": 0,
                "pocket_money": 0,
                "bank_money": 0,
                "affiliation": "",
                "inventory": []
            }

            for key, default_value in default_fields.items():
                if key not in char_data:
                    print(f"   🩹 Ajout du champ manquant '{key}' pour {char_name}")
                    char_data[key] = default_value
                    modified = True

            # mise à jour locale
            user_data[char_name] = char_data

        if modified:
            users_ref.document(user_id).set(user_data)
            updated_count += 1
            print(f"✅ {user_id} mis à jour avec les nouveaux champs.")

    print(f"✅ Vérification terminée : {updated_count} utilisateur(s) mis à jour sur {total_users}.")

