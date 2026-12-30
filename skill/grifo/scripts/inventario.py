#!/usr/bin/env python3
"""Inventário de um repositório ou pasta de código, para começar a explorar pelo que importa.

    python3 inventario.py <pasta> [--max 40]

Imprime em Markdown: linguagens, dependências e scripts, pontos de entrada, rotas,
infraestrutura, banco de dados, contratos de API, testes, documentação, variáveis de
ambiente e o histórico do git. Só lê arquivos; não executa nada do repositório.
Valores de variáveis de ambiente e segredos nunca são impressos, só os nomes.
"""
import argparse, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

PULAR = {".git", "node_modules", "vendor", "dist", "build", "out", "target", ".venv", "venv", "env", "__pycache__", ".next", ".nuxt",
         ".cache", "coverage", ".idea", ".vscode", ".terraform", "bower_components", ".gradle", ".mypy_cache", ".pytest_cache", "site-packages"}
LING = {".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript", ".jsx": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript",
        ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".rb": "Ruby", ".php": "PHP", ".cs": "C#", ".cpp": "C++", ".cc": "C++", ".c": "C",
        ".h": "C/C++", ".swift": "Swift", ".scala": "Scala", ".ex": "Elixir", ".exs": "Elixir", ".dart": "Dart", ".vue": "Vue", ".svelte": "Svelte",
        ".sql": "SQL", ".tf": "Terraform", ".sh": "Shell", ".lua": "Lua", ".r": "R", ".jl": "Julia", ".clj": "Clojure", ".hs": "Haskell"}
MANIFESTOS = ["package.json", "pyproject.toml", "requirements.txt", "Pipfile", "setup.py", "go.mod", "Cargo.toml", "pom.xml", "build.gradle",
              "build.gradle.kts", "Gemfile", "composer.json", "mix.exs", "pubspec.yaml", "*.csproj", "deno.json"]
ENTRADAS = [(r"if __name__ == ['\"]__main__['\"]", "main Python"), (r"\bfunc main\(\)", "main Go"), (r"\bfn main\(\)", "main Rust"),
            (r"public static void main\(", "main Java"), (r"@SpringBootApplication", "Spring Boot"), (r"\bFastAPI\(", "FastAPI"),
            (r"\bFlask\(__name__", "Flask"), (r"express\(\)", "Express"), (r"\bcreateServer\(", "servidor HTTP Node"), (r"NestFactory\.create", "NestJS"),
            (r"\bnew Hono\(|\bFastify\(|fastify\(\)", "Hono/Fastify"), (r"Rails\.application", "Rails"), (r"\bcreateRoot\(|ReactDOM\.render", "React"),
            (r"\bcreateApp\(", "Vue"), (r"@celery|Celery\(", "Celery"), (r"\bcron\.schedule|@Scheduled|schedule\.every|BullMQ|new Worker\(", "jobs/agendador"),
            (r"\.subscribe\(|consumer\.run|@KafkaListener|basic_consume|@RabbitListener", "consumidor de fila"), (r"app\.listen\(|uvicorn\.run|http\.ListenAndServe", "escuta HTTP")]
ROTAS = [r"@(?:app|router|api|bp|blueprint)\.(get|post|put|patch|delete)\(\s*['\"]([^'\"]+)",
         r"\b(?:app|router|server)\.(get|post|put|patch|delete)\(\s*['\"`]([^'\"`]+)",
         r"@(Get|Post|Put|Patch|Delete)Mapping\(\s*(?:value\s*=\s*)?['\"]([^'\"]+)",
         r"@(Get|Post|Put|Patch|Delete)\(\s*['\"]([^'\"]*)",
         r"\b(?:HandleFunc|Handle)\(\s*\"([^\"]+)",
         r"\.(GET|POST|PUT|PATCH|DELETE)\(\s*\"([^\"]+)"]
SEGREDO = re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key|private[_-]?key)\w*['\"]?\s*[:=]\s*['\"][A-Za-z0-9/+_\-.]{16,}['\"]")


def ler(p, n=200_000):
    try:
        return p.read_text("utf-8", errors="ignore")[:n]
    except OSError:
        return ""


def arquivos(raiz):
    for d, pastas, fs in os.walk(raiz):
        pastas[:] = sorted(x for x in pastas if x not in PULAR and not x.startswith(".") or x in {".github", ".gitlab", ".circleci"})
        for f in sorted(fs):
            yield Path(d) / f


