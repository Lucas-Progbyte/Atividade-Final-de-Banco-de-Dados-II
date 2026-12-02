# Clínica - Atividade Final de Banco de Dados II

## Integrantes
- Lucas Acosta Lange
- Igor Henrique Dos Santos Da Silva


## Tema
Sistema de terminal para uma clínica: cadastro de pacientes, médicos e agendamento de consultas, com prontuário clínico de cada consulta.

## Tecnologias
- Linguagem: **Python 3**
- SGBD relacional: **MySQL**
- Banco não relacional: **MongoDB**
- Bibliotecas: `pymysql`, `pymongo`

## Como executar
1. Instale o MySQL e o MongoDB e deixe ambos rodando.
2. Instale as dependências:
   ```
   pip install -r requirements.txt
   ```
3. Crie o banco relacional (ajuste o usuário se necessário):
   ```
   mysql -u root -p < sql/schema.sql
   mysql -u root -p < sql/dados.sql
   ```
4. Crie a coleção, a validação e os índices no MongoDB (uma das opções):
   ```
   mongosh < mongo/prontuarios.js
   ```
   ou, sem o mongosh:
   ```
   python setup_mongo.py
   ```
5. Edite `config.py` com a senha do MySQL.
6. Execute:
   ```
   python app.py
   ```

## Como os bancos são usados
**MySQL** guarda os dados estruturados e relacionais: `especialidade`, `medico`, `paciente` e `consulta` (PKs, FKs, JOINs, CRUD).

**MongoDB** guarda os **prontuários** (coleção `prontuarios`), com CRUD completo, validação `$jsonSchema` (campos obrigatórios, tipos, `minimum`, `minLength/maxLength`, `enum`, `pattern` para CPF) e índices.

## Por que cada dado está onde está
- Pacientes, médicos e consultas têm estrutura fixa e relacionamentos que exigem integridade referencial (não existe consulta sem paciente ou médico) → relacional.
- O prontuário tem estrutura variável: listas de sintomas e de prescrições aninhadas, número diferente por consulta e campos que podem evoluir. Isso cabe naturalmente em um documento e evitaria várias tabelas auxiliares → MongoDB.

## Integração
- **Relatório completo da consulta:** dados da consulta, paciente e médico (MySQL, com JOIN) + prontuário (MongoDB).
- **Histórico do paciente:** todas as consultas (MySQL) com o prontuário de cada uma (MongoDB).
- **Registro de prontuário:** só é aceito se a consulta existir e estiver `realizada` (verificado no MySQL); o CPF gravado vem do MySQL.
- **Exclusão de consulta:** remove a consulta no MySQL e o prontuário no MongoDB.

## Validação no MongoDB
- Obrigatórios: `consulta_id`, `paciente_cpf`, `diagnostico`, `gravidade`, `data_registro`.
- Tipos: `int`, `string`, `array`, `date`.
- `minimum` (consulta_id ≥ 1), `minLength`/`maxLength` (diagnóstico 3–500), `enum` (gravidade: leve, moderada, grave).
- **Regex** do CPF: `^\d{3}\.\d{3}\.\d{3}-\d{2}$` (3 dígitos, ponto, 3 dígitos, ponto, 3 dígitos, hífen, 2 dígitos).
- Demonstração: menu *Demonstração → Inserir documento INVÁLIDO*.

## Índices
- `consulta_id` (único): cada consulta tem no máximo um prontuário, e a busca do prontuário a partir da consulta (relatório integrado) usa esse campo. Sem o índice, o MongoDB varreria a coleção inteira.
- `paciente_cpf`: consulta do histórico clínico de um paciente.

## Modelo ER
Veja `docs/modelo_er.png` (gerado com a engenharia reversa do MySQL Workbench; o arquivo `docs/modelo_er.dbml` traz a mesma estrutura em formato dbdiagram.io).
