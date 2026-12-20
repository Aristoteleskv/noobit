from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\index.html")
t = p.read_text(encoding='utf-8', errors='ignore')

old = """    async function loadSwf(swf) {
      currentSwf = swf;
      buttons.forEach(b => b.classList.toggle('active', b.dataset.swf === swf));
      const p = ensureRufflePlayer();
      if (!p) {
        setStatus('Ruffle n�o carregou. Confirme que a pasta "ruffle/" existe ao lado do index.html.');
        return;
      }
      logEl.textContent = '';
      addLog('[info] Loading ' + swf + ' (local, networking=' + window.RufflePlayer.config.allowNetworking + ')');
      setStatus('Carregando ' + swf + ' ...');
      try {
        // _v evita cache do SWF ap�s repatch; pack � obrigat�rio para o SWF iniciar.
        const urlWithPack = swf + (swf.includes('?') ? '&' : '?') + 'pack=' + encodeURIComponent(LOCAL_PACK) + '&btype=4&_v=' + Date.now();
        await p.load({
          url: urlWithPack,
          parameters: {
            pack: LOCAL_PACK,
            btype: "4"
          },
          autoplay: 'on',
          unmuteOverlay: 'hidden',
          backgroundColor: '#1a1a1a',
          letterbox: 'on',
          warnOnUnsupportedContent: false,
          logLevel: 'warn',
          showSwfDownload: false,
          allowNetworking: window.RufflePlayer.config.allowNetworking
        });
        setTimeout(() => {
          if (statusEl.textContent.startsWith('Carregando ')) {
            setStatus('Aberto: ' + swf + '. Se ficar em "Loading" interno, s�o recursos online que n�o est�o dispon�veis nesta pasta.');
          }
        }, 2000);
      } catch (err) {
        console.error(err);
        addLog('[error] ' + (err && err.message ? err.message : String(err)), 'err');
        setStatus('Falha ao carregar ' + swf + ': ' + (err && err.message ? err.message : String(err)));
      }
    }"""
if old not in t:
    print('NOT FOUND')
    # debug
    idx = t.find('async function loadSwf')
    print(idx)
    raise SystemExit(1)

