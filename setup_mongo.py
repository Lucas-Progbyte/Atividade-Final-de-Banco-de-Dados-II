"""Cria coleção, validação $jsonSchema e índices (equivalente a mongo/prontuarios.js).
Use se não tiver o mongosh instalado:  python setup_mongo.py"""
from pymongo import MongoClient, ASCENDING
from config import MONGO_URI, MONGO_DB

db = MongoClient(MONGO_URI)[MONGO_DB]
db.drop_collection("prontuarios")
db.create_collection("prontuarios", validator={"$jsonSchema": {
    "bsonType": "object",
    "required": ["consulta_id", "paciente_cpf", "diagnostico", "gravidade", "data_registro"],
    "properties": {
        "consulta_id": {"bsonType": "int", "minimum": 1},
        "paciente_cpf": {"bsonType": "string", "pattern": r"^\d{3}\.\d{3}\.\d{3}-\d{2}$"},
        "diagnostico": {"bsonType": "string", "minLength": 3, "maxLength": 500},
        "gravidade": {"enum": ["leve", "moderada", "grave"]},
        "sintomas": {"bsonType": "array", "items": {"bsonType": "string"}},
        "prescricoes": {"bsonType": "array", "items": {
            "bsonType": "object", "required": ["medicamento"],
            "properties": {"medicamento": {"bsonType": "string"}, "dose": {"bsonType": "string"}}}},
        "data_registro": {"bsonType": "date"},
    }}}, validationAction="error")
db.prontuarios.create_index([("consulta_id", ASCENDING)], unique=True)
db.prontuarios.create_index([("paciente_cpf", ASCENDING)])
print("Coleção 'prontuarios' criada com validação e índices.")
