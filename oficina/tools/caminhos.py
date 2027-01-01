# Onde ficam as coisas: a oficina (com build/, tex/, out/) e a pasta do site. Dá pra trocar com MESA=... e REPO=...
import os
MESA=os.environ.get('MESA') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO=os.environ.get('REPO') or os.path.dirname(MESA)
