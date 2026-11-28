import json
t=open('template.html').read()
d=open('data.json').read().replace('</','<\\/')
open('../index.html','w').write(t.replace('/*DATA*/',d))
