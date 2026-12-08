# SupercopaStrap v1.0.0

Launcher e painel de configuração para Roblox, com perfil dedicado ao **Realistic Street Soccer** (Place ID `14315258385`).

## Recursos

- Interface desktop redesenhada com CustomTkinter, tema escuro, roxo neon e ciano.
- Inicialização direta do Realistic Street Soccer.
- Editor de Fast Flags: adicionar, editar, ativar/desativar, pesquisar e importar/exportar JSON.
- Validação de prefixo, tipo e allowlist oficial antes de gravar qualquer Flag.
- Preset Low Graphics baseado somente em nomes presentes na allowlist.
- Gravação de `ClientAppSettings.json` com backup automático.
- Restauração do backup mais recente.
- Monitoramento simples do processo Roblox.
- Ajuste temporário de prioridade do processo e plano de energia do Windows, com restauração.

## Segurança e limitações

Roblox limita as Fast Flags locais às entradas da sua allowlist. O projeto usa a lista publicada no Developer Forum e rejeita Flags fora dela. Roblox pode alterar a lista sem aviso; confira a fonte oficial antes de futuras atualizações:
https://devforum.roblox.com/t/allowlist-for-local-client-configuration-via-fast-flags/3966569

O preset Low Graphics não remove texturas: ele configura somente opções locais permitidas de qualidade/renderização. O efeito depende da versão do cliente e do jogo; não há garantia de aumento de FPS.

O app não injeta DLL, não altera memória do Roblox, não modifica executáveis e não tenta contornar a allowlist. Feche o Roblox antes de aplicar/restaurar o ClientAppSettings.json. Nenhuma ferramenta de terceiros pode garantir risco zero de moderação.

## Executável

Após compilar, o arquivo fica em `dist/SupercopaStrap.exe`.

## Desenvolvimento

Windows 10/11 e Python 3.10+.

```powershell
py -m pip install -r requirements.txt
py supercopastrap.py
```

Para gerar o executável:

```powershell
build.bat
```

## Licença

MIT.
