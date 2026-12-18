"""Core of ARA 1798 — League Table Calculator.

Standings with the full tiebreaker chain (points, wins, goal difference,
goals for, head-to-head mini-league among the tied teams, then name),
form (last five), home/away splits, zones (title / continental /
relegation), attack and defence ranks, and title/relegation mathematics
from the remaining fixtures. Pure functions, standard library only.
"""

DEMO_DATE = "2026-12-18"


def _validate(data):
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")
    teams = data.get("teams")
    if not isinstance(teams, list) or not 2 <= len(teams) <= 40:
        raise ValueError("teams must list between 2 and 40 names")
    if len(set(teams)) != len(teams) or not all(isinstance(t, str) and t for t in teams):
        raise ValueError("team names must be unique non-empty strings")
    pw = data.get("points_win", 3)
    pd = data.get("points_draw", 1)
    if not (isinstance(pw, int) and 1 <= pw <= 10):
        raise ValueError("points_win must be an integer 1..10")
    if not (isinstance(pd, int) and 0 <= pd < pw):
        raise ValueError("points_draw must be an integer smaller than points_win")
    zones = data.get("zones") or {}
    for key in ("title", "continental", "relegation"):
        v = zones.get(key, 0)
        if not (isinstance(v, int) and 0 <= v <= len(teams)):
            raise ValueError(f"zones.{key} must be an integer 0..{len(teams)}")
    if zones.get("title", 0) + zones.get("continental", 0) + zones.get("relegation", 0) > len(teams):
        raise ValueError("zones overlap: title + continental + relegation exceeds the league")
    known = set(teams)
    for i, m in enumerate(data.get("matches") or []):
        if m.get("home") not in known or m.get("away") not in known:
            raise ValueError(f"match {i}: home/away must be teams in the league")
        if m["home"] == m["away"]:
            raise ValueError(f"match {i}: a team cannot play itself")
        for key in ("home_goals", "away_goals"):
            if not (isinstance(m.get(key), int) and 0 <= m[key] <= 30):
                raise ValueError(f"match {i}: {key} must be an integer 0..30")
    for i, m in enumerate(data.get("remaining") or []):
        if m.get("home") not in known or m.get("away") not in known or m["home"] == m["away"]:
            raise ValueError(f"remaining fixture {i}: home/away must be different league teams")
    return teams, pw, pd, zones


def _blank(name):
    return {"team": name, "played": 0, "won": 0, "drawn": 0, "lost": 0,
            "gf": 0, "ga": 0, "gd": 0, "points": 0, "form": [],
            "home": {"played": 0, "won": 0, "drawn": 0, "lost": 0, "gf": 0, "ga": 0, "points": 0},
            "away": {"played": 0, "won": 0, "drawn": 0, "lost": 0, "gf": 0, "ga": 0, "points": 0}}


def _apply(row, side, gf, ga, pw, pd):
    row["played"] += 1
    row["gf"] += gf
    row["ga"] += ga
    split = row[side]
    split["played"] += 1
    split["gf"] += gf
    split["ga"] += ga
    if gf > ga:
        row["won"] += 1; split["won"] += 1
        row["points"] += pw; split["points"] += pw
        row["form"].append("W")
    elif gf < ga:
        row["lost"] += 1; split["lost"] += 1
        row["form"].append("L")
    else:
        row["drawn"] += 1; split["drawn"] += 1
        row["points"] += pd; split["points"] += pd
        row["form"].append("D")


def _head_to_head(names, matches, pw, pd):
    """Mini-league points/gd using only matches among the tied teams."""
    stats = {n: [0, 0, 0] for n in names}  # points, gd, gf
    tied = set(names)
    for m in matches:
        if m["home"] in tied and m["away"] in tied:
            hg, ag = m["home_goals"], m["away_goals"]
            h, a = stats[m["home"]], stats[m["away"]]
            h[1] += hg - ag; a[1] += ag - hg
            h[2] += hg; a[2] += ag
            if hg > ag:
                h[0] += pw
            elif hg < ag:
                a[0] += pw
            else:
                h[0] += pd; a[0] += pd
    return stats


