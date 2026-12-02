"""Clínica - aplicação de terminal integrando MySQL e MongoDB."""
from datetime import datetime
import pymysql
from pymongo.errors import WriteError, DuplicateKeyError, ServerSelectionTimeoutError

import db_mysql as sql
import db_mongo as mongo
import integracao


# ---------- utilitários ----------
def tabela(linhas, colunas=None):
    if not linhas:
        print("  (nenhum registro)")
        return
    colunas = colunas or list(linhas[0].keys())
    for l in linhas:
        print("  " + " | ".join(f"{c}: {l[c]}" for c in colunas))


def pedir(msg, padrao=None):
    v = input(f"{msg}{f' [{padrao}]' if padrao else ''}: ").strip()
    return v or padrao


def pedir_int(msg):
    while True:
        try:
            return int(input(f"{msg}: "))
        except ValueError:
            print("  Digite um número inteiro.")


def mostrar_prontuario(p):
    if not p:
        print("  Prontuário (MongoDB): ainda não registrado.")
        return
    print("  --- Prontuário (MongoDB) ---")
    print(f"  Diagnóstico: {p['diagnostico']}  | Gravidade: {p['gravidade']}")
    print(f"  Sintomas: {', '.join(p.get('sintomas', [])) or '-'}")
    for r in p.get("prescricoes", []):
        print(f"  Prescrição: {r['medicamento']} ({r.get('dose', '-')})")
    print(f"  Registrado em: {p['data_registro']:%d/%m/%Y %H:%M}")


def seguro(func):
    """Captura erros dos dois bancos e mostra mensagens amigáveis."""
    def wrapper():
        try:
            func()
        except pymysql.err.IntegrityError as e:
            print(f"\n  [MySQL] Violação de integridade: {e.args[1]}")
        except pymysql.MySQLError as e:
            print(f"\n  [MySQL] Erro: {e}")
        except DuplicateKeyError:
            print("\n  [MongoDB] Já existe prontuário para essa consulta (índice único).")
        except WriteError as e:
            if e.code == 121:
                print("\n  [MongoDB] DOCUMENTO REJEITADO pela validação $jsonSchema.")
                print(f"  Detalhes: {e.details.get('errInfo', {}).get('details', e.details)}")
            else:
                print(f"\n  [MongoDB] Erro de escrita: {e}")
        except ValueError as e:
            print(f"\n  Aviso: {e}")
    return wrapper


# ---------- Pacientes (MySQL) ----------
@seguro
def pacientes_incluir():
    sql.inserir_paciente(pedir("Nome"), pedir("CPF (000.000.000-00)"),
                         pedir("Nascimento (AAAA-MM-DD)"), pedir("Telefone"))
    print("  Paciente cadastrado.")

@seguro
def pacientes_listar():
    tabela(sql.listar_pacientes())

@seguro
def pacientes_alterar():
    n, _ = sql.atualizar_telefone(pedir_int("ID do paciente"), pedir("Novo telefone"))
    print("  Atualizado." if n else "  Paciente não encontrado.")

@seguro
def pacientes_excluir():
    n, _ = sql.excluir_paciente(pedir_int("ID do paciente"))
    print("  Excluído." if n else "  Paciente não encontrado.")


# ---------- Médicos (MySQL, com JOIN) ----------
@seguro
def medicos_listar():
    tabela(sql.listar_medicos())

@seguro
def medicos_incluir():
    tabela(sql.listar_especialidades())
    sql.inserir_medico(pedir("Nome"), pedir("CRM"), pedir_int("ID da especialidade"))
    print("  Médico cadastrado.")


# ---------- Consultas (MySQL, com JOIN) ----------
@seguro
def consultas_listar():
    tabela(sql.listar_consultas(), ["id", "data_hora", "status", "paciente", "medico", "especialidade"])

@seguro
def consultas_agendar():
    tabela(sql.listar_pacientes(), ["id", "nome"])
    pid = pedir_int("ID do paciente")
    tabela(sql.listar_medicos(), ["id", "nome", "especialidade"])
    mid = pedir_int("ID do médico")
    dh = pedir("Data e hora (AAAA-MM-DD HH:MM)")
    datetime.strptime(dh, "%Y-%m-%d %H:%M")  # valida o formato
    sql.agendar_consulta(pid, mid, dh)
    print("  Consulta agendada.")

@seguro
def consultas_status():
    n, _ = sql.atualizar_status(pedir_int("ID da consulta"),
                                pedir("Novo status (agendada/realizada/cancelada)"))
    print("  Atualizado." if n else "  Consulta não encontrada.")

@seguro
def consultas_excluir():
    n_sql, n_mongo = integracao.excluir_consulta_completa(pedir_int("ID da consulta"))
    print(f"  MySQL: {n_sql} consulta(s) excluída(s) | MongoDB: {n_mongo} prontuário(s) excluído(s).")


# ---------- Prontuários (MongoDB) ----------
@seguro
def prontuario_incluir():
    cid = pedir_int("ID da consulta (deve estar 'realizada')")
    diag = pedir("Diagnóstico")
    grav = pedir("Gravidade (leve/moderada/grave)")
    sint = [s.strip() for s in (pedir("Sintomas separados por vírgula", "") or "").split(",") if s.strip()]
    presc = []
    while pedir("Adicionar prescrição? (s/n)", "n").lower() == "s":
        presc.append({"medicamento": pedir("Medicamento"), "dose": pedir("Dose")})
    integracao.registrar_prontuario(cid, diag, grav, sint, presc)
    print("  Prontuário registrado no MongoDB.")

