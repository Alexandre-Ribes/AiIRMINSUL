# utils.py
from firebase_admin import firestore
import firebase_admin
import firebase  # ton firebase.py qui initialise l'app

db = firestore.client()

def load_data():
    """Charge toutes les données des utilisateurs depuis Firestore."""
    users_ref = db.collection("users")
    docs = users_ref.stream()
    data = {}
    for doc in docs:
        data[doc.id] = doc.to_dict()  # Chaque doc correspond à un user_id
    return data

def save_data(data):
    """Enregistre toutes les données dans Firestore."""
    users_ref = db.collection("users")
    for user_id, chars in data.items():
        users_ref.document(user_id).set(chars)

def get_user_char(user_id, char_name):
    """Récupère un personnage spécifique d’un utilisateur."""
    doc_ref = db.collection("users").document(str(user_id))
    doc = doc_ref.get()
    if doc.exists:
        chars = doc.to_dict()
        return chars.get(char_name.lower())  # clé en minuscule
    return None

def save_user_char(user_id, char_name, char_data):
    """Sauvegarde ou met à jour un personnage spécifique."""
    doc_ref = db.collection("users").document(str(user_id))
    doc = doc_ref.get()
    if doc.exists:
        chars = doc.to_dict()
    else:
        chars = {}
    chars[char_name.lower()] = char_data
    doc_ref.set(chars)
