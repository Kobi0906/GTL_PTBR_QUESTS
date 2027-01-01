# GTL Enhanced 4.0.2

A versão 4.0.1 corrigiu a incompatibilidade de Configuration/HK3GTL, mas a criação de mundo ainda podia falhar na transformação `StagedMultiblockPreviewMixin`. Enhancedcore 6.9.5 esperava uma assinatura de `initializeModule` incompatível com GTLCore 1.2.3.4-fix1. A exceção foi reproduzida em Java 21. O downgrade do GTLCore foi rejeitado porque GTLAdditions 3.6.12Custom exige fix1.

A 4.0.2 utiliza o JAR funcional do autor, SHA-256 `c1da5035a7e82f60f9657bfeca6541cab3cce00353749d64550122492736ef03`, com sete mixins incompatíveis do caminho staged/lazy de prévia desativados. Nenhuma classe ou outro recurso do JAR foi alterado em relação à versão anterior. O conjunto PT-BR possui os mesmos 93 JARs públicos da instalação funcional; EN/ZH mantêm somente as diferenças de tradução já existentes. Configurações, receitas e quests distribuídas são preservadas. Configuration 2.2.1 permanece via JarJar nos clientes, e explícita nos servidores. Nenhum mod privado ou dado de jogo pessoal foi incluído.

## Validação

- Controle de servidor dedicado PT-BR com a lista de 78 JARs idêntica à candidata: mundo normal criado, todas as dimensões salvas, exit 0 (Java 21, Forge 47.4.16).
- Contraprova sem Configuration externo: Skyblock criado e salvo, exit 0; 2.2.1 embutida detectada pelo Forge.
- Os cinco pacotes passaram verificação CRC, SHA-256 e paridade de mods; veja `gtl-enhanced-4.0.2-validation.json`.
- A versão do autor havia funcionado em execução real. A nova distribuição gráfica ainda não foi retestada independentemente; outros erros podem permanecer. Faça backup de saves antes de atualizar e compartilhe `latest.log` e crash report se encontrar problemas.
