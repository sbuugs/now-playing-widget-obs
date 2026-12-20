<div align="center">

# Now Playing Widget (OBS Studio)

**Português** | [English](README.en.md)

[![Release](https://img.shields.io/github/v/release/sbuugs/now-playing-widget-OBS?label=release&style=flat-square&color=1DB954)](https://github.com/sbuugs/now-playing-widget-OBS/releases/latest)
![Windows 10 e 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=flat-square)
![100% local e privado](https://img.shields.io/badge/100%25-local%20%26%20privado-333333?style=flat-square)
![Idiomas PT e EN](https://img.shields.io/badge/idiomas-PT%20%7C%20EN-555555?style=flat-square)
![Licença MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/W7W118DZER)

Widget local em estilo cápsula para **OBS Studio** que exibe em tempo real a música tocando no **Spotify** (inclusive conta gratuita), **YouTube**, **YouTube Music** e outros players lendo os controles globais de mídia do Windows (SMTC) — sem precisar de API, *Client ID* ou assinatura Premium.

[![Baixar última versão](https://img.shields.io/badge/DOWNLOAD-NowPlayingWidget.exe-1DB954?style=for-the-badge&logo=github&logoColor=white)](https://github.com/sbuugs/now-playing-widget-OBS/releases/latest)

<p align="center">
  <img src="assets/gif widget.gif" alt="Now Playing em ação" width="460">
</p>

<p align="center">
  <img src="assets/widget config.png" alt="Painel de configuração do widget" width="680">
</p>

</div>

## Privacidade e execução local

Este programa roda **100% localmente no seu computador** (apenas em `127.0.0.1`), lendo somente os metadados de mídia já expostos pelo próprio Windows (SMTC). Ele **não** exige login em nenhuma conta, **não** pede chaves de API, **não** envia dados para servidores externos e **não** faz coleta de telemetria.

## Recursos

- **Visual em cápsula transparente:** fundo invisível para sobrepor à live, tags internas `MÚSICA` / `ARTISTA` (ou `SONG` / `ARTIST` em inglês), capa arredondada, barra de progresso fluida, duração atual/total (com indicador `LIVE`) e rolagem suave opcional para títulos longos.
- **Idioma bilíngue (PT / EN):** troque entre Português e Inglês direto no painel (`/config`), no menu da bandeja do Windows ou via parâmetro na URL do OBS (`?lang=en` / `?lang=pt`).
- **Fontes suportadas:** *Auto (Spotify + YouTube)*, *Apenas Spotify (app desktop)*, *Apenas YouTube / Navegador* e *Qualquer player do Windows*, com prioridade configurável se ambos tocarem ao mesmo tempo.
- **Limpeza de títulos do YouTube:** remove automaticamente sufixos como `- Topic`, `- YouTube` e `- YouTube Music`.
- **Painel e diagnóstico:** prévia transparente em tempo real em `http://127.0.0.1:8765/config`, lista de sessões detectadas no Windows, cor da barra (*Branco*, *Dinâmica verde/vermelho*, *Verde* ou *Vermelho*), selo opcional da fonte na capa, opção de ocultar quando pausado e largura máxima ajustável (280 a 900 px).
- **Execução discreta na bandeja:** roda sem janela de console, com menu rápido perto do relógio e configurações salvas automaticamente em `config.json`.

## Como usar

1. Baixe o **`NowPlayingWidget.exe`** pelo botão **Download** acima (ou na aba **[Releases](https://github.com/sbuugs/now-playing-widget-OBS/releases/latest)**). Se preferir gerar o executável localmente, dê dois cliques em `gerar_exe.bat` (com o Python 3 instalado e *"Add Python to PATH"* marcado). Para testar sem compilar, use `rodar_direto.bat`.
2. Abra o `NowPlayingWidget.exe`. Na primeira execução, o painel de configuração abre automaticamente em `http://127.0.0.1:8765/config`.
3. No **OBS Studio**, adicione uma fonte **Navegador (Browser Source)**:
   - **URL:** `http://127.0.0.1:8765/`
   - **Largura:** `440`
   - **Altura:** `120`

*(Opcional)* Para iniciar junto com o Windows, pressione `Win + R`, digite `shell:startup` e coloque um atalho do `NowPlayingWidget.exe` nessa pasta.

## Parâmetros opcionais de URL (OBS) e API local

Você pode sobrescrever configurações direto na URL do OBS para criar variações visuais sem alterar o painel:

```text
[http://127.0.0.1:8765/?lang=en&accent=dynamic&source=1&hide=1&scroll=1&width=440](http://127.0.0.1:8765/?lang=en&accent=dynamic&source=1&hide=1&scroll=1&width=440)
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
- **Spotify pelo navegador (`open.spotify.com`):** mantenha o modo *Auto* ou *Apenas YouTube / Navegador*.

## Solução de problemas

### O Windows exibiu um aviso do SmartScreen ("O Windows protegeu o computador")
Por ser um executável independente empacotado com PyInstaller e sem certificado digital pago, o Windows Defender SmartScreen pode exibir um alerta ao abrir o `NowPlayingWidget.exe` pela primeira vez.
- Se você baixou diretamente pela aba **Releases** deste repositório, clique em **Mais informações** e depois em **Executar assim mesmo**.
- Se preferir não executar o `.exe` pronto, todo o código-fonte está aberto aqui: basta rodar direto pelo Python com `rodar_direto.bat` ou compilar você mesmo com `gerar_exe.bat`.

### Conflito de porta (porta `8765` já em uso)
Se outro programa no seu PC já estiver usando a porta `8765`, troque para outra porta livre (qualquer número entre `1024` e `65535`, como `8766` ou `8899`):
1. Feche o programa pelo ícone na bandeja do Windows (**Sair**).
2. Abra o arquivo `config.json` (gerado na mesma pasta do `NowPlayingWidget.exe`) em um editor de texto como o Bloco de Notas.
3. Altere **apenas** o valor do campo `"port"` (mantendo as demais opções do arquivo):
   ```json
   "port": 8766
   ```
4. Salve o arquivo e abra o `NowPlayingWidget.exe` novamente.
5. Atualize a URL no navegador e na Fonte de Navegador do OBS para a nova porta (ex.: `http://127.0.0.1:8766/` e `http://127.0.0.1:8766/config`).

## Requisitos

- Windows 10 ou 11 (leitura via API nativa de mídia do Windows / SMTC).
- Apenas para gerar o `.exe` ou rodar via script: Python 3 + dependências de `requirements.txt`.

## Transparência — Uso de IA

Este projeto foi desenvolvido com o auxílio de **Inteligência Artificial (IA)** na concepção da arquitetura, geração do código-fonte (Python, HTML, CSS e JavaScript), montagem da interface do widget e do painel, criação dos scripts auxiliares (`.bat`) e redação da documentação. A direção visual, os requisitos e os testes de uso foram conduzidos durante o processo para atender ao formato desejado para lives.

## Licença

Distribuído sob a licença **MIT**. Consulte o arquivo `LICENSE` para mais detalhes.
