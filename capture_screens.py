import subprocess
import os
import shutil

user_data = os.path.join(os.environ['TEMP'], 'chrome_profile_aeronode')
chrome_path = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

# 1. Login Screen
index_url = 'file:///' + os.path.abspath('Index.html').replace('\\', '/')
temp_login = os.path.join(os.environ['TEMP'], 'login_snap.png')
subprocess.run([
    chrome_path, '--headless=new', '--disable-gpu', '--no-sandbox',
    '--window-size=1200,800', f'--user-data-dir={user_data}',
    f'--screenshot={temp_login}', index_url
], capture_output=True, text=True)
if os.path.exists(temp_login):
    shutil.copy(temp_login, 'extracted_media/screenshot_login.png')
    print('Generated screenshot_login.png')

with open('dashboard.html', 'r', encoding='utf-8') as f:
    c = f.read()

# 2. Main Dashboard Overview & Fan Controls
dashboard_script1 = '''
<style>
#login-splash, #page-transition { display: none !important; }
.hero-visual-container { display: none !important; }
.scrolly-hero-container { display: none !important; }
.reveal { opacity: 1 !important; transform: none !important; filter: none !important; }
.page-shell { padding-top: 20px !important; }
</style>
'''
c_mod1 = c.replace('</head>', dashboard_script1 + '\n</head>')
with open('dash_temp1.html', 'w', encoding='utf-8') as f:
    f.write(c_mod1)

temp_dash1 = os.path.join(os.environ['TEMP'], 'dash_snap1.png')
subprocess.run([
    chrome_path, '--headless=new', '--disable-gpu', '--no-sandbox',
    '--window-size=1440,960', f'--user-data-dir={user_data}',
    f'--screenshot={temp_dash1}', 'file:///' + os.path.abspath('dash_temp1.html').replace('\\', '/')
], capture_output=True, text=True)
if os.path.exists(temp_dash1):
    shutil.copy(temp_dash1, 'extracted_media/screenshot_dashboard_overview.png')
    print('Generated screenshot_dashboard_overview.png')

# 3. Telemetry & Analytics View
dashboard_script2 = '''
<style>
#login-splash, #page-transition { display: none !important; }
.hero-visual-container { display: none !important; }
.scrolly-hero-container { display: none !important; }
.overview-grid { display: none !important; }
.reveal { opacity: 1 !important; transform: none !important; filter: none !important; }
.page-shell { padding-top: 20px !important; }
</style>
'''
c_mod2 = c.replace('</head>', dashboard_script2 + '\n</head>')
with open('dash_temp2.html', 'w', encoding='utf-8') as f:
    f.write(c_mod2)

temp_dash2 = os.path.join(os.environ['TEMP'], 'dash_snap2.png')
subprocess.run([
    chrome_path, '--headless=new', '--disable-gpu', '--no-sandbox',
    '--window-size=1440,960', f'--user-data-dir={user_data}',
    f'--screenshot={temp_dash2}', 'file:///' + os.path.abspath('dash_temp2.html').replace('\\', '/')
], capture_output=True, text=True)
if os.path.exists(temp_dash2):
    shutil.copy(temp_dash2, 'extracted_media/screenshot_telemetry_analytics.png')
    print('Generated screenshot_telemetry_analytics.png')

# 4. Automations & Machine Learning Diagnostics View
dashboard_script3 = '''
<style>
#login-splash, #page-transition { display: none !important; }
.hero-visual-container { display: none !important; }
.scrolly-hero-container { display: none !important; }
.overview-grid { display: none !important; }
#telemetry { display: none !important; }
.reveal { opacity: 1 !important; transform: none !important; filter: none !important; }
.page-shell { padding-top: 20px !important; }
</style>
'''
c_mod3 = c.replace('</head>', dashboard_script3 + '\n</head>')
with open('dash_temp3.html', 'w', encoding='utf-8') as f:
    f.write(c_mod3)

temp_dash3 = os.path.join(os.environ['TEMP'], 'dash_snap3.png')
subprocess.run([
    chrome_path, '--headless=new', '--disable-gpu', '--no-sandbox',
    '--window-size=1440,960', f'--user-data-dir={user_data}',
    f'--screenshot={temp_dash3}', 'file:///' + os.path.abspath('dash_temp3.html').replace('\\', '/')
], capture_output=True, text=True)
if os.path.exists(temp_dash3):
    shutil.copy(temp_dash3, 'extracted_media/screenshot_automations_ml.png')
    print('Generated screenshot_automations_ml.png')

for t in ['dash_temp1.html', 'dash_temp2.html', 'dash_temp3.html']:
    if os.path.exists(t):
        os.remove(t)
