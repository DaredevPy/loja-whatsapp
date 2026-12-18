# Requisitos — Loja WhatsApp

## Funcionais

### Cliente (no WhatsApp)
- Ver catálogo da loja (lista/botões) sem sair da conversa.
- Montar carrinho: adicionar, remover, ver resumo e total.
- Confirmar pedido e receber link de pagamento (Pix/cartão).
- Receber confirmação de pagamento e status do pedido na conversa.
- Consultar status de um pedido já feito.

### Lojista
- Cadastrar produtos, preços e estoque.
- Receber aviso de venda paga (e-mail/WhatsApp) com os itens do pedido.
- Ver pedidos por estado: aguardando pagamento, pago, cancelado, expirado.
- Ajustar estoque manualmente, sem furar reserva ativa.

### Sistema
- Criar pedido com chave de idempotência: mensagem repetida não duplica.
- Reservar estoque por prazo curto ao gerar o link; expirar sem pagamento.
- Baixar estoque somente após confirmação do provedor via webhook.
- Registrar histórico auditável de cada mudança de estado.
- Notificar via Outbox transacional: nada se perde se cair no meio.

## Não funcionais

- Estoque nunca negativo; disponível = físico − reservas ativas.
- Webhook repetido do provedor nunca duplica baixa nem cobrança.
- Dados pessoais mínimos, consentimento registrado (LGPD).
- Canal somente pela API oficial do WhatsApp (Meta/BSP): nada de automação
  não oficial que arrisque banir o número do lojista.
- Núcleo de comandos estruturados (JSON), chamável por WhatsApp, painel,
  CLI administrativa ou agente de IA — mesma regra de negócio, sem duplicar.

## Fora do escopo inicial

- Multi-loja completo antes de um lojista piloto real.
- IA generativa decidindo preço, desconto ou baixa de estoque.
- Frete calculado por transportadora (começa com valor fixo/retirada).
