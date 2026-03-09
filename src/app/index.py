from flask import Flask, redirect, url_for, request, render_template, Blueprint, flash, session, abort, jsonify
from flask import Flask
import logging
import database
import datetime
import os

import re

# Funções auxiliares de validação
def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def is_strong_password(password):
    if len(password) < 8:
        return False
    if not any(char.isupper() for char in password):
        return False
    if not any(char.islower() for char in password):
        return False
    if not any(char.isdigit() for char in password):
        return False
    return True

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'fallback-secret-key-change-in-production')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = False  # True apenas em produção com HTTPS
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

site = Blueprint('site', __name__, template_folder='templates')

db_host = os.environ.get('DB_HOST', 'localhost')
db_name = os.environ.get('DB_NAME', 'monctrl')
db_user = os.environ.get('DB_USER', 'root')
db_password = os.environ.get('DB_PASSWORD', 'root')

db = database.Database(db_host, db_name, db_user, db_password)

@app.errorhandler(Exception)
def handle_exception(e):
    return f"Ocorreu um erro interno: {e}", 500

@app.route("/")
def index():
    if 'logged_in' not in session or session['logged_in'] != True:
        return redirect(url_for('login'))
    
    systems = db.get_user_systems(session['user_id'])

    system_sensors = {}
    for system in systems:
        system_sensors[system[0]] = db.get_system_sensors(system[0])

    system_effectors = {}
    for system in systems:
        system_effectors[system[0]] = db.get_system_effectors(system[0])

    last_sensor_data = {}
    sensor_data = {}  # Mudar a estrutura para ser por system_id -> sensor_id
    for system in systems:
        last_sensor_data[system[0]] = {}
        sensor_data[system[0]] = {}  # Inicializar como dicionário por system
        for sensor in system_sensors[system[0]]:
            sensor_id = sensor[0]
            result = db.get_last_sensor_data_value_and_date(sensor_id)
            
            # Verifica se tem resultado e se tem pelo menos 2 valores
            if result and len(result) > 0 and len(result[0]) >= 2:
                value, timestamp = result[0]
            else:
                value, timestamp = 0, None
            
            if timestamp and isinstance(timestamp, datetime.timedelta):
                timestamp = (datetime.datetime.min + timestamp).time()

            last_sensor_data[system[0]][sensor_id] = [value, timestamp]
            
            # Buscar dados históricos do sensor - formato correto para gráficos
            historical_data = db.get_sensor_data(sensor_id)
            sensor_data[system[0]][sensor_id] = historical_data

    return render_template('index.html', 
                         user_systems=systems,
                         sensors=system_sensors,
                         effectors=system_effectors, 
                         last_sensor_data=last_sensor_data,
                         sensor_data=sensor_data,
                         sensor_types=db.get_sensor_types(),
                         effector_types=db.get_effector_types())

@app.route('/login', methods=['GET', 'POST'])
def login():
    is_login_valid = True

    if request.method == 'POST' and 'email' in request.form and 'password' in request.form:
        email = request.form['email']
        password = request.form['password']

        if db.verify_password(email, password):
            user_id = db.get_user_id(email)

            session['logged_in'] = True
            session['user_id'] = user_id
            session['is_admin'] = db.get_admin(user_id)

            return redirect(url_for('index'))
        else:
            is_login_valid = False
    
    return render_template('auth/login.html', is_login_valid=is_login_valid)

@app.route('/logout', methods=['GET', 'POST'])
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route("/register", methods=['GET','POST'])
def register():
    print('register')
    if 'email' in request.form and 'password' in request.form and 'c_password' in request.form:
        email = request.form['email']
        password = request.form['password']
        password_confirmation = request.form['c_password']
        
        if password != password_confirmation:
            print("As senhas não coincidem")
            return render_template('auth/register.html')
        
        if not is_valid_email(email):
            print("Email inválido")
            return render_template('auth/register.html')
            
        if not is_strong_password(password):
            print("A senha deve ter pelo menos 8 caracteres, incluindo maiúsculas, minúsculas e números")
            return render_template('auth/register.html')
        
        if db.create_user(email, password):
            print("Usuário criado com sucesso! Faça login.")
            return redirect(url_for('login'))
        else:
            print("Erro ao criar usuário. Email já existe.")
    
    return render_template('auth/register.html')

