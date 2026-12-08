# SupercopaStrap

Launcher e toolkit independente para Roblox, com perfil inicial dedicado ao **Realistic Street Soccer**.

- Jogo: https://www.roblox.com/games/14315258385/Realistic-Street-Soccer
- Place ID: `14315258385`
- Versão: `v0.2.0`

## Recursos

- Interface desktop escura com identidade roxo neon e ciano.
- Inicialização direta do Realistic Street Soccer.
- Editor local de Flags: adicionar, editar, excluir, ativar/desativar e pesquisar.
- Tipos suportados no editor: Boolean, Integer, Double e String.
- Importação/exportação de perfis JSON.
- Diagnóstico básico de CPU, memória e detecção do processo Roblox.

## Instalação

Windows 10/11 e Python 3.10+.

1. Execute `instalar.bat`.
2. O script instala as dependências e abre o SupercopaStrap.

## Segurança e limitações

O editor guarda perfis no arquivo `flags_profile.json` e permite importar/exportar JSON. **Ele não grava Fast Flags no diretório do Roblox nem aplica automaticamente valores experimentais.** Uma Flag desconhecida pode ser ignorada pelo jogo ou ter efeitos imprevisíveis se aplicada por ferramentas externas.

O programa não injeta DLL, não altera memória do jogo, não automatiza partidas e não remove/substitui arquivos de textura. Para reduzir qualidade gráfica, use o menu oficial do Roblox: Esc → Settings → Graphics Mode: Manual → Graphics Quality: 1.

Nenhuma ferramenta de terceiros pode garantir risco zero de moderação. O projeto evita modificações no cliente Roblox.

## Licença

MIT.