def analyze(data):
    teams, pw, pd, zones = _validate(data)
    matches = data.get("matches") or []
    rows = {t: _blank(t) for t in teams}
    for m in matches:
        _apply(rows[m["home"]], "home", m["home_goals"], m["away_goals"], pw, pd)
        _apply(rows[m["away"]], "away", m["away_goals"], m["home_goals"], pw, pd)
    for row in rows.values():
        row["gd"] = row["gf"] - row["ga"]
        row["form"] = row["form"][-5:]

    def primary(r):
        return (-r["points"], -r["won"], -r["gd"], -r["gf"])

    ordered = sorted(rows.values(), key=lambda r: (primary(r), r["team"]))
    # Re-sort each fully tied group by the head-to-head mini-league.
    result, i = [], 0
    while i < len(ordered):
        j = i
        while j + 1 < len(ordered) and primary(ordered[j + 1]) == primary(ordered[i]):
            j += 1
        group = ordered[i:j + 1]
        if len(group) > 1:
            h2h = _head_to_head([r["team"] for r in group], matches, pw, pd)
            group = sorted(group, key=lambda r: (-h2h[r["team"]][0], -h2h[r["team"]][1],
                                                 -h2h[r["team"]][2], r["team"]))
            for r in group:
                r["h2h_points"] = h2h[r["team"]][0]
        result.extend(group)
        i = j + 1

    remaining = data.get("remaining") or []
    left = {t: 0 for t in teams}
    for m in remaining:
        left[m["home"]] += 1
        left[m["away"]] += 1
    n = len(teams)
    title_n = zones.get("title", 1)
    cont_n = zones.get("continental", 0)
    rel_n = zones.get("relegation", 0)
    leader_points = result[0]["points"] if result else 0
    safety_points = result[n - rel_n - 1]["points"] if 0 < rel_n < n else None
    attack = sorted(result, key=lambda r: (-r["gf"], r["team"]))
    defence = sorted(result, key=lambda r: (r["ga"], r["team"]))
    attack_rank = {r["team"]: i + 1 for i, r in enumerate(attack)}
    defence_rank = {r["team"]: i + 1 for i, r in enumerate(defence)}

    table = []
    for pos, r in enumerate(result, start=1):
        if pos <= title_n:
            zone = "title"
        elif pos <= title_n + cont_n:
            zone = "continental"
        elif rel_n and pos > n - rel_n:
            zone = "relegation"
        else:
            zone = "mid"
        max_points = r["points"] + left[r["team"]] * pw
        table.append({
            **r, "position": pos, "zone": zone,
            "attack_rank": attack_rank[r["team"]],
            "defence_rank": defence_rank[r["team"]],
            "remaining": left[r["team"]],
            "max_points": max_points,
            "can_finish_first": max_points >= leader_points,
            "mathematically_relegated": bool(
                safety_points is not None and pos > n - rel_n and max_points < safety_points),
            "safe_from_relegation": bool(
                rel_n == 0 or (safety_points is not None and r["points"] > safety_points
                               and pos <= n - rel_n)),
        })
    goals = sum(m["home_goals"] + m["away_goals"] for m in matches)
    return {
        "title": data.get("title") or "League",
        "date": DEMO_DATE,
        "points_win": pw, "points_draw": pd,
        "zones": {"title": title_n, "continental": cont_n, "relegation": rel_n},
        "matches_played": len(matches),
        "goals": goals,
        "goals_per_match": round(goals / len(matches), 2) if matches else 0.0,
        "leader": table[0]["team"] if table else None,
        "table": table,
        "input": data,
    }