@seguro
def prontuario_consultar():
    mostrar_prontuario(mongo.buscar_por_consulta(pedir_int("ID da consulta")))

@seguro
def prontuario_listar():
    docs = mongo.listar_todos()
    for d in docs:
        print(f"  consulta {d['consulta_id']} | {d['paciente_cpf']} | {d['diagnostico']} ({d['gravidade']})")
    if not docs:
        print("  (nenhum prontuário)")

@seguro
def prontuario_alterar():
    cid = pedir_int("ID da consulta")
    if pedir("1) Alterar diagnóstico  2) Adicionar prescrição", "1") == "2":
        n = mongo.adicionar_prescricao(cid, pedir("Medicamento"), pedir("Dose"))
    else:
        n = mongo.atualizar_diagnostico(cid, pedir("Novo diagnóstico"))
    print("  Atualizado." if n else "  Nada alterado (prontuário não encontrado?).")

@seguro
def prontuario_excluir():
    n = mongo.excluir_por_consulta(pedir_int("ID da consulta"))
    print("  Excluído." if n else "  Prontuário não encontrado.")


# ---------- Integração (MySQL + MongoDB) ----------
@seguro
def relatorio():
    c, p = integracao.relatorio_consulta(pedir_int("ID da consulta"))
    if not c:
        print("  Consulta não encontrada.")
        return
    print(f"\n  === Consulta #{c['id']} (MySQL) ===")
    print(f"  Paciente: {c['paciente']} (CPF {c['cpf']})")
    print(f"  Médico: {c['medico']} - {c['especialidade']}")
    print(f"  Data: {c['data_hora']} | Status: {c['status']}")
    mostrar_prontuario(p)

@seguro
def historico():
    tabela(sql.listar_pacientes(), ["id", "nome"])
    for c, p in integracao.historico_paciente(pedir_int("ID do paciente")):
        print(f"\n  Consulta #{c['id']} - {c['data_hora']} - {c['medico']} ({c['status']})")
        mostrar_prontuario(p)


# ---------- Demonstração da validação ----------
@seguro
def demo_documento_invalido():
    print("  Tentando inserir: CPF inválido, nota de gravidade inexistente, diagnóstico curto...")
    mongo.inserir_documento_cru({
        "consulta_id": 999, "paciente_cpf": "12345678900",
        "diagnostico": "ab", "gravidade": "gravissima",
        "data_registro": datetime.now(),
    })

@seguro
def demo_indice():
    cid = pedir_int("ID da consulta")
    print("  Plano de execução (procure IXSCAN = usou o índice):")
    print(" ", mongo.explicar_busca(cid))


# ---------- Menus ----------
MENUS = {
    "Pacientes (MySQL)": [("Incluir", pacientes_incluir), ("Listar", pacientes_listar),
                          ("Alterar telefone", pacientes_alterar), ("Excluir", pacientes_excluir)],
    "Médicos (MySQL)": [("Listar (JOIN com especialidade)", medicos_listar), ("Incluir", medicos_incluir)],
    "Consultas (MySQL)": [("Listar (JOIN)", consultas_listar), ("Agendar", consultas_agendar),
                          ("Alterar status", consultas_status),
                          ("Excluir (MySQL + prontuário no Mongo)", consultas_excluir)],
    "Prontuários (MongoDB)": [("Incluir", prontuario_incluir), ("Consultar por consulta", prontuario_consultar),
                              ("Listar todos", prontuario_listar), ("Alterar", prontuario_alterar),
                              ("Excluir", prontuario_excluir)],
    "Integração MySQL + MongoDB": [("Relatório completo da consulta", relatorio),
                                   ("Histórico do paciente", historico)],
    "Demonstração": [("Inserir documento INVÁLIDO ($jsonSchema)", demo_documento_invalido),
                     ("Mostrar uso do índice (explain)", demo_indice)],
}


def submenu(titulo, opcoes):
    while True:
        print(f"\n--- {titulo} ---")
        for i, (nome, _) in enumerate(opcoes, 1):
            print(f"  {i}) {nome}")
        print("  0) Voltar")
        esc = input("Opção: ").strip()
        if esc == "0":
            return
        if esc.isdigit() and 1 <= int(esc) <= len(opcoes):
            opcoes[int(esc) - 1][1]()
        else:
            print("  Opção inválida.")


def main():
    try:
        mongo.testar_conexao()
        sql.consultar("SELECT 1")
    except ServerSelectionTimeoutError:
        print("Não foi possível conectar ao MongoDB. Ele está rodando?")
        return
    except pymysql.MySQLError as e:
        print(f"Não foi possível conectar ao MySQL: {e}\nConfira o config.py e rode sql/schema.sql.")
        return
    print("Conectado ao MySQL e ao MongoDB.")
    titulos = list(MENUS)
    while True:
        print("\n===== CLÍNICA =====")
        for i, t in enumerate(titulos, 1):
            print(f"  {i}) {t}")
        print("  0) Sair")
        esc = input("Opção: ").strip()
        if esc == "0":
            break
        if esc.isdigit() and 1 <= int(esc) <= len(titulos):
            submenu(titulos[int(esc) - 1], MENUS[titulos[int(esc) - 1]])
        else:
            print("  Opção inválida.")


if __name__ == "__main__":
    main()
