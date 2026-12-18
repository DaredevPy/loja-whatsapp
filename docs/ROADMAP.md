# Roadmap — Loja WhatsApp

## Fase 0 — Desenho (atual)
- [x] Repositório público criado
- [x] Arquitetura, requisitos e decisões documentados
- [ ] Validar custo/limites da API oficial do WhatsApp (Meta/BSP)
- [ ] Validar custo e webhook do provedor de pagamento

## Fase 1 — Núcleo sem canal
- [ ] Comandos do núcleo (catálogo, carrinho, pedido, estoque) com testes
- [ ] Idempotência e reserva de estoque provadas em PostgreSQL real
- [ ] CLI administrativa chamando os mesmos comandos

## Fase 2 — Canal em sandbox
- [ ] Webhook do WhatsApp recebendo mensagens de teste
- [ ] Fluxo completo: catálogo → carrinho → link → pagamento simulado → baixa
- [ ] Templates de mensagem aprovados

## Fase 3 — Piloto real
- [ ] Um lojista real, catálogo real, número oficial
- [ ] Medir: conversão, custo por conversa, custo por venda
- [ ] Decidir modelo de cobrança com número real na mão

## Regra de avanço
Nenhuma fase começa prometendo a próxima. Piloto vendendo vale mais que
plataforma completa sem cliente.
