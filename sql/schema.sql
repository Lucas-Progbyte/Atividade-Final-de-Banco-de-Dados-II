DROP DATABASE IF EXISTS clinica;
CREATE DATABASE clinica CHARACTER SET utf8mb4;
USE clinica;

CREATE TABLE especialidade (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE medico (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(100) NOT NULL,
  crm VARCHAR(20) NOT NULL UNIQUE,
  especialidade_id INT NOT NULL,
  FOREIGN KEY (especialidade_id) REFERENCES especialidade(id)
);

CREATE TABLE paciente (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(100) NOT NULL,
  cpf CHAR(14) NOT NULL UNIQUE,          -- formato 000.000.000-00
  data_nascimento DATE NOT NULL,
  telefone VARCHAR(20)
);

CREATE TABLE consulta (
  id INT AUTO_INCREMENT PRIMARY KEY,
  paciente_id INT NOT NULL,
  medico_id INT NOT NULL,
  data_hora DATETIME NOT NULL,
  status ENUM('agendada','realizada','cancelada') NOT NULL DEFAULT 'agendada',
  FOREIGN KEY (paciente_id) REFERENCES paciente(id),
  FOREIGN KEY (medico_id) REFERENCES medico(id)
);
