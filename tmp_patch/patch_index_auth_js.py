from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\index.html")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """    async function loadSWF(swfPath) {
      log('A carregar ' + swfPath + ' ...');
      container.innerHTML = '';
      try {
        const ruffle = window.RufflePlayer.newest();
        const player = ruffle.createPlayer();
        player.style.width = '100%';
        player.style.height = '100%';
        container.appendChild(player);

        // Carregar o SWF como bytes (evita que o fetch do Ruffle siga redirects
        // de forma estranha) e passar como ArrayBuffer. base = a própria URL do
        // SWF para que paths relativos dentro do SWF resolvam bem.
        const resp = await fetch(swfPath);
        if (!resp.ok) throw new Error('HTTP ' + resp.status + ' ao buscar ' + swfPath);
        const data = await resp.arrayBuffer();
        log('SWF descarregado (' + (data.byteLength/1024/1024).toFixed(2) + ' MB). A iniciar Ruffle...');
        await player.load({ data: data, swfFile: swfPath, allowScriptAccess: true });
        log('Player iniciado: ' + swfPath);
      } catch (e) {
        console.error(e);
        log('ERRO: ' + e.message);
        container.innerHTML = '<div class="err">Erro ao carregar: ' + e.message + '<br><br>Confirma que o <code>serve.py</code> está a correr e recarrega a página.</div>';
      }
    }"""
if old not in t:
    print('NOT FOUND')
    import sys; sys.exit(1)
new = r"""    const AUTH_API = '/rede-social-dev/api/bitstrips_auth.php';
    let currentUser = null;

    function apiBody(obj){ return new URLSearchParams(Object.entries(obj||{})).toString(); }
    async function apiPost(action, payload){
      const r = await fetch(AUTH_API + '?action=' + encodeURIComponent(action) + '&format=json', {
        method:'POST', credentials:'same-origin',
        headers:{'Content-Type':'application/x-www-form-urlencoded'},
        body: apiBody({format:'json', ...payload})
      });
      const j = await r.json().catch(()=>null);
      if(!r.ok || !j) throw new Error((j && (j.error||j.message)) || ('HTTP '+r.status));
      if(j.ok === false) throw new Error(j.error || 'erro');
      return j;
    }
    async function apiGet(action){
      const r = await fetch(AUTH_API + '?action=' + encodeURIComponent(action) + '&format=json', {credentials:'same-origin'});
      const j = await r.json().catch(()=>null);
      if(!r.ok || !j) throw new Error('HTTP '+r.status);
      return j;
    }

    function setAuthUI(){
      const st = document.getElementById('auth-status');
      const forms = document.getElementById('auth-forms');
      const box = document.getElementById('auth-user');
      if(currentUser && currentUser.user_id){
        st.textContent = 'Ligado como ' + (currentUser.username || currentUser.user_id) + ' (user_id=' + currentUser.user_id + ')';
        forms.style.display = 'none';
        box.style.display = 'block';
        box.innerHTML = '<span class="muted">Sessao ativa. O builder vai carregar/guardar o avatar desta conta.</span> <button id="btn-logout" style="margin-left:8px">Sair</button>';
        document.getElementById('btn-logout').onclick = async ()=>{ try{ await apiPost('logout',{});}catch(_){} currentUser=null; setAuthUI(); };
      } else {
        st.textContent = 'Sem sessao. Entra ou regista-te (campos do noop) para carregar o teu avatar.';
        forms.style.display = 'flex';
        box.style.display = 'none';
        box.innerHTML = '';
      }
    }

    async function refreshAuth(){
      try{
        const j = await apiGet('check');
        if(j && j.logged_in){ currentUser = j; }
        else { currentUser = null; }
      }catch(e){ currentUser = null; }
      setAuthUI();
      return currentUser;
    }

    function wireAuthForms(){
      const lf = document.getElementById('login-form');
      const rf = document.getElementById('register-form');
      if(lf) lf.addEventListener('submit', async (ev)=>{
        ev.preventDefault();
        const fd = new FormData(lf);
        try{
          const j = await apiPost('login', {username:fd.get('username'), password:fd.get('password')});
          currentUser = {logged_in:true, user_id:j.user_id, username:j.username};
          setAuthUI();
          log('Login OK. A abrir builder com o teu user_id...');
          loadSWF(currentSWF);
        }catch(e){ alert('Login falhou: '+e.message); }
      });
      if(rf) rf.addEventListener('submit', async (ev)=>{
        ev.preventDefault();
        const fd = new FormData(rf);
        const payload = {};
        fd.forEach((v,k)=>payload[k]=v);
        try{
          const j = await apiPost('register', payload);
          currentUser = {logged_in:true, user_id:j.user_id, username:j.username, name:j.name, sexo:j.sexo};
          setAuthUI();
          log('Conta criada. A abrir builder com o teu user_id...');
          loadSWF(currentSWF);
        }catch(e){ alert('Registo falhou: '+e.message); }
      });
    }

    function withUserParams(swfPath){
      try{
        const u = new URL(swfPath, window.location.origin);
        if(currentUser && currentUser.user_id){
          u.searchParams.set('user_id', String(currentUser.user_id));
          u.searchParams.set('char_id', String(currentUser.user_id));
          u.searchParams.set('bs_code', 'rede-social-dev');
          u.searchParams.set('local', '1');
          if(currentUser.name) u.searchParams.set('name', currentUser.name);
          if(currentUser.sexo) { u.searchParams.set('sex', currentUser.sexo); u.searchParams.set('gender', currentUser.sexo); }
        }
        return u.pathname + (u.search || '');
      }catch(_){ return swfPath; }
    }

    async function loadSWF(swfPath) {
      const target = withUserParams(swfPath);
      log('A carregar ' + target + ' ...');
      container.innerHTML = '';
      try {
        const ruffle = window.RufflePlayer.newest();
        const player = ruffle.createPlayer();
        player.style.width = '100%';
        player.style.height = '100%';
        container.appendChild(player);

        // Carregar o SWF como bytes (evita que o fetch do Ruffle siga redirects
        // de forma estranha) e passar como ArrayBuffer. base = a própria URL do
        // SWF para que paths relativos dentro do SWF resolvam bem.
        const resp = await fetch(target);
        if (!resp.ok) throw new Error('HTTP ' + resp.status + ' ao buscar ' + target);
        const data = await resp.arrayBuffer();
        log('SWF descarregado (' + (data.byteLength/1024/1024).toFixed(2) + ' MB). A iniciar Ruffle...');
        await player.load({ data: data, swfFile: target, allowScriptAccess: true, parameters: (currentUser && currentUser.user_id) ? {user_id:String(currentUser.user_id), char_id:String(currentUser.user_id), bs_code:'rede-social-dev', local:'1'} : {} });
        log('Player iniciado: ' + target + (currentUser && currentUser.user_id ? (' (user_id='+currentUser.user_id+')') : ' (sem user_id - avatar default)'));
      } catch (e) {
        console.error(e);
        log('ERRO: ' + e.message);
        container.innerHTML = '<div class="err">Erro ao carregar: ' + e.message + '<br><br>Confirma que o <code>serve.py</code> está a correr e recarrega a página.</div>';
      }
    }"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
