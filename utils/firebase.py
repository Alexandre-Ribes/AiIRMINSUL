import firebase_admin
from firebase_admin import credentials

cred = credentials.Certificate("airminsul-firebase-adminsdk-fbsvc-9cdc48dad4.json")
firebase_admin.initialize_app(cred)
