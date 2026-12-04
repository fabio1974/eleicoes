import re,sys,html
t=open(sys.argv[1],errors='ignore').read()
for a in re.findall(r'<article class="lr-container">(.*?)</article>',t,re.S):
    m=re.search(r'<p class="lr-link">\s*<a href="([^"]+)"',a); u=m.group(1) if m else ''
    ti=re.search(r'title="Link: ([^"]*)"',a); ti=html.unescape(ti.group(1)) if ti else ''
    d=re.search(r'<span class="st">([^<]*)',a); d=d.group(1) if d else ''
    print(d,'|',ti[:120],'|',u)
