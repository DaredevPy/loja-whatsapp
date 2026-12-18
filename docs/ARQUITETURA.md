# Arquitetura — Loja WhatsApp

> Plataforma de vendas direto pelo WhatsApp: catálogo, link de compra/pagamento
> e baixa de estoque. Repositório separado da Loja Estática — estudo e produto
> próprio, sem alterar o e-commerce principal.

## Tese

Poucas plataformas no Brasil vendem direto dentro do WhatsApp, e as que fazem
cobram caro por transação. A aposta: o cliente compra sem sair da conversa,
o lojista recebe pedido pago com estoque baixado, e a plataforma cobra pelo
serviço — não uma fatia abusiva de cada venda.

## Princípio central: sistema que executa, não robô que conversa

Inspirado no CLI-Anything (HKUDS): software nativo para agentes. Cada ação do
negócio é um comando interno limpo, previsível e auditável, com entrada e
saída estruturadas (JSON). O WhatsApp é só uma das interfaces que chamam esses
comandos; um agente de IA, um painel web ou uma CLI administrativa chamam os
mesmos comandos, sem duplicar regra de negócio.

Comandos do núcleo (exemplos):

- `catalogo.listar` / `catalogo.buscar`
- `carrinho.adicionar` / `carrinho.remover` / `carrinho.resumo`
- `pedido.criar` (com chave de idempotência)
- `pagamento.gerar_link`
- `pagamento.confirmar` (via webhook do provedor)
- `estoque.reservar` / `estoque.baixar` / `estoque.liberar`
- `pedido.status` / `pedido.historico`

## Blocos

```
Cliente no WhatsApp
        |
        v
[1] Canal WhatsApp (API oficial da Meta / BSP)
    - recebe mensagens e cliques (webhook)
    - envia catálogo, botões, listas e link de pagamento
    - templates aprovados para mensagens fora da janela de 24h
        |
        v
[2] Back-end (Python + FastAPI)
    - interpreta a intenção e chama comandos do núcleo
    - máquina de estados da conversa e do pedido
    - idempotência em toda escrita (mensagem repetida não duplica pedido)
    - Outbox transacional para notificações (nada se perde se cair no meio)
        |
        v
[3] PostgreSQL
    - catálogo, estoque, pedidos, pagamentos, histórico auditável
    - reserva de estoque com prazo; baixa definitiva só após pagamento
    - operação condicional atômica: dois clientes, último item, um vence
        |
        v
[4] Pagamento (Mercado Pago / Pix)
    - link de pagamento gerado por pedido
    - webhook confirma; só então baixa estoque e avisa o lojista
```

## Fluxo de compra

1. Cliente chama no WhatsApp da loja.
2. Bot apresenta catálogo (lista/botões) e monta o carrinho na conversa.
3. Cliente confirma; sistema cria o pedido com chave de idempotência e
   reserva o estoque por prazo curto.
4. Sistema gera o link de pagamento (Pix/cartão) e envia na conversa.
5. Provedor confirma via webhook; sistema baixa o estoque, marca o pedido
   como pago e notifica o lojista (e-mail/WhatsApp).
6. Sem pagamento no prazo, a reserva expira e o estoque volta a ficar
   disponível — sem intervenção manual.

## Regras que não se negociam

- Mensagem ou webhook repetido nunca duplica pedido, cobrança ou baixa.
- Estoque nunca fica negativo; disponível = físico − reservas ativas.
- Toda mudança de estado do pedido fica registrada (quem, quando, por quê).
- Dinheiro só muda de estado com confirmação do provedor, nunca com
  "o cliente disse que pagou".
- Dados pessoais mínimos, com consentimento registrado (LGPD).

## Fora do escopo inicial

- Automação não oficial do WhatsApp (risco de banimento do número do lojista).
- Multi-loja completo antes de um lojista real vendendo.
- IA generativa decidindo preço, desconto ou baixa — IA conversa, o núcleo decide.

## Próximos passos

1. Validar custo e limites da API oficial do WhatsApp (Meta/BSP) e do
   provedor de pagamento para o volume de um lojista pequeno.
2. Protótipo do núcleo de comandos com testes, sem canal ainda.
3. Canal WhatsApp em ambiente de teste (número sandbox).
4. Um lojista piloto real antes de qualquer promessa comercial.
