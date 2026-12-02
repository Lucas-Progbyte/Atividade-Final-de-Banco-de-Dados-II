from datetime import datetime
from pymongo import MongoClient
from config import MONGO_URI, MONGO_DB

_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
prontuarios = _client[MONGO_DB]["prontuarios"]


def testar_conexao():
    _client.admin.command("ping")


def inserir_prontuario(consulta_id, cpf, diagnostico, gravidade, sintomas, prescricoes):
    doc = {
        "consulta_id": int(consulta_id),
        "paciente_cpf": cpf,
        "diagnostico": diagnostico,
        "gravidade": gravidade,
        "sintomas": sintomas,
        "prescricoes": prescricoes,
        "data_registro": datetime.now(),
    }
    return prontuarios.insert_one(doc).inserted_id


def inserir_documento_cru(doc):
    """Usado na demonstração do documento inválido."""
    return prontuarios.insert_one(doc).inserted_id


def buscar_por_consulta(consulta_id):
    return prontuarios.find_one({"consulta_id": int(consulta_id)})


def listar_todos():
    return list(prontuarios.find().sort("data_registro", -1))


def buscar_por_consultas(ids):
    return {d["consulta_id"]: d for d in prontuarios.find({"consulta_id": {"$in": list(ids)}})}


def atualizar_diagnostico(consulta_id, novo_diag):
    return prontuarios.update_one({"consulta_id": int(consulta_id)},
                                  {"$set": {"diagnostico": novo_diag}}).modified_count


def adicionar_prescricao(consulta_id, medicamento, dose):
    return prontuarios.update_one({"consulta_id": int(consulta_id)},
                                  {"$push": {"prescricoes": {"medicamento": medicamento, "dose": dose}}}
                                  ).modified_count


def excluir_por_consulta(consulta_id):
    return prontuarios.delete_one({"consulta_id": int(consulta_id)}).deleted_count


def explicar_busca(consulta_id):
    """Mostra que a busca usa o índice (IXSCAN) - útil na apresentação."""
    plano = prontuarios.find({"consulta_id": int(consulta_id)}).explain()
    estagio = plano["queryPlanner"]["winningPlan"]
    return estagio
