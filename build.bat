cd /d %~dp0
py -m pip freeze > tools\requirements.txt
py tools\unify_build_html.py
py tools\update_conf.py
py tools\run_build_html.py
py tools\make_pages_site.py
py tools\make_readme.py
py tools\make_docs_index.py
pause
