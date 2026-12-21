import re,subprocess
subprocess.run(['python3','/tmp/mkmap.py'],check=True)
s=open('/tmp/mappa_tpl.html').read().replace('__DATA__',open('/tmp/mapdata.js').read()).replace('__HASH__',open('/tmp/h.txt').read().strip())
i=s.index('const H='); j=s.index('</script>',i)
pat=re.compile("(?<![\\w.])L(?![\\w'\u2019])")
s=s[:i]+pat.sub('LG',s[i:j])+s[j:]
s=s.replace("return 'https://www.google.com/maps/dir/?api=1&destination='+(p[1]!=null","if(id==='suff')return 'https://www.google.com/maps/dir/?api=1&destination='+encodeURIComponent('Santa Maria del Suffragio, Via Giulia 59, Roma')+'&travelmode=walking';return 'https://www.google.com/maps/dir/?api=1&destination='+(p[1]!=null",1)
for d in ['sito','briceatembina-official.github.io']: open(f'/home/claude/{d}/mappa.html','w').write(s)
print('ok', s.count("id==='suff'"))
