import zlib,re
for name in ['CharBuilder','ComicBuilder','SceneBuilder']:
    b=open(f'Builds/{name}.swf','rb').read()
    print(name, 'header', b[:4], 'declared', int.from_bytes(b[4:8],'little'), 'actual_body', len(b)-8)
    body=zlib.decompress(b[8:])
    print(' uncompressed',len(body))
    for m in re.finditer(rb'http://127\.0\.0\.1:876/',body):
        s=body[m.start():m.start()+70]
        print('  ',repr(s))
    print()
