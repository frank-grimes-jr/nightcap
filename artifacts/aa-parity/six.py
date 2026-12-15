from check import *
p=Path('docs/releases/sympathetic-inventory-20261125/forward.sql')
query(p.read_bytes())
print('six verified')
warm()
