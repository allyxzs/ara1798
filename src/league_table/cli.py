"""CLI: demo | table <file.json> | grafico [out.svg] | serve | --version."""
import json
import sys

from . import __version__
from .core import analyze, chart_svg, demo_data
from .server import PORT, serve

TXT = {
    "en": {"demo": "demo, reference", "matches": "matches", "goals": "goals",
           "leader": "leader", "per": "match", "zone_title": "title", "zone_continental": "continental",
           "zone_mid": "mid-table", "zone_relegation": "relegation"},
    "pt": {"demo": "demo, referência", "matches": "jogos", "goals": "gols",
           "leader": "líder", "per": "jogo", "zone_title": "título", "zone_continental": "continental",
           "zone_mid": "meio de tabela", "zone_relegation": "rebaixamento"},
    "es": {"demo": "demo, referencia", "matches": "partidos", "goals": "goles",
           "leader": "líder", "per": "partido", "zone_title": "título", "zone_continental": "continental",
           "zone_mid": "media tabla", "zone_relegation": "descenso"},
}


def print_table(report, lang="en"):
    t = TXT.get(lang, TXT["en"])
    print(f"ARA 1798 — League Table Calculator ({t['demo']} {report['date']})")
    print(f"{report['title']} · {report['matches_played']} {t['matches']} · "
          f"{report['goals']} {t['goals']} ({report['goals_per_match']}/{t['per']}) · "
          f"{t['leader']}: {report['leader']}")
    print(f"{'#':>2} {'team':<16} {'P':>2} {'W':>2} {'D':>2} {'L':>2} "
          f"{'GF':>3} {'GA':>3} {'GD':>4} {'pts':>4}  form   zone")
    for r in report["table"]:
        print(f"{r['position']:>2} {r['team']:<16} {r['played']:>2} {r['won']:>2} "
              f"{r['drawn']:>2} {r['lost']:>2} {r['gf']:>3} {r['ga']:>3} {r['gd']:>+4} "
              f"{r['points']:>4}  {''.join(r['form']):<6} {t['zone_' + r['zone']]}")


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    lang = "en"
    if "--lang" in args:
        i = args.index("--lang")
        lang = args[i + 1] if i + 1 < len(args) else "en"
        args = args[:i] + args[i + 2:]
    if lang not in TXT:
        print("error: --lang must be en|pt|es", file=sys.stderr)
        return 2
    if not args or args[0] in ("help", "--help", "-h"):
        print("ARA 1798 — League Table Calculator " + __version__)
        print("usage: ara1798 demo [--lang en|pt|es] | table <file.json> [--lang ..] | "
              f"grafico [out.svg] | serve | --version   (serve: http://127.0.0.1:{PORT})")
        return 0
    cmd = args[0]
    try:
        if cmd in ("--version", "version"):
            print("ara1798 " + __version__)
        elif cmd == "demo":
            print_table(analyze(demo_data()), lang)
        elif cmd == "table":
            if len(args) < 2:
                print("error: table needs a JSON file (see exemplo/liga.json)", file=sys.stderr)
                return 2
            with open(args[1], encoding="utf-8") as fh:
                print_table(analyze(json.load(fh)), lang)
        elif cmd == "grafico":
            out = args[1] if len(args) > 1 else "assets/grafico.svg"
            with open(out, "w", encoding="utf-8") as fh:
                fh.write(chart_svg(analyze(demo_data())))
            print("wrote", out)
        elif cmd == "serve":
            serve()
        else:
            print(f"error: unknown command {cmd}", file=sys.stderr)
            return 2
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print("error:", exc, file=sys.stderr)
        return 1
    return 0