def git(raiz, *args):
    try:
        r = subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def main():
    a = argparse.ArgumentParser()
    a.add_argument("pasta")
    a.add_argument("--max", type=int, default=40, help="itens por seção")
    x = a.parse_args()
    raiz = Path(x.pasta).resolve()
    if not raiz.is_dir():
        sys.exit(f"Não é uma pasta: {raiz}")
    rel = lambda p: str(p.relative_to(raiz))
    M = x.max

    todos = list(arquivos(raiz))
    ling, tam = Counter(), Counter()
    manif, entradas, rotas, infra, dados, contratos, testes, docs, envs, segredos, ci = [], [], [], [], [], [], [], [], [], [], []
    migr = {}
    for p in todos:
        r, nome, ext = rel(p), p.name, p.suffix.lower()
        try:
            t = p.stat().st_size
        except OSError:
            continue
        if ext in LING:
            ling[LING[ext]] += 1
            tam[LING[ext]] += t
        if any(p.match(m) for m in MANIFESTOS):
            manif.append(p)
        baixo = r.lower()
        eteste = ext in LING and (re.search(r"(^|/)(tests?|__tests__|spec|e2e)/", baixo) or re.search(r"(_test\.go|\.test\.[jt]sx?|\.spec\.[jt]sx?)$", baixo) or re.match(r"test_.*\.py$", nome))
        if eteste and nome != "__init__.py":
            testes.append(r)
        if nome.lower().startswith("readme") or re.search(r"(^|/)(docs?|adr|decisions)/.*\.(md|mdx|rst|txt)$", baixo) or nome.lower() in {"architecture.md", "contributing.md", "changelog.md"}:
            docs.append(r)
        if re.search(r"(^|/)\.github/workflows/|\.gitlab-ci\.yml$|(^|/)\.circleci/|Jenkinsfile$|azure-pipelines\.yml$", r):
            ci.append(r)
        if re.match(r"\.env(\..+)?$", nome) or nome in {"env.example", "example.env"}:
            envs.append(p)
        if t > 400_000 or ext in {".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".woff", ".woff2", ".ttf", ".pdf", ".zip", ".lock"}:
            continue
        txt = None
        if re.match(r"(docker-)?compose.*\.ya?ml$|Dockerfile|Procfile$|fly\.toml$|render\.yaml$|vercel\.json$|netlify\.toml$|serverless\.ya?ml$|app\.ya?ml$", nome) or ext == ".tf":
            infra.append(r)
        if ext in {".yaml", ".yml"}:
            txt = ler(p)
            if re.search(r"^kind:\s*(Deployment|Service|StatefulSet|Ingress|CronJob|DaemonSet)", txt, re.M) and r not in infra:
                infra.append(r + " (Kubernetes)")
            if re.search(r"^(openapi|swagger):", txt, re.M):
                contratos.append(r + " (OpenAPI)")
        if ext == ".json" and re.search(r"openapi|swagger", nome, re.I):
            contratos.append(r + " (OpenAPI)")
        if ext in {".proto"}:
            contratos.append(r + " (gRPC)")
        if ext in {".graphql", ".gql"} or nome == "schema.graphql":
            contratos.append(r + " (GraphQL)")
        mig = re.search(r"^(.*?(?:migrations?|alembic/versions|db/migrate))/", r)
        if mig:
            migr[mig.group(1)] = migr.get(mig.group(1), 0) + 1
        elif ext == ".sql" or nome == "schema.prisma":
            dados.append(r)
        if ext in LING and ext not in {".sql", ".tf"}:
            txt = txt or ler(p)
            for pad, rot in ENTRADAS:
                if re.search(pad, txt):
                    entradas.append(f"{r} ({rot})")
                    break
            pre = re.search(r"(?:APIRouter|Blueprint)\([^)]*?(?:url_)?prefix\s*=\s*['\"]([^'\"]+)", txt)
            pre = pre.group(1) if pre else ""
            for pad in ROTAS:
                for m in re.finditer(pad, txt):
                    g = m.groups()
                    caminho = (pre + g[-1]) if g[-1] != "/" or not pre else pre
                    rotas.append(f"{(g[0].upper() if len(g) > 1 else 'ANY'):6} {caminho}  ({r})")
            if not eteste and re.search(r"(?i)(models?\.Model\b|declarative_base\(|@Entity\b|class \w+\([^)]*table=True\)|mongoose\.model\(|new Schema\(\{|@Table\()", txt):
                dados.append(r + " (modelo de dados)")
            if not eteste and SEGREDO.search(txt):
                segredos.append(r)

    out = [f"# Inventário de `{raiz.name}`", "", f"{len(todos)} arquivos (sem dependências instaladas, builds e pastas ocultas)."]

    def secao(titulo, itens, vazio=None):
        out.extend(["", f"## {titulo}"])
        itens = list(dict.fromkeys(itens))
        if not itens:
            out.append(vazio or "Nada encontrado.")
            return
        out.extend(i if i.startswith("  - ") else f"- {i}" for i in itens[:M])
        if len(itens) > M:
            out.append(f"- ... e mais {len(itens) - M}")

    secao("Linguagens (arquivos, tamanho)", [f"{l}: {n} arquivos, {tam[l] // 1024} KB" for l, n in ling.most_common(12)])

    det = []
    for p in manif[:M]:
        t, r = ler(p), rel(p)
        if p.name == "package.json":
            try:
                j = json.loads(t)
            except ValueError:
                det.append(r)
                continue
            deps = list((j.get("dependencies") or {}).keys())
            dev = list((j.get("devDependencies") or {}).keys())
            scripts = list((j.get("scripts") or {}).items())[:12]
            det.append(f"{r}: **{j.get('name', '')}**" + (f" — {j['description']}" if j.get("description") else ""))
            if deps:
                det.append(f"  - dependências: {', '.join(deps[:30])}" + (" ..." if len(deps) > 30 else ""))
            if dev:
                det.append(f"  - de desenvolvimento: {', '.join(dev[:20])}" + (" ..." if len(dev) > 20 else ""))
            for k, v in scripts:
                det.append(f"  - script `{k}`: `{v[:100]}`")
        elif p.name == "pyproject.toml":
            nome = re.search(r'^name\s*=\s*"([^"]+)"', t, re.M)
            bloco = re.search(r"^dependencies\s*=\s*\[(.*?)^\]", t, re.S | re.M)
            deps = re.findall(r'^\s*"([A-Za-z0-9_.\-]+)', bloco.group(1), re.M) if bloco else []
            det.append(f"{r}: **{nome.group(1) if nome else ''}**" + (f" — dependências: {', '.join(deps[:30])}" if deps else ""))
        elif p.name == "requirements.txt":
            deps = [l.split("==")[0].split(">=")[0].strip() for l in t.splitlines() if l.strip() and not l.startswith(("#", "-"))]
            det.append(f"{r}: {', '.join(deps[:30])}")
        elif p.name == "go.mod":
            mod = re.search(r"^module\s+(\S+)", t, re.M)
            deps = re.findall(r"^\s+([\w.\-/]+)\s+v", t, re.M)
            det.append(f"{r}: **{mod.group(1) if mod else ''}** — {', '.join(deps[:25])}")
        else:
            det.append(r)
    secao("Manifestos e dependências", det, "Nenhum manifesto encontrado.")
    secao("Pontos de entrada", entradas, "Nenhum encontrado pelos padrões comuns. Procure no README ou nos scripts do manifesto.")
    secao("Rotas e endpoints", rotas, "Nenhuma rota encontrada pelos padrões comuns.")
    secao("Infraestrutura e deploy", infra + ci)
    secao("Banco de dados e modelos", dados + [f"{d}/ ({n} migrações)" for d, n in migr.items()])
    secao("Contratos de API", contratos)
    secao("Testes", [f"{len(testes)} arquivos de teste. Exemplos:"] + testes[:8] if testes else [])
    secao("Documentação", docs)
    nomes = []
    for p in envs:
        for l in ler(p).splitlines():
            m = re.match(r"\s*(?:export\s+)?([A-Z][A-Z0-9_]{2,})\s*=", l)
            if m:
                nomes.append(f"{m.group(1)} ({rel(p)})")
    secao("Variáveis de ambiente (só os nomes)", nomes)
    if segredos:
        secao("Atenção: possíveis segredos no código (valores omitidos)", segredos)

    if (raiz / ".git").exists():
        hist = [
            "commits: " + (git(raiz, "rev-list", "--count", "HEAD") or "?"),
            "primeiro: " + (git(raiz, "log", "--reverse", "--format=%ad", "--date=short").split("\n")[0] or "?"),
            "último: " + (git(raiz, "log", "-1", "--format=%ad %s", "--date=short") or "?"),
        ]
        autores = git(raiz, "shortlog", "-sn", "--no-merges", "HEAD").splitlines()[:8]
        if autores:
            hist.append("quem mais contribui: " + "; ".join(re.sub(r"\s+", " ", a.strip()) for a in autores))
        mud = Counter(l for l in git(raiz, "log", "--since=6 months ago", "--name-only", "--format=").splitlines() if l)
        if mud:
            hist.append("mais alterados nos últimos 6 meses: " + ", ".join(f"{f} ({n})" for f, n in mud.most_common(10)))
        rec = git(raiz, "log", "-12", "--format=%ad %s", "--date=short").splitlines()
        hist.extend(f"recente: {l}" for l in rec)
        secao("Histórico do git", hist)
    else:
        secao("Histórico do git", [], "Sem repositório git nesta pasta.")

    out.extend(["", "## Por onde continuar",
                "1. Leia o README e a documentação listada, e confira no código.",
                "2. Abra os pontos de entrada e as rotas: são o que roda.",
                "3. Escolha um ou dois fluxos reais e siga do começo ao fim, até o banco.",
                "4. Leia os testes dos fluxos escolhidos.",
                "5. Use o histórico para entender o que está mudando e por quê."])
    print("\n".join(out))


if __name__ == "__main__":
    main()
