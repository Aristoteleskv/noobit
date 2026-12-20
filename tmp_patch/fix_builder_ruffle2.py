from pathlib import Path
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\builder.php")]:
    t = pth.read_text(encoding='utf-8')
    old = """<script>
  // Use local Ruffle (100% Apache/offline). Fallback to CDN only if local missing.
  (function(){
    var s=document.createElement('script');
    s.src = 'ruffle/ruffle.js';
    s.onerror = function(){
      var c=document.createElement('script');
      c.src='https://unpkg.com/@ruffle-rs/ruffle';
      document.head.appendChild(c);
    };
    document.head.appendChild(s);
  })();
</script>"""
    new = """<script src="ruffle/ruffle.js"></script>"""
    if old in t:
        pth.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
        print('fixed', pth)
    else:
        print('not found', pth)
