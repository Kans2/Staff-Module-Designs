import os
import re
import shutil

folders = {
    'assets': ['shared.css'],
    'dashboard': ['staff-dashboard.html', 'ai-chats.html', 'notifications.html'],
    'appointments': ['appointments.html', 'appointment-detail.html', 'token-display.html'],
    'patients': ['patients.html', 'patient-profile.html', 'add-patient.html'],
    'clinical': ['doctors.html', 'consultations.html', 'emergency.html', 'er-detail.html', 'new-er-patient.html'],
    'billing': ['billing.html', 'new-opd-bill.html'],
    'departments': ['labs.html'],
    'settings': ['settings.html', 'general-settings.html', 'staff-management.html', 'add-staff.html', 'definition-master.html', 'integrations.html', 'catalog.html', 'templates.html']
}

file_to_folder = {}
for folder, files in folders.items():
    for f in files:
        file_to_folder[f] = folder

def get_new_path(link_target):
    # handle fragments and queries like file.html#add or file.html?id=1
    base_file = link_target.split('#')[0].split('?')[0]
    suffix = link_target[len(base_file):]
    
    # Check if base_file is one of our managed files
    if base_file in file_to_folder:
        target_folder = file_to_folder[base_file]
        return f"../{target_folder}/{base_file}{suffix}"
    return link_target

def process_content(content):
    # Replace href="..."
    def href_replacer(match):
        orig_link = match.group(1)
        return f'href="{get_new_path(orig_link)}"'
    content = re.sub(r'href="([^"]+)"', href_replacer, content)
    
    # Replace src="..."
    def src_replacer(match):
        orig_link = match.group(1)
        return f'src="{get_new_path(orig_link)}"'
    content = re.sub(r'src="([^"]+)"', src_replacer, content)
    
    # Replace window.location.href = '...'
    def loc_replacer(match):
        orig_link = match.group(1)
        return f"window.location.href='{get_new_path(orig_link)}'"
    content = re.sub(r"window\.location\.href\s*=\s*'([^']+)'", loc_replacer, content)
    
    # Replace window.location.href = "..."
    def loc_replacer2(match):
        orig_link = match.group(1)
        return f'window.location.href="{get_new_path(orig_link)}"'
    content = re.sub(r'window\.location\.href\s*=\s*"([^"]+)"', loc_replacer2, content)

    # Replace goTo('...')
    def goto_replacer(match):
        orig_link = match.group(1)
        return f"goTo('{get_new_path(orig_link)}')"
    content = re.sub(r"goTo\('([^']+)'\)", goto_replacer, content)
    
    return content

cwd = os.getcwd()

# First, process all HTML files in place
for filename in os.listdir(cwd):
    if filename.endswith('.html'):
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        new_content = process_content(content)
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(new_content)

# Next, create folders and move files
for folder in folders.keys():
    folder_path = os.path.join(cwd, folder)
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)

for filename, folder in file_to_folder.items():
    if os.path.exists(filename):
        dest = os.path.join(cwd, folder, filename)
        shutil.move(filename, dest)

print("Reorganization complete.")
