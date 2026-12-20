from pathlib import Path
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\builder.php")]:
    t = pth.read_text(encoding='utf-8')
    t2 = t.replace('<script src="https://unpkg.com/@ruffle-rs/ruffle"></script>',
'''<script>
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
</script>''')
    if t2 != t:
        pth.write_text(t2, encoding='utf-8', newline='\n')
        print('patched', pth)
    else:
        print('no change', pth)
