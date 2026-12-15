from lib import *
import time
for i in range(120):
 if sql('select count(*) from tasks where id between 9851 and 9866')=='16':break
 time.sleep(5)
exec((q/'configure.py').read_text())
