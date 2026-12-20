# Now Playing Cápsula (OBS Studio)

**Português** | [English](README.en.md)

Widget local em estilo cápsula para **OBS Studio** que exibe em tempo real a música tocando no **Spotify** (inclusive conta gratuita), **YouTube**, **YouTube Music** e outros players lendo os controles globais de mídia do Windows (SMTC) — sem precisar de API, *Client ID* ou assinatura Premium.

<p align="center">
  <img src="assets/gif widget.gif" alt="Now Playing em ação no OBS" width="460">
</p>

<p align="center">
  <img src="assets/widget config.png" alt="Painel de configuração e prévia transparente" width="680">
</p>

## Recursos

- **Visual em cápsula transparente:** fundo invisível para sobrepor à live, tags internas `MÚSICA` / `ARTISTA` (ou `SONG` / `ARTIST` em inglês), capa arredondada, barra de progresso fluida, duração atual/total (com indicador `LIVE`) e rolagem suave opcional para títulos longos.
- **Idioma bilíngue (PT / EN):** troque entre Português e Inglês direto no painel (`/config`), no menu da bandeja do Windows ou via parâmetro na URL do OBS (`?lang=en` / `?lang=pt`).
- **Fontes suportadas:** *Auto (Spotify + YouTube)*, *Apenas Spotify (app desktop)*, *Apenas YouTube / Navegador* e *Qualquer player do Windows*, com prioridade configurável se ambos tocarem ao mesmo tempo.
- **Limpeza de títulos do YouTube:** remove automaticamente sufixos como `- Topic`, `- YouTube` e `- YouTube Music`.
- **Painel e diagnóstico:** prévia transparente em tempo real em `http://127.0.0.1:8765/config`, lista de sessões detectadas no Windows, cor da barra (*Branco*, *Dinâmica verde/vermelho*, *Verde* ou *Vermelho*), selo opcional da fonte na capa, opção de ocultar quando pausado e largura máxima ajustável (280 a 900 px).
- **Execução discreta na bandeja:** roda sem janela de console, com menu rápido perto do relógio e configurações salvas automaticamente em `config.json`.

## Como usar

1. Baixe o **`NowPlayingCapsula.exe`** na aba **Releases** (ou gere o executável localmente dando dois cliques em `gerar_exe.bat`, com o Python 3 instalado e *"Add Python to PATH"* marcado). Para testar sem compilar, use `rodar_direto.bat`.
2. Abra o `NowPlayingCapsula.exe`. Na primeira execução, o painel de configuração abre automaticamente em `http://127.0.0.1:8765/config`.
3. No **OBS Studio**, adicione uma fonte **Navegador (Browser Source)**:
   - **URL:** `http://127.0.0.1:8765/`
   - **Largura:** `440`
   - **Altura:** `120`

*(Opcional)* Para iniciar junto com o Windows, pressione `Win + R`, digite `shell:startup` e coloque um atalho do `NowPlayingCapsula.exe` nessa pasta.

## Parâmetros opcionais de URL (OBS) e API local

Você pode sobrescrever configurações direto na URL do OBS para criar variações visuais sem alterar o painel:

```text
http://127.0.0.1:8765/?lang=en&accent=dynamic&source=1&hide=1&scroll=1&width=440
```

| Parâmetro | Valores aceitos | Efeito |
| :--- | :--- | :--- |
| `lang` | `pt`, `en` | Força o idioma do widget |
| `accent` | `white`, `dynamic`, `spotify`, `youtube` | Cor da barra de progresso |
| `source` | `0`, `1` | Exibe ou oculta o selo da fonte na capa |
| `hide` | `0`, `1` | Oculta o widget quando pausado/parado |
| `scroll` | `0`, `1` | Ativa ou desativa a rolagem de títulos longos |
| `width` | `280` a `900` | Largura máxima do widget em pixels |

- **Endpoint JSON local:** `http://127.0.0.1:8765/api/now-playing`
- **Alterar porta padrão (`8765`):** edite o campo `"port"` no arquivo `config.json` (gerado ao lado do `.exe`).
- **Spotify pelo navegador (`open.spotify.com`):** mantenha o modo *Auto* ou *Apenas YouTube / Navegador*.

## Requisitos

- Windows 10 ou 11 (leitura via API nativa de mídia do Windows / SMTC).
- Apenas para gerar o `.exe` ou rodar via script: Python 3 + dependências de `requirements.txt`.

## Transparência — Uso de IA

Este projeto foi desenvolvido com o auxílio de **Inteligência Artificial (IA)** na concepção da arquitetura, geração do código-fonte (Python, HTML, CSS e JavaScript), montagem da interface do widget e do painel, criação dos scripts auxiliares (`.bat`) e redação da documentação. A direção visual, os requisitos e os testes de uso foram conduzidos durante o processo para atender ao formato desejado para lives.

## Licença

Distribuído sob a licença **MIT**. Consulte o arquivo `LICENSE` para mais detalhes.
