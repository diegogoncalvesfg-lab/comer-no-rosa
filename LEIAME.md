# Onde comer e serviços no Rosa · Chalés Caramelo do Rosa

Página para hóspedes, em português e espanhol, com restaurantes, bares e cafés por cozinha e
os serviços úteis da região (saúde, farmácias, mercados, carro e chaveiro). É um app só: não
tem link para nenhum outro.

**Nenhum telefone ou contato entra no site**: ele é público. O `build.py` recusa gerar a página
se achar um número de telefone.

## Como funciona

A página não busca nada na internet. O GitHub roda o `build.py` quando `comer.json` ou
`modelo.html` mudam e publica o resultado. A página fica guardada no celular e abre sem
internet (os mapas precisam de sinal).

## Instalação (uma vez)

1. Torne o repositório **público** (Settings → General → Danger Zone → Change visibility).
   O GitHub Pages gratuito exige repositório público, e não há nada sigiloso nele.
2. **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. **Actions → Publicar Onde comer no Rosa → Run workflow**.
4. O endereço fica `https://diegogoncalvesfg-lab.github.io/comer-no-rosa/`. É o link do QR code.

## Editar o conteúdo: `comer.json`

Edite direto no GitHub (ícone do lápis). Ao salvar, a página se atualiza em cerca de 1 minuto.
O campo `_leia`, no começo do arquivo, explica cada campo. O essencial:

- `comer`: cada lugar tem `nome`, `curto` (nome na grade), `secao`, `regiao`, `desc`, `onde`,
  `preco` (1 = até R$ 60, 2 = até R$ 130, 3 = acima, por pessoa; `null` = sem preço; `loja`, opcional, diz o tipo quando não é restaurante, como Açougue, e tira o valor por pessoa) e `mapa`
  (texto buscado no botão "Como chegar").
- `grupos`: as faixas de cozinha, na ordem em que aparecem; cada faixa junta seções.
- `utilidades`: serviços, com `tipo` (saude, farm, merc, carro, chave), `local` (aparece embaixo
  do nome) e `ordem` (opcional, põe primeiro). `conferir: true` esconde o item do site.
- Campos que começam com `_` são notas internas (fontes, motivo de saída) e não vão para a página.
- `_fora_do_app`: lugares retirados, com o motivo.

## Manutenção

- Revise a lista a cada temporada (restaurantes fecham e mudam de horário) e atualize
  `comer_revisado` com o mês da revisão.
- **Fonte**: `cormorant-600.woff2` é servida pelo próprio site (SIL Open Font License).

## Testar no computador

```
python3 build.py        # gera _site/index.html
```
