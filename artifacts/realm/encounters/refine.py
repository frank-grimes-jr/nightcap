from pathlib import Path
p=Path('model.py')
s=p.read_text().replace("abilities={","zones={i:' / '.join(sorted({n[0] for n in npcs if n[1]==i})) for i in names}\nabilities={").replace("a=min(rts[i],","local=[r for r in rts[i] if r[0]==z]\n a=min(local,").replace('len(rts[i])','len(local)').replace('for n in npcs for e in spells(n)[0]',"for n in {r[1]:r for r in npcs}.values() for e in spells(n)[0]")
p.write_text(s)