def demo_data():
    return {
        "title": "Liga Fictícia 2026",
        "teams": ["Verde FC", "Azul EC", "Coral SC", "Âmbar AC",
                  "Violeta RC", "Cinza UD", "Rosa Atlético", "Turquesa FC"],
        "points_win": 3, "points_draw": 1,
        "zones": {"title": 1, "continental": 2, "relegation": 2},
        "matches": [
            {"home": "Verde FC", "away": "Turquesa FC", "home_goals": 3, "away_goals": 0},
            {"home": "Azul EC", "away": "Rosa Atlético", "home_goals": 2, "away_goals": 1},
            {"home": "Coral SC", "away": "Cinza UD", "home_goals": 1, "away_goals": 1},
            {"home": "Âmbar AC", "away": "Violeta RC", "home_goals": 0, "away_goals": 2},
            {"home": "Verde FC", "away": "Azul EC", "home_goals": 2, "away_goals": 2},
            {"home": "Coral SC", "away": "Âmbar AC", "home_goals": 2, "away_goals": 0},
            {"home": "Violeta RC", "away": "Cinza UD", "home_goals": 1, "away_goals": 0},
            {"home": "Rosa Atlético", "away": "Turquesa FC", "home_goals": 0, "away_goals": 1},
            {"home": "Coral SC", "away": "Verde FC", "home_goals": 1, "away_goals": 2},
            {"home": "Azul EC", "away": "Violeta RC", "home_goals": 1, "away_goals": 0},
            {"home": "Âmbar AC", "away": "Cinza UD", "home_goals": 2, "away_goals": 2},
            {"home": "Turquesa FC", "away": "Rosa Atlético", "home_goals": 2, "away_goals": 0},
            {"home": "Verde FC", "away": "Violeta RC", "home_goals": 1, "away_goals": 1},
            {"home": "Azul EC", "away": "Coral SC", "home_goals": 0, "away_goals": 1},
        ],
        "remaining": [
            {"home": "Cinza UD", "away": "Verde FC"},
            {"home": "Rosa Atlético", "away": "Âmbar AC"},
            {"home": "Turquesa FC", "away": "Azul EC"},
            {"home": "Violeta RC", "away": "Coral SC"},
        ],
    }


ZONE_COLORS = {"title": "#facc15", "continental": "#22d3ee",
               "mid": "#64748b", "relegation": "#f87171"}


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def chart_svg(report):
    """Deterministic SVG: points bars coloured by zone."""
    table = report["table"]
    w, pad, top, row_h = 960, 56, 120, 44
    h = top + len(table) * row_h + 60
    max_pts = max([r["max_points"] for r in table] + [10])
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<rect width="{w}" height="{h}" fill="#06121a"/>',
           f'<text x="{pad}" y="44" fill="#eaf7fb" font-family="sans-serif" font-size="24" font-weight="bold">ARA 1798 — League Table Calculator</text>',
           f'<text x="{pad}" y="72" fill="#9fc3d1" font-family="sans-serif" font-size="15">'
           f'{_esc(report["title"])} · {report["matches_played"]} matches · '
           f'{report["goals"]} goals ({report["goals_per_match"]}/match) · leader: {_esc(report["leader"])}</text>']
    bar_x, bar_w = 330, 470
    for i, r in enumerate(table):
        y = top + i * row_h
        color = ZONE_COLORS[r["zone"]]
        out.append(f'<text x="{pad}" y="{y + 22}" fill="{color}" font-family="sans-serif" '
                   f'font-size="16" font-weight="bold">{r["position"]}</text>')
        out.append(f'<text x="{pad + 34}" y="{y + 22}" fill="#eaf7fb" font-family="sans-serif" '
                   f'font-size="16">{_esc(r["team"])}</text>')
        out.append(f'<rect x="{bar_x}" y="{y + 4}" width="{bar_w}" height="20" rx="10" fill="#122a38"/>')
        out.append(f'<rect x="{bar_x}" y="{y + 4}" width="{bar_w * r["max_points"] / max_pts:.1f}" '
                   f'height="20" rx="10" fill="{color}" opacity="0.35"/>')
        out.append(f'<rect x="{bar_x}" y="{y + 4}" width="{bar_w * r["points"] / max_pts:.1f}" '
                   f'height="20" rx="10" fill="{color}"/>')
        out.append(f'<text x="{bar_x + bar_w + 16}" y="{y + 22}" fill="#eaf7fb" '
                   f'font-family="sans-serif" font-size="16" font-weight="bold">{r["points"]} pts</text>')
        out.append(f'<text x="{bar_x + bar_w + 92}" y="{y + 22}" fill="#9fc3d1" '
                   f'font-family="sans-serif" font-size="13">GD {r["gd"]:+d} · {"".join(r["form"])}</text>')
    out.append(f'<text x="{pad}" y="{h - 22}" fill="#9fc3d1" font-family="sans-serif" font-size="13">'
               f'solid = points banked · faded = still reachable · zones: title / continental / relegation</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"