new = r"""    const AUTH_API = '/rede-social-dev/api/bitstrips_auth.php';
    let currentUser = null;
    function apiBody(obj){ return new URLSearchParams(Object.entries(obj||{})).toString(); }
    async function apiPost(action, payload){
      const r = await fetch(AUTH_API + '?action=' + encodeURIComponent(action) + '&format=json', {
        method:'POST', credentials:'same-origin', headers:{'Content-Type':'application/x-www-form-urlencoded'},
        body: apiBody({format:'json', ...(payload||{})})
      });
      const j = await r.json().catch(()=>null);
      if(!r.ok || !j || j.ok === false) throw new Error((j && (j.error||j.message)) || ('HTTP '+r.status));
      return j;
    }
    async function apiGet(action){
      const r = await fetch(AUTH_API + '?action=' + encodeURIComponent(action) + '&format=json', {credentials:'same-origin'});
      return await r.json().catch(()=>null);
    }
    function setAuthUI(){
      const st = document.getElementById('auth-status');
      const forms = document.getElementById('auth-forms');
      const box = document.getElementById('auth-user');
      if(!st||!forms||!box) return;
      if(currentUser && currentUser.user_id){
        st.textContent = 'Ligado: ' + (currentUser.username || currentUser.user_id) + ' (user_id=' + currentUser.user_id + ')';
        forms.style.display = 'none';
        box.style.display = 'block';
        box.innerHTML = '<span class="muted">Sessao ativa. O builder vai carregar/guardar o avatar desta conta.</span> <button id="btn-logout" style="margin-left:8px">Sair</button>';
        const lo = document.getElementById('btn-logout');
        if(lo) lo.onclick = async ()=>{ try{ await apiPost('logout',{});}catch(_){} currentUser=null; setAuthUI(); };
      } else {
        st.textContent = 'Sem sessao. Entra ou regista-te (campos do noop) para carregar o teu avatar.';
        forms.style.display = 'flex';
        box.style.display = 'none'; box.innerHTML = '';
      }
    }
    async function refreshAuth(){
      try { const j = await apiGet('check'); currentUser = (j && j.logged_in) ? j : null; } catch(e) { currentUser = null; }
      setAuthUI(); return currentUser;
    }
    function wireAuthForms(){
      const lf = document.getElementById('login-form');
      const rf = document.getElementById('register-form');
      if(lf) lf.addEventListener('submit', async (ev)=>{
        ev.preventDefault(); const fd = new FormData(lf);
        try {
          const j = await apiPost('login', {username:fd.get('username'), password:fd.get('password')});
          currentUser = {logged_in:true, user_id:j.user_id, username:j.username, name:j.name, sexo:j.sexo};
          setAuthUI(); addLog('[auth] login ok user_id='+j.user_id, 'ok'); loadSwf(currentSwf);
        } catch(e){ alert('Login falhou: '+e.message); }
      });
      if(rf) rf.addEventListener('submit', async (ev)=>{
        ev.preventDefault(); const fd = new FormData(rf); const payload={}; fd.forEach((v,k)=>payload[k]=v);
        try {
          const j = await apiPost('register', payload);
          currentUser = {logged_in:true, user_id:j.user_id, username:j.username, name:j.name||payload.nome, sexo:j.sexo||payload.sexo};
          setAuthUI(); addLog('[auth] registo ok user_id='+j.user_id, 'ok'); loadSwf(currentSwf);
        } catch(e){ alert('Registo falhou: '+e.message); }
      });
    }

    async function loadSwf(swf) {
      currentSwf = swf;
      buttons.forEach(b => b.classList.toggle('active', b.dataset.swf === swf));
      const p = ensureRufflePlayer();
      if (!p) {
        setStatus('Ruffle n�o carregou. Confirme que a pasta "ruffle/" existe ao lado do index.html.');
        return;
      }
      logEl.textContent = '';
      const uid = (currentUser && currentUser.user_id) ? String(currentUser.user_id) : '';
      addLog('[info] Loading ' + swf + ' (local, networking=' + window.RufflePlayer.config.allowNetworking + ')' + (uid ? ' user_id='+uid : ' (sem sessao -> avatar default)'));
      setStatus('Carregando ' + swf + ' ...');
      try {
        // _v evita cache do SWF ap�s repatch; pack � obrigat�rio para o SWF iniciar.
        const baseUrl = swf + (swf.includes('?') ? '&' : '?') + 'pack=' + encodeURIComponent(LOCAL_PACK) + '&btype=4&_v=' + Date.now();
        const u = new URL(baseUrl, window.location.origin);
        if (uid) {
          u.searchParams.set('user_id', uid);
          u.searchParams.set('char_id', uid);
          u.searchParams.set('bs_code', 'rede-social-dev');
          u.searchParams.set('local', '1');
          if (currentUser.name) u.searchParams.set('name', currentUser.name);
          if (currentUser.sexo) { u.searchParams.set('sex', currentUser.sexo); u.searchParams.set('gender', currentUser.sexo); }
        }
        const urlWithPack = u.pathname + u.search;
        await p.load({
          url: urlWithPack,
          parameters: {
            pack: LOCAL_PACK,
            btype: "4",
            ...(uid ? {user_id: uid, char_id: uid, bs_code: 'rede-social-dev', local:'1', name: currentUser.name||'', sex: currentUser.sexo||'', gender: currentUser.sexo||''} : {})
          },
          autoplay: 'on',
          unmuteOverlay: 'hidden',
          backgroundColor: '#1a1a1a',
          letterbox: 'on',
          warnOnUnsupportedContent: false,
          logLevel: 'warn',
          showSwfDownload: false,
          allowNetworking: window.RufflePlayer.config.allowNetworking
        });
        setTimeout(() => {
          if (statusEl.textContent.startsWith('Carregando ')) {
            setStatus('Aberto: ' + swf + (uid ? (' (conta '+uid+')') : ' (sem sessao)') + '. Se ficar em "Loading" interno, veja console/network do browser (F12).');
          }
        }, 2000);
      } catch (err) {
        console.error(err);
        addLog('[error] ' + (err && err.message ? err.message : String(err)), 'err');
        setStatus('Falha ao carregar ' + swf + ': ' + (err && err.message ? err.message : String(err)));
      }
    }"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
