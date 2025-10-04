import os
import firebase_admin
from firebase_admin import credentials, firestore

# Récupère le JSON depuis un chemin ou variable d'env
cred_path = os.getenv("FIREBASE_CRED_PATH", "airminsul-firebase-adminsdk-fbsvc-9cdc48dad4.json")
cred = credentials.Certificate(cred_path)

# Initialise l'app seulement si ce n'est pas déjà fait
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred)

db = firestore.client()