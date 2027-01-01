# Contribuindo

Obrigado pelo interesse em melhorar as traduções do GregTech Leisure. Este repositório reúne os arquivos de tradução por versão e idioma, os scripts de empacotamento em `tools/` e as releases importáveis. Contribuições pequenas e focadas são as mais fáceis de revisar e mergear.

## Reportando um problema de tradução

Abra uma issue com o template **Problema de tradução** e informe, sempre que possível:

- a versão exata do modpack (por exemplo, Enhanced 4.0) e o idioma;
- o capítulo e o título da quest, ou o ID da quest se você souber;
- o texto atual e a correção sugerida;
- uma captura de tela, se o problema for de formatação, corte de texto ou código de cor.

Texto cortado, termo técnico errado e frase sem sentido são problemas diferentes e têm correções diferentes, então quanto mais preciso o relato, mais rápido o conserto.

## Reportando crash ou erro ao instalar

Use o template **Crash ou erro de instalação** e anexe o `latest.log` e o crash report, se houver. Informe a versão do pacote, o idioma, o launcher, a versão do Java e se o erro acontece ao criar mundo, ao abrir um mundo existente ou ao iniciar o servidor. Sem o log, quase nunca dá para distinguir erro de tradução de erro do pacote-base.

## Corrigindo uma tradução

1. Faça um fork e crie uma branch a partir da `main` atualizada.
2. Altere apenas os campos de texto (`title`, `subtitle`, `description`, `lock_message` e textos de idioma equivalentes). Não mude IDs, tarefas, recompensas, dependências, comandos nem valores numéricos: o empacotador preserva a mecânica das quests e rejeita alterações fora dos campos de texto.
3. Siga o [glossário PT-BR](docs/GLOSSARIO-PT-BR.md) para os termos técnicos. Se o texto trouxer um termo novo, adicione a linha dele ao glossário no mesmo pull request.
4. Preserve códigos de formatação (`&a`, `§6`, `&l` etc.), placeholders, IDs de itens (`gtceu:machine`), números, unidades (`EU/t`, `FE/t`) e tiers (`ULV`, `LV`, `MV`, ..., `MAX`). Alguns glifos de materiais em chinês são intencionais e devem ser mantidos.
5. Aplique a mesma correção nas outras versões e idiomas em que o texto aparece, quando fizer sentido, e mencione isso no pull request.
6. Confira se o arquivo continua válido: JSON precisa continuar sendo JSON, e arquivos `.snbt` não podem perder chaves ou aspas.

## Mexendo nos scripts

Os scripts em `tools/` usam Python 3. O empacotador de releases (`build_release.py`) não precisa de bibliotecas adicionais; os scripts de tradução automática usam `requests`.

Antes de abrir o pull request, rode os testes:

```sh
cd tools
python -m unittest test_build_release -v
```

Se a sua alteração muda o comportamento do empacotador ou do parser de quests, adicione um teste que cubra o caso novo. Alterações que apagam ou sobrescrevem arquivos devem pedir confirmação ou oferecer backup, nunca apagar em silêncio.

## Abrindo o pull request

- Um assunto por pull request: tradução de um capítulo, correção de um script ou melhoria de documentação.
- Descreva o que mudou, em quais versões/idiomas e como você testou (teste automatizado, abertura no jogo, servidor dedicado etc.). Se não testou no jogo, diga isso explicitamente.
- Não inclua arquivos de runtime da sua instância (`usercache.json`, saves, logs, caches) nem pacotes gerados; releases são publicadas separadamente com hashes de verificação.
- Mantenha o diff revisável: evite reformatar arquivos inteiros quando a mudança é de poucas linhas.

## Licença e créditos

Os créditos aos autores do GregTech Leisure, dos mods e dos addons estão no README. Ao contribuir, você concorda que a sua contribuição seja distribuída junto com o projeto nos mesmos termos em que ele é publicado.
