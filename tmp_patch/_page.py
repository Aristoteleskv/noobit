from pathlib import Path
html = r"""<!doctype html>
<html lang="pt">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>CharBuilder Nativo (HTML5) - preview de migração</title>
  <style>
    :root{--bg:#0f1115;--panel:#171a21;--line:#2a2f3a;--text:#e8e8e8;--muted:#b9c0cc;--accent:#8ab4ff;--ok:#7ee787;}
    *{box-sizing:border-box} body{margin:0;font-family:system-ui,Segoe UI,Arial,sans-serif;background:var(--bg);color:var(--text)}
    header{padding:16px 20px;background:var(--panel);border-bottom:1px solid var(--line)}
    h1{margin:0 0 6px;font-size:20px} p{margin:4px 0;color:var(--muted);font-size:13px} a{color:var(--accent)}
    main{display:grid;grid-template-columns:420px 1fr;gap:16px;padding:16px;max-width:1400px}
    .card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px}
    .stage{display:flex;align-items:center;justify-content:center;min-height:520px;background:#0b0d12;border-radius:8px;position:relative;overflow:hidden}
    #avatar{width:360px;height:420px;position:relative}
    #avatar svg,#avatar img{position:absolute;left:0;top:0;width:100%;height:100%}
    .layer{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none}
    .row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:8px 0}
    label{font-size:12px;color:var(--muted);min-width:110px}
    select,input[type=range],input[type=text]{background:#0b0d12;color:var(--text);border:1px solid var(--line);border-radius:6px;padding:6px 8px}
    select{min-width:170px}
    button{background:#232936;color:var(--text);border:1px solid #3a4252;border-radius:6px;padding:7px 10px;cursor:pointer}
    button:hover{border-color:var(--accent)}
    .small{font-size:12px;color:var(--muted)}
    .pill{display:inline-block;padding:2px 8px;border-radius:999px;background:#1f2a1f;color:var(--ok);font-size:12px}
    pre{background:#0b0d12;border:1px solid var(--line);border-radius:6px;padding:10px;overflow:auto;max-height:180px;font-size:12px}
    @media (max-width:980px){main{grid-template-columns:1fr}}
  </style>
</head>
<body>
<header>
  <h1>CharBuilder Nativo (HTML5/TS preview) <span class="pill">migração em curso</span></h1>
  <p>Preview funcional nativo (não substitui o <a href="/index.html">CharBuilder.swf original</a>). Usa sprites exportados do <code>head_new.swf</code> e recompõe camadas/cores no browser.</p>
  <p class="small">Objetivo: paridade visual/funcional progressiva com o original. Esta versão já permite montar cabeça, cores, expressão, piscar e exportar JSON.</p>
</header>
<main>
  <div class="card">
    <div class="stage"><div id="avatar"></div></div>
    <div class="row" style="margin-top:10px">
      <button id="btnRandom">Aleatório</button>
      <button id="btnBlink">Pestanejar</button>
      <button id="btnExport">Exportar JSON</button>
      <button id="btnReset">Reset</button>
    </div>
    <p class="small" id="status">A carregar manifesto...</p>
    <pre id="jsonOut">{}</pre>
  </div>

  <div class="card">
    <h3 style="margin:0 0 8px">Controles (mapeados do CharBuilder)</h3>
    <div class="row"><label>Cabeça (cranium)</label><select id="cranium"></select></div>
    <div class="row"><label>Mandíbula (jaw)</label><select id="jaw"></select></div>
    <div class="row"><label>Olhos</label><select id="eye"></select></div>
    <div class="row"><label>Boca</label><select id="mouth"></select></div>
    <div class="row"><label>Nariz</label><select id="nose"></select></div>
    <div class="row"><label>Cabelo frente</label><select id="hair_front"></select></div>
    <div class="row"><label>Cabelo trás</label><select id="hair_back"></select></div>
    <div class="row"><label>Barba</label><select id="beard"></select></div>
    <div class="row"><label>Bigode</label><select id="moustache"></select></div>
    <div class="row"><label>Óculos</label><select id="glasses"></select></div>
    <div class="row"><label>Chapéu</label><select id="hat"></select></div>
    <div class="row"><label>Testa</label><select id="forehead"></select></div>
    <div class="row"><label>Detalhe</label><select id="detail_L"></select></div>
    <hr style="border:0;border-top:1px solid var(--line);margin:12px 0">
    <div class="row"><label>Cor pele</label><input id="skinColor" type="color" value="#f6c9a4"><span class="small">default remaster</span></div>
    <div class="row"><label>Cor cabelo</label><input id="hairColor" type="color" value="#6d442a"><span class="small">default remaster</span></div>
    <div class="row"><label>Cor traço</label><input id="lineColor" type="color" value="#2c2019"><span class="small">contorno</span></div>
    <div class="row"><label>Expressão (frame)</label><input id="exprFrame" type="range" min="1" max="16" value="1"><span id="exprVal" class="small">1</span></div>
    <div class="row"><label>Piscada auto</label><input id="autoBlink" type="checkbox" checked><span class="small">lógica Becouse portada</span></div>
    <p class="small">Nota: esta é uma reconstrução nativa em progresso (camadas principais). Posicionamento fino/máscaras/props completos do SWF original ainda em portagem.</p>
  </div>
</main>
<script type="module" src="./app.js"></script>
</body>
</html>
"""
Path('migration/charbuilder/native/index.html').write_text(html, encoding='utf-8', newline='\n')
print('ok')
