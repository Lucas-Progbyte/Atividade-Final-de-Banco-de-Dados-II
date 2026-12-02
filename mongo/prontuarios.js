// Executar com:  mongosh < mongo/prontuarios.js   (ou colar no mongosh)
use("clinica_mongo");

db.prontuarios.drop();

db.createCollection("prontuarios", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["consulta_id", "paciente_cpf", "diagnostico", "gravidade", "data_registro"],
      properties: {
        consulta_id: { bsonType: "int", minimum: 1,
          description: "ID da consulta no MySQL" },
        paciente_cpf: { bsonType: "string",
          pattern: "^\\d{3}\\.\\d{3}\\.\\d{3}-\\d{2}$",
          description: "CPF no formato 000.000.000-00" },
        diagnostico: { bsonType: "string", minLength: 3, maxLength: 500 },
        gravidade: { enum: ["leve", "moderada", "grave"] },
        sintomas: { bsonType: "array", items: { bsonType: "string" } },
        prescricoes: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["medicamento"],
            properties: {
              medicamento: { bsonType: "string" },
              dose: { bsonType: "string" }
            }
          }
        },
        data_registro: { bsonType: "date" }
      }
    }
  },
  validationAction: "error"
});

// Um prontuário por consulta + busca rápida do prontuário de uma consulta
db.prontuarios.createIndex({ consulta_id: 1 }, { unique: true });
// Histórico clínico de um paciente
db.prontuarios.createIndex({ paciente_cpf: 1 });
