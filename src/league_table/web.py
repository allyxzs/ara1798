"""Trilingual standings page (EN default, PT, ES)."""

PAGE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 1798 — League Table Calculator</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;background:radial-gradient(900px 500px at 12% -10%,#0b3547 0,transparent 60%),radial-gradient(800px 480px at 95% 0,#2a1a3d 0,transparent 55%),#06121a;color:#eaf7fb}
.wrap{max-width:1240px;margin:0 auto;padding:26px 20px 40px}
header{display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}
.brand{display:flex;gap:16px;align-items:center;min-width:0}
.logo{width:68px;height:68px;border-radius:18px;background:linear-gradient(145deg,#22d3ee,#0369a1);display:grid;place-items:center;font-weight:800;font-size:20px;color:#04222e;box-shadow:0 10px 30px rgba(34,211,238,.35)}
h1{margin:0;font-size:clamp(24px,4vw,38px);letter-spacing:-.02em}
.slogan{color:#9fc3d1;margin-top:4px}
.langs{display:flex;gap:8px;flex-wrap:wrap}
.langs button{border:1px solid #1e4a5e;background:rgba(255,255,255,.05);color:#d7eef6;border-radius:999px;padding:9px 16px;font-weight:700;cursor:pointer}
.langs button.on{background:#22d3ee;color:#04222e;border-color:#22d3ee}
.pills{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0}
.pill{background:rgba(255,255,255,.06);border:1px solid rgba(34,211,238,.4);border-radius:999px;padding:10px 18px;font-weight:700}
.pill b{color:#22d3ee}
.card{background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(255,255,255,.02));border:1px solid rgba(34,211,238,.28);border-radius:24px;padding:20px;backdrop-filter:blur(8px);margin-bottom:18px;overflow-x:auto}
.card h2{margin:0 0 14px;font-size:13px;letter-spacing:.16em;color:#22d3ee}
table{border-collapse:separate;border-spacing:0 6px;width:100%;min-width:760px}
th{color:#9fc3d1;font-size:12px;letter-spacing:.1em;text-transform:uppercase;text-align:center;padding:4px 8px}
th.team,td.team{text-align:left}
td{background:rgba(0,0,0,.3);text-align:center;padding:11px 8px;font-variant-numeric:tabular-nums}
td:first-child{border-radius:12px 0 0 12px;font-weight:800}
td:last-child{border-radius:0 12px 12px 0}
tr.zone-title td:first-child{box-shadow:inset 5px 0 #facc15}
tr.zone-continental td:first-child{box-shadow:inset 5px 0 #22d3ee}
tr.zone-relegation td:first-child{box-shadow:inset 5px 0 #f87171}
td.pts{font-weight:800;font-size:18px;color:#22d3ee}
.form{display:inline-flex;gap:4px}
.form i{width:22px;height:22px;border-radius:50%;display:grid;place-items:center;font-style:normal;font-size:11px;font-weight:800;color:#06121a}
.form .W{background:#4ade80}.form .D{background:#94a3b8}.form .L{background:#f87171}
.tag{border-radius:999px;padding:3px 11px;font-size:12px;font-weight:800;color:#06121a;white-space:nowrap}
.note{color:#9fc3d1;font-size:12px;display:block;margin-top:3px}
form{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}
label{font-size:13px;color:#9fc3d1;display:grid;gap:5px}
input,select{background:rgba(0,0,0,.35);border:1px solid #1e4a5e;color:#eaf7fb;border-radius:12px;padding:10px;font:inherit;min-width:0}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
button.act{background:#22d3ee;color:#04222e;border:0;border-radius:999px;padding:11px 22px;font-weight:800;cursor:pointer}
button.ghost{background:transparent;color:#22d3ee;border:1px solid #22d3ee;border-radius:999px;padding:11px 22px;font-weight:700;cursor:pointer}
.err{color:#fca5a5;font-weight:700;margin-top:10px}
footer{color:#7fa5b5;font-size:13px}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div class="brand"><div class="logo">1798</div>
    <div><h1 data-i18n="title"></h1><div class="slogan" data-i18n="slogan"></div></div>
  </div>
  <nav class="langs" aria-label="Language">
    <button data-lang="en">EN</button><button data-lang="pt">PT</button><button data-lang="es">ES</button>
  </nav>
</header>
<div class="pills" id="pills"></div>
<section class="card"><h2 data-i18n="standings"></h2><div id="table"></div></section>
<section class="card"><h2 data-i18n="addmatch"></h2>
  <form id="addform">
    <label><span data-i18n="home"></span><select id="f-home"></select></label>
    <label><span data-i18n="homegoals"></span><input id="f-hg" type="number" min="0" max="30" value="2"></label>
    <label><span data-i18n="awaygoals"></span><input id="f-ag" type="number" min="0" max="30" value="1"></label>
    <label><span data-i18n="away"></span><select id="f-away"></select></label>
    <label><span data-i18n="pointswin"></span><select id="f-pw"><option>3</option><option>2</option></select></label>
  </form>
  <div class="btns"><button class="act" id="addbtn" data-i18n="add"></button>
  <button class="ghost" id="resetbtn" data-i18n="reset"></button></div>
  <div class="err" id="err"></div>
</section>
<footer data-i18n="footer"></footer>
</div>
<script>
const I18N = {
en:{
title:"League Table Calculator",
slogan:"Standings with the full tiebreaker chain, zones and form",
standings:"STANDINGS",
team:"Team",
played:"P",
won:"W",
drawn:"D",
lost:"L",
gf:"GF",
ga:"GA",
gd:"GD",
pts:"Pts",
form:"Form",
zone:"Zone",
zone_title:"title",
zone_continental:"continental",
zone_mid:"mid-table",
zone_relegation:"relegation",
matches:"matches",
goals:"goals",
permatch:"per match",
leader:"Leader",
addmatch:"Add a result",
home:"Home",
away:"Away",
homegoals:"Home goals",
awaygoals:"Away goals",
add:"Add & recalculate",
reset:"Reset demo",
pointswin:"Points for a win",
maxpts:"max reachable",
canfirst:"can still finish first",
relegated:"mathematically relegated",
safe:"safe from relegation",
attack:"attack rank",
defence:"defence rank",
footer:"Local and private · 127.0.0.1:17980 · zero dependencies · fictional demo data",
error:"Could not calculate: ",
remaining:"games left"
},
pt:{
title:"Calculadora de Tabela da Liga",
slogan:"Classificação com todos os critérios de desempate, zonas e forma",
standings:"CLASSIFICAÇÃO",
team:"Time",
played:"J",
won:"V",
drawn:"E",
lost:"D",
gf:"GP",
ga:"GC",
gd:"SG",
pts:"Pts",
form:"Forma",
zone:"Zona",
zone_title:"título",
zone_continental:"continental",
zone_mid:"meio de tabela",
zone_relegation:"rebaixamento",
matches:"jogos",
goals:"gols",
permatch:"por jogo",
leader:"Líder",
addmatch:"Adicionar um resultado",
home:"Mandante",
away:"Visitante",
homegoals:"Gols do mandante",
awaygoals:"Gols do visitante",
add:"Adicionar e recalcular",
reset:"Restaurar demo",
pointswin:"Pontos por vitória",
maxpts:"máximo alcançável",
canfirst:"ainda pode terminar em primeiro",
relegated:"rebaixado matematicamente",
safe:"livre do rebaixamento",
attack:"ranking de ataque",
defence:"ranking de defesa",
footer:"Local e privado · 127.0.0.1:17980 · zero dependências · dados fictícios de demonstração",
error:"Não foi possível calcular: ",
remaining:"jogos restantes"
},
es:{
title:"Calculadora de Tabla de Liga",
slogan:"Clasificación con todos los criterios de desempate, zonas y forma",
standings:"CLASIFICACIÓN",
team:"Equipo",
played:"PJ",
won:"G",
drawn:"E",
lost:"P",
gf:"GF",
ga:"GC",
gd:"DG",
pts:"Pts",
form:"Forma",
zone:"Zona",
zone_title:"título",
zone_continental:"continental",
zone_mid:"media tabla",
zone_relegation:"descenso",
matches:"partidos",
goals:"goles",
permatch:"por partido",
leader:"Líder",
addmatch:"Añadir un resultado",
home:"Local",
away:"Visitante",
homegoals:"Goles del local",
awaygoals:"Goles del visitante",
add:"Añadir y recalcular",
reset:"Restablecer demo",
pointswin:"Puntos por victoria",
maxpts:"máximo alcanzable",
canfirst:"aún puede terminar primero",
relegated:"descendido matemáticamente",
safe:"salvado del descenso",
attack:"ranking de ataque",
defence:"ranking de defensa",
footer:"Local y privado · 127.0.0.1:17980 · cero dependencias · datos ficticios de demostración",
error:"No se pudo calcular: ",
remaining:"partidos restantes"
}};
const ZONE_BG={title:"#facc15",continental:"#22d3ee",mid:"#64748b",relegation:"#f87171"};
let lang=localStorage.getItem("ara1798-lang")||"en";
let report=null;
function t(k){return I18N[lang][k]||k}
function render(){
  if(!report)return;const r=report;
  document.getElementById("pills").innerHTML=
    '<span class="pill">'+r.title+"</span>"+
    '<span class="pill">'+r.matches_played+" "+t("matches")+" · "+r.goals+" "+t("goals")+" ("+r.goals_per_match+" "+t("permatch")+')</span>'+
    '<span class="pill">'+t("leader")+": <b>"+r.leader+"</b></span>";
  const cols=["played","won","drawn","lost","gf","ga","gd"];
  let html="<table><thead><tr><th>#</th><th class='team'>"+t("team")+"</th>"+
    cols.map(function(c){return "<th>"+t(c)+"</th>"}).join("")+
    "<th>"+t("pts")+"</th><th>"+t("form")+"</th><th>"+t("zone")+"</th></tr></thead><tbody>";
  r.table.forEach(function(row){
    const notes=[];
    if(row.can_finish_first&&row.position>1)notes.push(t("canfirst"));
    if(row.mathematically_relegated)notes.push(t("relegated"));
    else if(row.safe_from_relegation&&r.zones.relegation>0)notes.push(t("safe"));
    notes.push(t("maxpts")+" "+row.max_points+" · "+row.remaining+" "+t("remaining"));
    notes.push(t("attack")+" #"+row.attack_rank+" · "+t("defence")+" #"+row.defence_rank);
    html+='<tr class="zone-'+row.zone+'"><td>'+row.position+'</td><td class="team"><b>'+row.team+"</b>"+
      '<span class="note">'+notes.join(" · ")+"</span></td>"+
      cols.map(function(c){return "<td>"+(c==="gd"&&row.gd>0?"+"+row.gd:row[c])+"</td>"}).join("")+
      '<td class="pts">'+row.points+'</td><td><span class="form">'+
      row.form.map(function(f){return '<i class="'+f+'">'+f+"</i>"}).join("")+"</span></td>"+
      '<td><span class="tag" style="background:'+ZONE_BG[row.zone]+'">'+t("zone_"+row.zone)+"</span></td></tr>";
  });
  document.getElementById("table").innerHTML=html+"</tbody></table>";
  const teams=r.input.teams;
  ["f-home","f-away"].forEach(function(id,idx){
    const sel=document.getElementById(id),cur=sel.value;
    sel.innerHTML=teams.map(function(name){return "<option>"+name+"</option>"}).join("");
    sel.value=teams.includes(cur)?cur:teams[idx===0?0:1];
  });
  document.getElementById("f-pw").value=String(r.points_win);
}
function applyLang(l){
  lang=l;localStorage.setItem("ara1798-lang",l);document.documentElement.lang=l==="pt"?"pt-BR":l;
  document.querySelectorAll("[data-i18n]").forEach(function(el){el.textContent=t(el.dataset.i18n)});
  document.querySelectorAll(".langs button").forEach(function(b){b.classList.toggle("on",b.dataset.lang===l)});
  render();
}
document.querySelectorAll(".langs button").forEach(function(b){b.addEventListener("click",function(){applyLang(b.dataset.lang)})});
function loadDemo(){fetch("/api/demo").then(function(x){return x.json()}).then(function(r){report=r;document.getElementById("err").textContent="";render()})}
document.getElementById("addbtn").addEventListener("click",function(){
  if(!report)return;
  const input=JSON.parse(JSON.stringify(report.input));
  input.points_win=parseInt(document.getElementById("f-pw").value,10);
  input.matches.push({home:document.getElementById("f-home").value,
    away:document.getElementById("f-away").value,
    home_goals:parseInt(document.getElementById("f-hg").value,10)||0,
    away_goals:parseInt(document.getElementById("f-ag").value,10)||0});
  fetch("/api/table",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(input)})
    .then(function(x){return x.json().then(function(j){return{ok:x.ok,j:j}})})
    .then(function(res){if(res.ok){report=res.j;document.getElementById("err").textContent="";render()}
      else document.getElementById("err").textContent=t("error")+(res.j.error||"")});
});
document.getElementById("resetbtn").addEventListener("click",loadDemo);
applyLang(lang);loadDemo();
</script>
</body>
</html>
'''
