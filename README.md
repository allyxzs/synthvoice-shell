# SynthVoice Shell

Terminal local para Linux e macOS · Python 3.11+ · Whisper.cpp

Peça **“contar erros nos logs”**, confira os argumentos de cada programa e digite `rodar`. Enter em branco cancela. O microfone só é acionado com `/v`.

![Fluxo de análise de logs](docs/logs.gif)

## Comece pelo teclado

```sh
git clone https://github.com/allyxzs/synthvoice-shell.git
cd synthvoice-shell
python3 -m unittest
python3 synthvoice.py
```

Para explorar outro projeto, entre na pasta dele e execute o script pelo caminho absoluto. A interface usa cores ANSI e caracteres UTF-8. Digite `/q` para sair.

| Atalho | Frase de exemplo | Operação |
| --- | --- | --- |
| 1 | quem mais contribuiu no git | dez autores com mais commits no histórico atual |
| 2 | quantos erros nos logs | conta linhas com erro ou fatal em arquivos .log e ordena por quantidade |
| 3 | containers ativos | consulta o Docker local em /var/run/docker.sock |
| 4 | últimos 5 commits | aceita números de 1 a 99 em algarismos |
| 5 | buscar TODO | busca literal sem diferenciar maiúsculas, exceto em .git |
| — | status do git | mostra branch e alterações |

![Busca por uma palavra](docs/search.gif)

## Voz offline

Instale SoX com o comando `rec` e o [whisper.cpp](https://github.com/ggml-org/whisper.cpp) com `whisper-cli` no PATH. Use um modelo multilíngue local, por exemplo ggml-base.bin. Prepare os binários e o modelo antes de ficar offline. O programa não baixa arquivos.

```sh
export SYNTH_MODEL="$HOME/models/ggml-base.bin"
python3 synthvoice.py
```

Autorize o microfone para o terminal. Digite `/v`, pressione Enter e fale por até cinco segundos. O SoX grava em mono a 16 kHz numa pasta temporária. O Whisper detecta o idioma e devolve texto ao mesmo interpretador usado pelo teclado. A pasta é removida ao terminar. Se a transcrição sair errada, cancele e digite a frase.

## Como funciona

O interpretador normaliza acentos, reconhece sinônimos em português e algumas frases em inglês e extrai termos ou números. Uma solicitação genérica como “git” pede mais detalhes. Esta versão usa regras e não gera comandos livres. Os programas externos necessários dependem da intenção escolhida.

Cada linha da árvore representa uma lista de argumentos. A execução usa subprocessos sem shell e passa a saída de uma etapa para a próxima por arquivos temporários. A tela mostra até 30 linhas, 200 caracteres por linha e 8 KiB no total. Cada etapa tem 15 segundos. Os intermediários podem ocupar espaço em disco. Evite buscas na raiz do sistema e em diretórios com dados sensíveis.

A confirmação não oferece isolamento. Use ferramentas, configurações Git e diretórios confiáveis. A busca inclui arquivos ocultos. O Docker exige acesso ao socket indicado. O programa não precisa de serviços de IA remotos.

## Telas

| Entrada | Conferência | Resultado |
| --- | --- | --- |
| ![Menu](docs/home.png) | ![Plano](docs/preview.png) | ![Saída](docs/result.png) |

Imagens renderizadas da saída ANSI com arquivos de exemplo. Os GIFs ilustram o fluxo pelo teclado. Testes locais em Linux, com gravação e transcrição simuladas nos testes automatizados. Validação com microfone real e macOS pendente.
