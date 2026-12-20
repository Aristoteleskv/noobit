# noobit — Bitstrips Assets (launcher local)

> Os assets binários e extraídos (`cassets.bitstrips.com/`, `Builds/`, `ruffle/`, `tools/`, `migration/`, pastas dos builders) **não estão versionados** neste repo. Copie-os da instalação local para usar o launcher.

Esta pasta contém os SWFs originais do Bitstrips e os assets extraídos:

- `Builds/CharBuilder.swf` (Flash 9 / AVM2)
- `Builds/ComicBuilder.swf` (Flash 10 / AVM2)
- `Builds/SceneBuilder.swf` (Flash 9 / AVM2)
- `Character Builder/`, `Comic Builder/`, `Scene Builder/` (assets/símbolos/scripts extraídos, para referência)

## Como executar (funciona com o que tem na pasta)

1. Dê duplo clique em `run.cmd` (ou execute `python serve.py` nesta pasta).
2. Abra http://127.0.0.1:876/ no navegador.
3. Use os botões para alternar entre Character / Comic / Scene Builder.

O launcher usa uma cópia local do **Ruffle** (emulador de Flash) em `ruffle/` — **não depende de CDN nem de APIs externas**.

## Limitações (importantes)
- Estes builders eram apps Flash do Bitstrips que dependiam de serviços online do Bitstrips (APIs/recursos remotos) que já não existem. O launcher não “recria” esses servidores.
- O que foi feito aqui é: **rodar localmente os SWFs com o que existe na pasta**, sem dependências externas.
- Ruffle tem boa compatibilidade com AS3, mas não é perfeita; e partes do app que exigiam backend do Bitstrips podem não funcionar (ex.: login, salvar/carregar online, bibliotecas remotas).
- A pasta `scripts/` contém ActionScript descompilado apenas como referência (não é um projeto web moderno compilável).

## Arquivos adicionados/ajustados
- `index.html` — launcher local dos SWFs (inclui o `pack` FlashVar local, o rewrite de hosts antigos via `fetch` e `allowScriptAccess` para ExternalInterface).
- `run.cmd` — servidor HTTP local.
- `serve.py` — servidor na porta 876, mapeia URLs antigas para `cassets.bitstrips.com/`, fornece fallbacks/stubs locais e registra `serve.log`.
- `ruffle/` — runtime local do Ruffle.


## Por que aparece "No Pack Available" / Loading interno

Os builders carregam pacotes de arte (SWFs) e dados do antigo backend Bitstrips. Este projeto redireciona tudo para o servidor local e usa apenas arquivos de `cassets.bitstrips.com/`, mas pacotes/dados que nao estao nessa pasta nao podem ser recriados. Quando o builder nao recebe o conteudo esperado, dispara internamente "No Pack Available" / Loading.

Para depurar: abra `http://127.0.0.1:876/__log__` (ou `serve.log`) depois de abrir um builder. Linhas `MISSING` mostram os caminhos pedidos que nao existem localmente. Coloque os arquivos correspondentes em `cassets.bitstrips.com/` (ou ajuste `NAME_ALIASES` no `serve.py` para um arquivo local existente equivalente).

## Correção aplicada ao ComicBuilder

O `pack` FlashVar mínimo precisa conter **{ art:{}, series:[] }**. Com apenas `{art:{}}`, o `ComicBuilder` entrava em `drawMe()` e o `ComicAuthor.setData()` lançava `Error #1009` ao acessar `param1.series.length`, ficando em tela preta/Loading. O `LOCAL_PACK` em `index.html` já contém `series` como array vazio.

Também foi habilitado `allowScriptAccess: "always"` no Ruffle (necessário para `ExternalInterface`) e um wrapper local de `window.fetch` reescreve qualquer URL antiga `*.bitstrips.com` para `http://127.0.0.1:876/`, evitando requisições externas (gateway AMF/logger).

Estado verificado: os três builders carregam sem erros de console e sem requisições externas; `ComicBuilder` renderiza a interface localmente.

## Remaster dos assets do Character Builder

O script `remaster_char_assets.py` aplica duas melhorias locais, sem sair do fluxo SWF/Ruffle:

- **Paletas modernas** em `Builds/CharBuilder.swf`: pele, cabelo, olhos, camisa, calça, meia e sapato usam os tokens de cor do projeto moderno (`exported_modern/modern-studio.js`), mantendo as mesmas chaves internas (`ffcc99`, `926715`, ...) para não quebrar o ActionScript antigo.
- **Traços mais suaves** nos SWFs de arte externos (`head_new.swf`, `bare.swf`, `pants05.swf`, `shirt02.swf`): o preto puro dos contornos foi substituído por tinta marrom escura `#2c2019`, reduzindo o aspecto “Flash 2009” sem alterar o sistema de recolorização dinâmica.

Origem dos/Versões anteriores ficam preservadas como `*.pre_remaster.bak` (inclusive `Builds/CharBuilder.swf.pre_remaster.bak`). Para reverter um arquivo, basta copiar o `.bak` por cima do original.

Para reexecutar apenas quando necessário:

```powershell
python remaster_char_assets.py
```

O script usa apenas o JDK e o FFDec locais (Java detectado por `JAVA_HOME`/`PATH`, com fallback para `C:\Tools\jdk-17\bin\java.exe`, e `tools/ffdec/ffdec.jar`).

## Avatar da conta logada (rede-social-dev)