##################################################################################################
@app.route('/user', methods=['GET', 'POST'])
def user():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    return render_template(
        'user/index.html', 
        get_admin=db.get_admin, 
        users=db.get_users(), 
        current_user_id=session['user_id'],
        current_user_email=db.get_user_email(session['user_id']),
        is_admin=session['is_admin']
    )

@app.route('/user/create', methods=['GET', 'POST'])
def create_user():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST' and 'email' in request.form and 'password' in request.form:
        email = request.form['email']
        new_password = request.form['password']
        is_admin = request.form.get('is_admin', "0")

        if not is_valid_email(email):
            flash("Email inválido")
            return redirect(url_for('user'))
            
        if not is_strong_password(new_password):
            flash("A senha deve ter pelo menos 8 caracteres, incluindo maiúsculas, minúsculas e números")
            return redirect(url_for('user'))

        if db.create_user(email, new_password, bool(int(is_admin))):
            flash("Usuário criado com sucesso")
        else:
            flash("Erro ao criar usuário. Email já existe.")
    
    return redirect(url_for('user'))

@app.route('/user/update/<id>', methods=['GET', 'POST'])
def update_user(id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST' and 'email' in request.form and 'new_password' in request.form and 'is_admin' in request.form:
        email = request.form['email']
        new_password = request.form['new_password']
        is_admin = request.form['is_admin']

        if not is_valid_email(email):
            flash("Email inválido")
            return redirect(url_for('user'))
            
        if new_password and not is_strong_password(new_password):
            flash("A senha deve ter pelo menos 8 caracteres, incluindo maiúsculas, minúsculas e números")
            return redirect(url_for('user'))

        db.update_user(id, email, new_password, is_admin)
        flash("Usuário atualizado com sucesso")
    
    return redirect(url_for('user'))

@app.route('/user/delete/<id>', methods=['GET', 'POST'])
def delete_user(id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    db.delete_user(id)
    flash("Usuário deletado com sucesso")
    return redirect(url_for('user'))
################################################################################################## 
@app.route('/system/create', methods=['GET', 'POST'])
def create_system():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if 'name' in request.form:
        db.insert_system(session['user_id'], request.form['name'])
        
    return redirect(url_for('index'))

@app.route('/system/update/<system_id>', methods=['GET', 'POST'])
def update_system(system_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if 'name' in request.form:
        db.update_system(system_id, request.form['name'])
    return redirect(url_for('index'))

@app.route('/system/delete/<system_id>', methods=['DELETE'])
def delete_system(system_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    print(system_id)
    
    db.delete_system(system_id)
    return redirect(url_for('index'))

################################################################################################## 
@app.route('/sensor/create/<system_id>', methods=['GET', 'POST'])
def create_sensor(system_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if 'name' in request.form and 'sensor_type_id' in request.form:
        db.insert_sensor(system_id, request.form['name'], request.form['sensor_type_id'])
    return redirect(url_for('index'))

@app.route('/sensor/delete/<system_id>/<sensor_id>', methods=['GET', 'POST'])
def delete_sensor(system_id, sensor_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    db.delete_sensor(sensor_id)
    return redirect(url_for('index'))

@app.route('/sensor/update/<system_id>/<sensor_id>', methods=['GET', 'POST'])
def update_sensor(system_id, sensor_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if 'name' in request.form and 'sensor_type_id' in request.form and 'ip' in request.form and 'data_retention_days' in request.form:
        db.update_sensor(sensor_id, request.form['name'], request.form['sensor_type_id'], request.form['ip'], request.form['data_retention_days'])
    return redirect(url_for('index'))

@app.route('/sensor/data/<sensor_id>/<value>', methods=['GET', 'POST'])
def sensor_data(sensor_id, value):
    try:
        result = db.insert_sensor_data(sensor_id, value)
        # Se o método retornar algo, ignore ou use conforme necessário
        return '1'
    except Exception as e:
        print(f"Erro ao inserir dados do sensor: {e}")
        return '0'
################################################################################################## 
@app.route('/effector/create/<system_id>', methods=['GET', 'POST'])
def create_effector(system_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if 'name' in request.form and 'effector_type_id' in request.form:
        db.insert_effector(system_id, request.form['effector_type_id'], request.form['name'])
    return redirect(url_for('index'))

@app.route('/effector/delete/<system_id>/<effector_id>', methods=['GET', 'POST'])
def delete_effector(system_id, effector_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    db.delete_effector(effector_id)
    return redirect(url_for('index'))

@app.route('/effector/update/<system_id>/<effector_id>', methods=['GET', 'POST'])
def update_effector(system_id, effector_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    if 'name' in request.form and 'effector_type_id' in request.form and 'ip' in request.form:
        bounded = False
        scheduled = False
        bounded_sensor_id = 0
        threshold = 0
        on_time = ''
        off_time = ''
        normal_on = False

        if 'normal_on' in request.form:
            normal_on = True

        if 'bounded' in request.form and 'bounded_sensor_id' in request.form and 'threshold' in request.form:
            bounded = True
            bounded_sensor_id = request.form['bounded_sensor_id']
            threshold = request.form['threshold']
        
        if 'scheduled' in request.form and 'on_time' in request.form and 'off_time' in request.form:
            scheduled = True
            on_time = request.form['on_time']
            off_time = request.form['off_time']
        
        db.update_effector(effector_id, request.form['name'], request.form['effector_type_id'], request.form['ip'], normal_on, scheduled ,on_time, off_time, bounded, bounded_sensor_id, threshold)
    
    return redirect(url_for('index'))

@app.route('/effector/data/<effector_id>', methods=['GET', 'POST'])
def effector_data(effector_id):
    effector_data = db.get_effector(effector_id)
    
    if not effector_data or len(effector_data) == 0:
        return "0"
    
    effector = effector_data[0]
    id, system_id, effector_type_id, name, ip, normal_on, power_on, scheduled, on_time, off_time, bounded, bounded_sensor_id, threshold, last_request = effector
    
    is_scheduled = bool(scheduled) == True
    is_bounded = bool(bounded) == True
    is_normal_on = bool(normal_on) == True
    current_power_on = bool(power_on)

    if is_scheduled:
        if isinstance(on_time, datetime.timedelta):
            on_time = (datetime.datetime.min + on_time).time()
        if isinstance(off_time, datetime.timedelta):
            off_time = (datetime.datetime.min + off_time).time()

        now = datetime.datetime.now().time()

        pass_on_time = now >= on_time
        before_off_time = now <= off_time
        current_power_on = pass_on_time and before_off_time

        if is_normal_on:
            current_power_on = not current_power_on

    elif is_bounded:
        sensor_value = db.get_last_sensor_data_value(bounded_sensor_id)
        if sensor_value and len(sensor_value) > 0:
            current_power_on = sensor_value[0][0] >= threshold
            if is_normal_on:
                current_power_on = not current_power_on
        else:
            current_power_on = False

    else:
        current_power_on = is_normal_on
        
    db.set_effector_power_on(effector_id, current_power_on)
    db.update_effector_request_time(effector_id)

    return str(int(current_power_on))
##################################################################################################
@app.route('/sensor/status')
def api_sensors_last_data():
    if 'logged_in' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    try:
        sensors_data = db.get_user_sensors_data(session['user_id'])
        result = {}
        for sensor_id, value, timestamp in sensors_data:
            result[sensor_id] = {
                'value': float(value) if value else 0,
                'timestamp': timestamp if timestamp else None
            }
        return jsonify(result)
    except Exception as e:
        print(f"Erro ao buscar dados dos sensores: {e}")
        return jsonify({})

@app.route('/effector/status')
def api_effectors_status():
    if 'logged_in' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    try:
        effectors_data = db.get_user_effectors_data(session['user_id'])
        result = {}
        for effector_id, power_on, last_request in effectors_data:
            result[effector_id] = {
                'power_on': bool(power_on),
                'last_request': last_request if last_request else None
            }
        return jsonify(result)
    except Exception as e:
        print(f"Erro ao buscar status dos atuadores: {e}")
        return jsonify({})

if __name__ == '__main__':
    app.run(host='192.168.1.10', debug=True)