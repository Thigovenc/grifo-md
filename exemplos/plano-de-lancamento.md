# Plano de lançamento do app de agendamento

Este é um exemplo do tipo de arquivo que uma IA costuma devolver: longo, com listas, tabelas e código. O lançamento acontece em três ondas ao longo de seis semanas, começando por um grupo pequeno de clientes.

## Resumo

O app permite que salões e clínicas recebam agendamentos sem trocar mensagens. A primeira versão cobre agenda, lembretes e cancelamento. Pagamento fica para depois.

- **Público inicial:** salões com 2 a 8 profissionais
- **Promessa:** marcar um horário em menos de um minuto
- **Meta:** 40 salões ativos no fim da sexta semana

> [!IMPORTANT]
> A segunda onda só começa quando os lembretes estiverem chegando em pelo menos 95% dos casos.

## Como o agendamento funciona

O cliente escolhe o serviço, vê os horários livres e confirma. O salão recebe o aviso na hora.

```mermaid
flowchart LR
  A[Escolhe o serviço] --> B[Vê horários livres]
  B --> C{Horário ainda livre?}
  C -- Sim --> D[Confirma]
  C -- Não --> B
  D --> E[Lembrete 24h antes]
```

### Regras da agenda

1. Cada profissional tem a própria grade de horários
2. Um horário fica reservado por 5 minutos enquanto o cliente confirma
3. Cancelamento é livre até 3 horas antes

### Exemplo de chamada

```javascript
const resposta = await fetch("/api/agendamentos", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    servico: "corte",
    profissional: 12,
    inicio: "2027-02-08T14:30"
  })
});
```

## Cronograma

| Onda | Semanas | Salões | Objetivo |
|---|---|---|---|
| Piloto | 1 e 2 | 5 | Achar falhas na agenda |
| Abertura | 3 e 4 | 15 | Validar os lembretes |
| Expansão | 5 e 6 | 40 | Medir retenção |

## O que falta fazer

### Produto

- [x] Tela de escolha de horário
- [x] Cadastro de profissionais
- [ ] Lembrete automático
- [ ] Cancelamento pelo cliente

### Divulgação

- [ ] Página de apresentação
- [ ] Vídeo curto mostrando um agendamento
- [ ] Lista dos primeiros 5 salões

## Riscos

### Lembretes não chegam

Se a entrega falhar, o cliente esquece e o salão perde o horário.

- Monitorar a taxa de entrega todo dia
- Ter um segundo canal pronto

### Salão continua usando o caderno

Duas agendas ao mesmo tempo geram conflito de horário.

- Importar a agenda atual no primeiro dia
- Acompanhar a primeira semana de perto

## Próximos passos

1. Fechar a lista do piloto
2. Testar os lembretes com a equipe
3. Marcar a data da primeira onda
