lines=open('modules/api.py').readlines()
new_body=[
'        import os\n',
'        dash_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output", "dashboard.html")\n',
'        if os.path.exists(dash_path):\n',
'            return HTMLResponse(open(dash_path, encoding="utf-8").read())\n',
'        return HTMLResponse("<h1>Dashboard not found. Run update_dashboard.py first.</h1>")\n',
]
result=lines[:245]+new_body+['\n']+lines[344:]
open('modules/api.py','w').writelines(result)
print(f'Done. New file has {len(result)} lines')
