"""Funcionalidades que usam MySQL + MongoDB juntos."""
import db_mysql as sql
import db_mongo as mongo


def registrar_prontuario(consulta_id, diagnostico, gravidade, sintomas, prescricoes):
    """Só permite prontuário de consulta existente e realizada (checa no MySQL, grava no Mongo)."""
    c = sql.buscar_consulta(consulta_id)
    if not c:
        raise ValueError("Consulta não encontrada no MySQL.")
    if c["status"] != "realizada":
        raise ValueError(f"Consulta está '{c['status']}'. Só consultas 'realizada' recebem prontuário.")
    # O CPF vem do MySQL (fonte da verdade do cadastro)
    return mongo.inserir_prontuario(consulta_id, c["cpf"], diagnostico, gravidade, sintomas, prescricoes)


def relatorio_consulta(consulta_id):
    """Dados administrativos (MySQL) + dados clínicos (MongoDB)."""
    c = sql.buscar_consulta(consulta_id)
    if not c:
        return None, None
    return c, mongo.buscar_por_consulta(consulta_id)


def historico_paciente(paciente_id):
    """Todas as consultas do paciente (MySQL) com o prontuário de cada uma (MongoDB)."""
    consultas = sql.consultas_do_paciente(paciente_id)
    pront = mongo.buscar_por_consultas([c["id"] for c in consultas])
    return [(c, pront.get(c["id"])) for c in consultas]


def excluir_consulta_completa(consulta_id):
    """Remove a consulta no MySQL e o prontuário correspondente no MongoDB."""
    n_mongo = mongo.excluir_por_consulta(consulta_id)
    n_sql, _ = sql.excluir_consulta(consulta_id)
    return n_sql, n_mongo
