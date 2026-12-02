import pymysql
from config import MYSQL


def _conectar():
    return pymysql.connect(**MYSQL, cursorclass=pymysql.cursors.DictCursor, autocommit=True)


def consultar(sql, params=None):
    """SELECT -> lista de dicionários."""
    with _conectar() as con, con.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def executar(sql, params=None):
    """INSERT/UPDATE/DELETE -> (linhas afetadas, último id)."""
    with _conectar() as con, con.cursor() as cur:
        n = cur.execute(sql, params)
        return n, cur.lastrowid


# ---------- Paciente ----------
def inserir_paciente(nome, cpf, nasc, tel):
    return executar("INSERT INTO paciente (nome, cpf, data_nascimento, telefone) VALUES (%s,%s,%s,%s)",
                    (nome, cpf, nasc, tel))

def listar_pacientes():
    return consultar("SELECT * FROM paciente ORDER BY id")

def atualizar_telefone(id_, tel):
    return executar("UPDATE paciente SET telefone=%s WHERE id=%s", (tel, id_))

def excluir_paciente(id_):
    return executar("DELETE FROM paciente WHERE id=%s", (id_,))


# ---------- Médico ----------
def listar_medicos():
    # JOIN: médico + especialidade
    return consultar("""SELECT m.id, m.nome, m.crm, e.nome AS especialidade
                        FROM medico m JOIN especialidade e ON e.id = m.especialidade_id
                        ORDER BY m.id""")

def inserir_medico(nome, crm, especialidade_id):
    return executar("INSERT INTO medico (nome, crm, especialidade_id) VALUES (%s,%s,%s)",
                    (nome, crm, especialidade_id))

def listar_especialidades():
    return consultar("SELECT * FROM especialidade ORDER BY id")


# ---------- Consulta ----------
SQL_CONSULTA = """
    SELECT c.id, c.data_hora, c.status,
           p.id AS paciente_id, p.nome AS paciente, p.cpf,
           m.nome AS medico, e.nome AS especialidade
    FROM consulta c
    JOIN paciente p      ON p.id = c.paciente_id
    JOIN medico m        ON m.id = c.medico_id
    JOIN especialidade e ON e.id = m.especialidade_id
"""

def listar_consultas():
    return consultar(SQL_CONSULTA + " ORDER BY c.data_hora")

def buscar_consulta(id_):
    r = consultar(SQL_CONSULTA + " WHERE c.id=%s", (id_,))
    return r[0] if r else None

def consultas_do_paciente(paciente_id):
    return consultar(SQL_CONSULTA + " WHERE p.id=%s ORDER BY c.data_hora", (paciente_id,))

def agendar_consulta(paciente_id, medico_id, data_hora):
    return executar("INSERT INTO consulta (paciente_id, medico_id, data_hora) VALUES (%s,%s,%s)",
                    (paciente_id, medico_id, data_hora))

def atualizar_status(id_, status):
    return executar("UPDATE consulta SET status=%s WHERE id=%s", (status, id_))

def excluir_consulta(id_):
    return executar("DELETE FROM consulta WHERE id=%s", (id_,))
