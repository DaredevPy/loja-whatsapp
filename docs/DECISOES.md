# Decisões — Loja WhatsApp

## Tomadas

| # | Decisão | Motivo |
|---|---------|--------|
| D-01 | Repositório separado da Loja Estática | Não contaminar o e-commerce principal; produto e tese próprios |
| D-02 | Repositório público | Compartilhar e discutir com o Hugo |
| D-03 | Canal somente API oficial do WhatsApp (Meta/BSP) | Automação não oficial bane o número do lojista |
| D-04 | Núcleo de comandos estruturados (estilo CLI-Anything) | WhatsApp, painel, CLI e agente chamam a mesma regra; auditável |
| D-05 | Baixa de estoque só após webhook de pagamento | "Cliente disse que pagou" não é confirmação |
| D-06 | Reserva de estoque com prazo ao gerar link | Segura o item sem travar estoque de quem não paga |
| D-07 | Idempotência em toda escrita | Mensagem/webhook repetido não duplica pedido nem baixa |
| D-08 | IA conversa, núcleo decide | Preço, desconto e baixa são regra determinística |

## Em aberto

- Provedor de pagamento inicial: Mercado Pago, Pix direto ou outro?
- BSP do WhatsApp ou API oficial direta com a Meta? Custo por conversa?
- Modelo de cobrança do lojista: mensalidade fixa, por pedido ou híbrido?
- Um número de WhatsApp por lojista ou número único da plataforma?
- Quem é o lojista piloto e qual o catálogo dele?
