# YouTube Downloader via CMD

CLI em Python para Windows 10/11 que baixa vídeos do YouTube em até 1080p ou extrai áudio em MP3. O projeto usa yt-dlp e FFmpeg; não inclui interface gráfica, anúncios nem telemetria.

## Requisitos

- Windows 10 ou 11.
- Python 3.11 ou superior, acessível pelo comando `python` (ou `py`).
- FFmpeg e FFprobe instalados e disponíveis no `PATH`.
- Runtime JavaScript compatível com yt-dlp para suporte completo ao YouTube (Node.js ou Deno).
- Acesso à internet. Vídeos privados, restritos ou protegidos por região podem não estar disponíveis.

## Instalação

1. Instale Python 3.11+ pelo [python.org](https://www.python.org/downloads/windows/) ou pela Microsoft Store. No instalador do python.org, marque **Add Python to PATH**.
2. Instale o FFmpeg. Uma opção é usar `winget install Gyan.FFmpeg` no CMD/PowerShell. Alternativamente, baixe uma compilação confiável, extraia-a e adicione ao `PATH` a pasta `bin` que contém `ffmpeg.exe` e `ffprobe.exe`.
3. Instale Node.js ou Deno para o runtime JavaScript usado pelo yt-dlp. Para Node.js, use a versão atual LTS.
4. Feche e reabra o CMD. Confirme com:

   ```bat
   python --version
   ffmpeg -version
   ffprobe -version
   ```

5. Na pasta do projeto, crie um ambiente virtual e instale as dependências:

   ```bat
   python -m venv .venv
   .venv\Scripts\activate
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

Os pacotes Python instalam yt-dlp e seus componentes EJS, mas não instalam o executável FFmpeg nem o runtime JavaScript. A pasta `Downloads` e as subpastas `Videos` e `MP3` são criadas automaticamente.

## Executar

No CMD, dentro da pasta do projeto, execute o lançador. Ele cria o ambiente virtual e instala as dependências Python na primeira execução, se necessário:

```bat
run.bat
```

Também é possível iniciar com `python main.py`. Se o ambiente `.venv` já existir, o programa o seleciona automaticamente.

O menu permite baixar vídeo até 1080p, extrair MP3 em 128/192/320 kbps, atualizar yt-dlp com pip, abrir a pasta `Downloads` ou sair. O vídeo usa a melhor qualidade disponível sem ultrapassar 1080p e prioriza MP4. Quando o YouTube fornece fluxos separados, yt-dlp/FFmpeg os combina. Arquivos recebem o título do vídeo e seu ID para evitar colisões e não sobrescrever outros downloads.

## Testes

Os testes usam apenas a biblioteca padrão e não acessam o YouTube:

```bat
python -m unittest discover -s tests -v
```

## Problemas comuns

- **yt-dlp não instalado:** execute `run.bat`; ele instala as dependências no ambiente virtual do projeto.
- **FFmpeg ou runtime JavaScript não encontrado:** confira `where ffmpeg`, `where ffprobe` e `node --version` (ou `deno --version`); adicione os executáveis ao `PATH` e reinicie o CMD.
- **Vídeo indisponível, privado ou restrito:** confirme o endereço e se o vídeo é acessível sem autenticação. O programa não contorna controles de acesso.
- **Erro de conexão:** verifique a internet e tente novamente. A opção 3 atualiza yt-dlp, cuja compatibilidade com o YouTube depende de versões recentes.
- **Acesso negado ou pouco espaço:** confira permissões e espaço livre na unidade onde está o projeto.
- **Arquivo existente:** o título e ID do vídeo compõem o nome do arquivo, reduzindo conflitos; yt-dlp está configurado para não sobrescrever saídas existentes.
