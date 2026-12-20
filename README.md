# Now Playing Cápsula (OBS Studio)

Widget local em estilo cápsula para OBS Studio que exibe a música tocando no **Spotify** (inclusive conta gratuita), **YouTube** ou **YouTube Music** lendo os controles de mídia do Windows (SMTC) — sem precisar de API, Client ID ou Spotify Premium.

## Como usar

1. Baixe o `NowPlayingCapsula.exe` na aba **Releases** (ou gere o executável localmente rodando `gerar_exe.bat` com Python 3 instalado e adicionado ao `PATH`).
2. Abra o `NowPlayingCapsula.exe`. O ícone fica na bandeja do Windows (perto do relógio).
3. Na primeira execução, o painel de configuração abre em `http://127.0.0.1:8765/config`.
4. No **OBS Studio**, adicione uma fonte **Navegador (Browser Source)**:
   - **URL:** `http://127.0.0.1:8765/`
   - **Largura:** `440`
   - **Altura:** `120`

## Recursos

- **Fontes:** Auto (Spotify + YouTube), Apenas Spotify, Apenas YouTube/Navegador ou Qualquer player do Windows.
- **Visual:** fundo transparente, capa arredondada, barra de progresso fluida, duração total (e indicador `LIVE`) e rolagem opcional para títulos longos.
- **Opções extras:** cor da barra (Branco, Dinâmica verde/vermelho, Verde ou Vermelho), ocultar quando pausado e limpeza de sufixos como `- Topic` e `- YouTube`.
- **Parâmetros de URL no OBS:** ex. `http://127.0.0.1:8765/?accent=dynamic&source=1&hide=1`
- **JSON local:** `http://127.0.0.1:8765/api/now-playing`
