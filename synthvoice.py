"""SynthVoice Shell • offline intent launcher for Unix."""
import os
import re
import shlex
import subprocess as sp
import sys
import tempfile
import unicodedata
from pathlib import Path

EXAMPLES = {
    "1": "quem mais contribuiu no git",
    "2": "contar erros nos logs",
    "3": "containers ativos",
    "4": "últimos 5 commits",
    "5": "buscar TODO",
}


def clean(s):
    return "".join(c if c.isprintable() else " " for c in s)


def plan(raw):
    raw = raw.strip().rstrip(".?!")
    if not raw.isprintable() or len(raw) > 160:
        raise ValueError("Use uma frase curta em uma linha.")
    raw = EXAMPLES.get(raw, raw)
    q = "".join(c for c in unicodedata.normalize("NFD", raw.lower())
                if not unicodedata.combining(c))
    q = re.sub(r"^(?:por favor |me |mostre |mostrar |liste |listar |show |list )+", "", q)
    if re.fullmatch(r"(?:quem mais contribuiu|autores|contribuidores|top authors)(?: no git)?", q):
        return "Commits por autor", [
            ["git", "--no-pager", "log", "--format=%an"],
            ["sort"], ["uniq", "-c"], ["sort", "-nr"], ["head", "-n", "10"]]
    if q in ("git", "resumo git"):
        raise ValueError("Git • escolha 1 para autores, 4 para commits ou digite status.")
    if q in ("status", "git status", "status do git", "mudancas", "arquivos alterados"):
        return "Alterações locais", [["git", "--no-optional-locks", "-c",
                                      "core.fsmonitor=false", "status", "-sb"]]
    m = re.fullmatch(r"(?:(?:os )?(?:ultimos|last|recentes) )?([1-9][0-9]? )?commits(?: recentes)?", q)
    if m:
        return "Histórico recente", [["git", "--no-pager", "log", "--oneline",
                                       "-n", (m[1] or "10").strip()]]
    if q in ("containers ativos", "docker ps", "running containers", "containers rodando"):
        return "Containers em execução", [["docker", "--host", "unix:///var/run/docker.sock", "ps", "--format",
                                            "table {{.Names}}   {{.Status}}   {{.Ports}}"]]
    if q in ("contar erros nos logs", "quantos erros nos logs", "count errors in logs", "erros por arquivo"):
        return "Linhas com erro por arquivo", [
            ["find", ".", "-type", "f", "-name", "*.log", "-exec", "grep",
             "-iHcE", "error|erro|fatal", "{}", "+"],
            ["awk", "-F:", '$NF > 0 {n=$NF; sub(/:[0-9]+$/, ""); print n, $0}'], ["sort", "-nr"]]
    m = re.fullmatch(r"(?:buscar|busque|procurar|encontre|find|search) (.+)", raw, re.I)
    if m:
        return "Texto literal nos arquivos", [
            ["find", ".", "-name", ".git", "-prune", "-o", "-type", "f",
             "-exec", "grep", "-inHF", "-e", m[1], "{}", "+"]]
    raise ValueError("Não entendi. Use 1–5 ou tente ‘status do git’.")


def preview(stages):
    return " | ".join(shlex.join(args) for args in stages)


def run(stages):
    # Only called with plans built from fixed templates. No shell evaluation.
    previous = None
    with tempfile.TemporaryDirectory() as folder:
        try:
            for i, args in enumerate(stages):
                path = Path(folder) / str(i)
                with path.open("wb") as out:
                    proc = sp.run(args, stdin=previous or sp.DEVNULL, stdout=out,
                                  stderr=sp.PIPE, timeout=15)
                if previous:
                    previous.close()
                # grep returns 1 for no matches, propagated by GNU find.
                if proc.returncode and not (args[0] == "find" and
                                            proc.returncode == 1 and not proc.stderr):
                    raise ValueError(clean(proc.stderr.decode(errors="replace"))[:300]
                                     or f"{args[0]} falhou ({proc.returncode})")
                previous = path.open("rb")
            data = previous.read(8193)
            lines = data[:8192].decode(errors="replace").splitlines()
            result = [clean(line)[:200] for line in lines[:30]]
            if len(data) > 8192 or len(lines) > 30:
                result.append("… saída parcial")
            return result or ["Nenhum resultado."]
        finally:
            if previous:
                previous.close()


def listen():
    model = os.environ.get("SYNTH_MODEL", "")
    if not Path(model).is_file():
        raise ValueError("Defina SYNTH_MODEL com o caminho do modelo Whisper.")
    with tempfile.TemporaryDirectory() as folder:
        wav = str(Path(folder) / "voice.wav")
        print("  ●  Fale agora · 5 segundos", flush=True)
        sp.run(["rec", "-q", "-r", "16000", "-c", "1", "-b", "16", wav,
                "trim", "0", "5"], check=True, timeout=12)
        print("  ◌  Transcrevendo localmente…", flush=True)
        p = sp.run(["whisper-cli", "-m", model, "-f", wav, "-l", "auto", "-nt"],
                   capture_output=True, text=True, check=True, timeout=90)
        return clean(p.stdout).strip()


def ink(color, s):
    return f"\033[38;5;{color}m{s}\033[0m"


def screen(query="", title="", stages=None, result=None):
    print("\033[2J\033[H", end="")
    print(ink(80, "  ▂▅█▃▆▁  SYNTHVOICE") + ink(147, " / shell") +
          ink(80, "                         ●  LOCAL"))
    print(ink(103, "  " + "─" * 60))
    print(ink(146, "  dir  ") + clean(str(Path.cwd())) + "\n")
    if not query:
        print("  O que você quer descobrir?\n")
        for k, example in EXAMPLES.items():
            print(ink(80, "   " + k + "   ") + example)
        print(ink(146, "\n  /v  gravar voz      /q  sair      ou escreva uma intenção\n"))
        return
    print(ink(147, "  › ") + query + "\n")
    print(ink(80, "  " + title) + ink(103, f"    {len(stages):02} etapas"))
    for i, args in enumerate(stages):
        print(ink(147, "  ╰─ " if i == len(stages)-1 else "  ├─ ") + shlex.join(args))
    if result is None:
        print(ink(222, "\n  ◇  PRÉVIA   ·   nenhuma etapa executada\n"))
    else:
        print(ink(80, "\n  ✓  RESULTADO\n"))
        for line in result:
            print("     " + line)


def main():
    while True:
        try:
            screen()
            query = input("  › ").strip()
            if query == "/q":
                break
            if query == "/v":
                query = listen()
            if not query:
                continue
            query = EXAMPLES.get(query, query)
            title, stages = plan(query)
            screen(query, title, stages)
            if input("  Digite rodar para executar · Enter cancela  › ").strip() != "rodar":
                continue
            screen(query, title, stages, run(stages))
        except (OSError, ValueError, sp.SubprocessError) as exc:
            print(ink(215, "  ! " + clean(str(exc))))
        input("\n  Enter para voltar ")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
