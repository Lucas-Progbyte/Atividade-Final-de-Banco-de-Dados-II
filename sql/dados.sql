USE clinica;

INSERT INTO especialidade (nome) VALUES ('Clínico Geral'), ('Cardiologia'), ('Dermatologia');

INSERT INTO medico (nome, crm, especialidade_id) VALUES
 ('Dra. Ana Souza', 'CRM-RS 11111', 1),
 ('Dr. Carlos Lima', 'CRM-RS 22222', 2),
 ('Dra. Marina Reis', 'CRM-RS 33333', 3);

INSERT INTO paciente (nome, cpf, data_nascimento, telefone) VALUES
 ('João Silva', '111.111.111-11', '1990-05-10', '53 99999-0001'),
 ('Maria Oliveira', '222.222.222-22', '1985-11-23', '53 99999-0002'),
 ('Pedro Santos', '333.333.333-33', '2001-02-14', '53 99999-0003');

INSERT INTO consulta (paciente_id, medico_id, data_hora, status) VALUES
 (1, 1, '2026-11-20 09:00:00', 'realizada'),
 (2, 2, '2026-11-21 10:30:00', 'realizada'),
 (1, 2, '2026-12-10 14:00:00', 'agendada'),
 (3, 3, '2026-12-11 16:00:00', 'agendada');
