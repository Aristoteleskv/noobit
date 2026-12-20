from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\index.html")
t = p.read_text(encoding='utf-8')
old = '''  <div class="card">
    <strong>O que foi feito:</strong> os SWFs foram “patcheados” para apontar para <code>127.0.0.1:876</code> (em vez dos servidores antigos do Bitstrips) e o <code>serve.py</code> mapeia esses pedidos para a pasta local <code>cassets.bitstrips.com/</code>. O Ruffle (emulador Flash) roda o SWF no browser.
    <br><br>
    <strong>Limitações:</strong> funcionalidades que dependiam do backend online (gravar personagem/conta, partilhar online) podem não funcionar — mas a parte de <em>criar/editar o avatar</em> e montar a banda desenhada deve abrir. Se algo ficar em “Loading…” abre a consola (F12) e diz-me o erro.
  </div>'''
if old not in t:
    # try to locate by marker
    import re
    idx = t.find('O que foi feito')
    print('NOT FOUND exact, idx=', idx)
else:
    new = r'''  <div class="card" id="auth-card">
    <strong>Conta (noop / rede-social-dev)</strong>
    <div class="muted" style="margin:6px 0 10px">Usa a mesma conta do noop (mesmos campos). O avatar salvo carrega por <code>user_id</code> da sessão.</div>
    <div id="auth-status" class="muted">A verificar sessão...</div>
    <div id="auth-forms" style="display:none;margin-top:10px;gap:12px;flex-wrap:wrap">
      <form id="login-form" style="display:flex;gap:6px;flex-wrap:wrap;align-items:end">
        <label style="font-size:12px">Usuário/email<br><input name="username" required style="padding:6px"></label>
        <label style="font-size:12px">Senha<br><input name="password" type="password" required style="padding:6px"></label>
        <button type="submit">Entrar</button>
      </form>
      <details>
        <summary style="cursor:pointer;font-size:13px">Registar (campos do noop)</summary>
        <form id="register-form" style="display:flex;gap:6px;flex-wrap:wrap;align-items:end;margin-top:8px">
          <label style="font-size:12px">Nome<br><input name="nome" required style="padding:6px"></label>
          <label style="font-size:12px">Sobrenome<br><input name="sobrenome" style="padding:6px"></label>
          <label style="font-size:12px">Username<br><input name="username" required style="padding:6px"></label>
          <label style="font-size:12px">Email<br><input name="email" type="email" required style="padding:6px"></label>
          <label style="font-size:12px">Senha<br><input name="password" type="password" required style="padding:6px"></label>
          <label style="font-size:12px">Nascimento<br><input name="nascimento" type="date" required style="padding:6px"></label>
          <label style="font-size:12px">Sexo<br>
            <select name="sexo" style="padding:6px">
              <option value="m">Masculino</option>
              <option value="f">Feminino</option>
              <option value="outro">Outro</option>
            </select>
          </label>
          <button type="submit">Criar conta</button>
        </form>
      </details>
    </div>
    <div id="auth-user" style="display:none;margin-top:10px"></div>
  </div>
  <div class="card">
    <strong>O que foi feito:</strong> os SWFs foram “patcheados” para apontar para <code>127.0.0.1:876</code> (em vez dos servidores antigos do Bitstrips) e o <code>serve.py</code> mapeia esses pedidos para a pasta local <code>cassets.bitstrips.com/</code>. O Ruffle (emulador Flash) roda o SWF no browser.
    <br><br>
    <strong>Limitações:</strong> funcionalidades que dependiam do backend online (gravar personagem/conta, partilhar online) podem não funcionar — mas a parte de <em>criar/editar o avatar</em> e montar a banda desenhada deve abrir. Se algo ficar em “Loading…” abre a consola (F12) e diz-me o erro.
  </div>'''
    p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
    print('ok')
