from flask import Flask, render_template, request, session, jsonify
from bs4 import BeautifulSoup
import os

app = Flask(__name__)
app.secret_key = 'your_super_secret_key_here'  # Change this to a strong, random key

MODLIST_FILE = 'modlist.html'
MAX_UNDO_HISTORY = 10

def load_mods_from_html():
    mods = []
    try:
        with open(MODLIST_FILE, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f, 'html.parser')
            for li in soup.find_all('li'):
                link = li.find('a')
                if link and link.text and 'href' in link.attrs:
                    mods.append({
                        'name': link.text.strip(),
                        'url': link['href']
                    })
    except FileNotFoundError:
        print(f"Error: {MODLIST_FILE} not found. Please ensure it's in the same directory as app.py.")
    return mods

@app.before_request
def initialize_session():
    if 'hidden_mods' not in session:
        session['hidden_mods'] = []
    if 'undo_history' not in session:
        session['undo_history'] = []

@app.route('/')
def index():
    all_mods = load_mods_from_html()
    
    # Create a dictionary for quick lookup of hidden mods
    hidden_mod_names = set(session.get('hidden_mods', []))
    
    mods_to_display = []
    for mod in all_mods:
        mod['is_hidden'] = mod['name'] in hidden_mod_names
        mods_to_display.append(mod)

    return render_template('index.html', mods=mods_to_display)

@app.route('/toggle_mod', methods=['POST'])
def toggle_mod():
    mod_name = request.json.get('mod_name')
    if not mod_name:
        return jsonify(success=False, message="Mod name not provided."), 400

    hidden_mods = session.get('hidden_mods', [])
    undo_history = session.get('undo_history', [])

    if mod_name in hidden_mods:
        # If already hidden, unhide it
        hidden_mods.remove(mod_name)
        # We don't add unhiding to undo history for a simple toggle
        # The main undo is for hiding actions
        action = {'type': 'unhide', 'mod_name': mod_name}
        if len(undo_history) >= MAX_UNDO_HISTORY:
            undo_history.pop(0)
        undo_history.append(action)
    else:
        # Hide the mod
        hidden_mods.append(mod_name)
        action = {'type': 'hide', 'mod_name': mod_name}
        if len(undo_history) >= MAX_UNDO_HISTORY:
            undo_history.pop(0)
        undo_history.append(action)

    session['hidden_mods'] = hidden_mods
    session['undo_history'] = undo_history
    session.modified = True
    
    return jsonify(success=True, is_hidden=mod_name in session['hidden_mods'])


@app.route('/undo_hide', methods=['POST'])
def undo_hide():
    undo_history = session.get('undo_history', [])
    hidden_mods = session.get('hidden_mods', [])

    if not undo_history:
        return jsonify(success=False, message="No actions to undo."), 200

    last_action = undo_history.pop()
    mod_name_to_undo = last_action.get('mod_name')

    if last_action['type'] == 'hide' and mod_name_to_undo in hidden_mods:
        hidden_mods.remove(mod_name_to_undo)
    elif last_action['type'] == 'unhide' and mod_name_to_undo not in hidden_mods:
        hidden_mods.append(mod_name_to_undo)

    session['hidden_mods'] = hidden_mods
    session['undo_history'] = undo_history
    session.modified = True
    
    return jsonify(success=True, mod_name=mod_name_to_undo, action_type=last_action['type'])

if __name__ == '__main__':
    # Ensure the modlist.html is present for the app to run correctly.
    if not os.path.exists(MODLIST_FILE):
        print(f"WARNING: '{MODLIST_FILE}' not found. Please place your modlist HTML file in the same directory.")
        print("Creating a dummy modlist.html for demonstration purposes.")
        dummy_content = """
        <ul>
            <li><a href="https://www.curseforge.com/minecraft/mc-mods/example-mod-1">Example Mod 1 (by Dev1)</a></li>
            <li><a href="https://www.curseforge.com/minecraft/mc-mods/example-mod-2">Example Mod 2 (by Dev2)</a></li>
            <li><a href="https://www.curseforge.com/minecraft/mc-mods/example-mod-3">Example Mod 3 (by Dev3)</a></li>
        </ul>
        """
        with open(MODLIST_FILE, 'w', encoding='utf-8') as f:
            f.write(dummy_content)
            
    app.run(debug=True)