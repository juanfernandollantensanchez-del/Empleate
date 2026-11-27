import os
import json
import firebase_admin
from firebase_admin import credentials, firestore

if not firebase_admin._apps:
    cred_env = os.environ.get("FIREBASE_CREDENTIALS")
    if cred_env:
        cred = credentials.Certificate(json.loads(cred_env))
    else:
        ruta = os.path.join(os.path.dirname(os.path.dirname(__file__)), "firebase_key.json")
        cred = credentials.Certificate(ruta)

    firebase_admin.initialize_app(cred)

db = firestore.client()