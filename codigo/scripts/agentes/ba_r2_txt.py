import re,sys,html
t=open(sys.argv[1],errors='ignore').read()
i=t.find('<main'); t=t[i:] if i>0 else t
s=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
s=re.sub(r'<(br|/p|/div|/li|/tr|/h\d)[^>]*>','\n',s)
s=html.unescape(re.sub(r'<[^>]+>',' ',s)); s=re.sub(r'[ \t]+',' ',s); s=re.sub(r'\n\s*\n+','\n',s)
print(s)