O launcher em `http://127.0.0.1:876/` deteta a sessão do rede-social-dev com
`/api/bitstrips_auth.php?action=status&format=json` e envia ao `CharBuilder.swf`
os flashvars usados pelo builder integrado: `user_id`, `char_id`, `uid`, `bs_code`,
`local`, `name`, `sex`, `gender` e `age`. O `head_id` salvo no banco é usado como
`char_id`, por isso o avatar existente é carregado em vez de criar um personagem novo.
O builder abre no modo **Easy** por omissão: o wizard carrega os `brothers` a partir
do avatar guardado (`bod.load_brothers()`) e desenha o avatar também no Easy. O género
é sempre o que vem do perfil (`sex`/`gender` enviados como flashvars); o passo de escolha
de género é ignorado no Easy e no Advanced, inclusive ao voltar de Advanced para Easy.
O botão interno do SWF continua a permitir alternar entre os dois modos.

O save agora usa `user_id` da sessão como fallback quando `head_id` é
`-1`/vazio e, em modo local, não redireciona para páginas antigas (`/user/`,
`/character/<id>/`). O SWF avisa a página via `ExternalInterface.call("bitstrips_avatar_saved", id)`;
o launcher mostra a confirmação e o `builder.php` atualiza a miniatura do perfil.
Ao guardar, `bitstrips_avatar.php` usa `bitstrips_welcome_svg.php` para escrever
`uploads/<uid>/perfil/welcome_custom.svg` como **SVG vetorial real composto diretamente
dos SVGs crus exportados pelo FFDec do `head_new.swf`**
(`assets/bitstrips-native/head_new_sprites_svg/DefineSprite_<cid>_<artId>/<frame>.svg`).
Cada peça (crânio, mandíbula, orelhas, nariz, sobrancelhas, cabelo, olhos e boca) mantém os
paths originais e a `matrix` de placement do sprite; a ordem de camadas vem de
`PieceData.fvl[].l` e o espelhamento das peças `_R` de `PieceData.ps[].f = -1`. As cores e
a expressão são lidas do `char_data`; olhos, pálpebras, boca, tronco e braços ficam em
grupos separados. Não há PNG embutido — o SVG pisca, respira, balança e acena/fala em
tempo real por CSS, inclusive quando é incluído inline no rodapé. O PNG do builder
continua a ser apenas a miniatura.
O SVG anterior é copiado para `welcome_custom.bitstrips_prev.svg`; para repor o welcome
gerado pelo estúdio, basta apagar `welcome_custom.svg` ou usar "Repôr gerado".

O `CharBuilder.swf` local foi reconstruído com `build_char_bridge.py`, que combina:

- a ponte de avatar (`tmp_patch/avatar_bridge_patch/scripts`): `load`/`save` em
  `bitstrips_avatar.php`, leitura de `user_id`/`char_id` dos flashvars;
- as paletas modernas já aplicadas por `remaster_char_assets.py`;
- a correção do save local (notificação em vez de redirect).

A integração dentro do site usa os ficheiros locais do rede-social-dev
(`views/pages/bitstrips-builder.php`, `assets/estilos/bitstrips-builder.css` e
`api/bitstrips_avatar.php`, `bitstrips_welcome_svg.php`): a view já não cria card/canvas
próprio nem padding extra — o player ocupa diretamente todo o `.center` — e o `char_id`,
o cache-bust do SWF e o género do perfil foram alinhados com o launcher. A altura do player
vem de `--player-ratio`, preenchido em `loadedmetadata`, sem `height:100%` inline nem
`100dvh` forçado. Esses ficheiros pertencem ao site local e não são publicados aqui.

O original imediatamente anterior ficou em `Builds/CharBuilder.swf.pre_bridge.bak`.
Para reconstruir novamente (assets locais, Java/FFDec necessários):

```powershell
python build_char_bridge.py
```

## Melhorias aplicadas ao launcher/servidor

- `serve.py`: `import base64` corrigido (o stub AMF dava `NameError`); payload AMF centralizado; log com rotação automática em 1 MB (`serve.log.1`); endpoint `/__log__` funcional; `/favicon.ico` servido por `favicon.svg`; backend de auth configurável por `BITSTRIPS_AUTH_BACKEND` e porta por `BITSTRIPS_PORT`.
- `serve.py`: erros HTTP do backend (por exemplo `action=check` → 400) são repassados ao cliente com o respetivo status, em vez de caírem no 404 estático.
- **Cache**: HTML e `/__log__` com `no-store`; `.wasm` com cache imutável; JS/CSS/SVG/imagens por 1 dia; SWF/JSON sem cache para acompanhar recompilações locais.
- **CORS**: a origem permitida é espelhada (nunca `*` junto com cookies repassados ao backend).
- `index.html`: reescrita de hosts antigos usa `location.origin` (funciona em qualquer porta/host); `letterbox` padronizado; requisições externas restantes aparecem no console e no painel de log.
- **Responsividade**: o SWF é dimensionado pela proporção real da metadata (`aspect-ratio`) e limitado pela altura da janela; o mesmo padrão foi aplicado ao `builder.php` e à página `bitstrips-builder` do rede-social-dev (`750/560`, `showAll`, sem barras pretas).
- Rota `/modern/` removida definitivamente do servidor (retorna 404; a pasta local não é servida).
- Scripts de remaster: Java detectado dinamicamente em vez de caminho fixo.
- Repositório git inicializado; `.gitignore` exclui logs, `__pycache__`, backups e diretórios temporários.
