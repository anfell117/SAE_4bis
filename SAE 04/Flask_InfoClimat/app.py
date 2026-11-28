#! /usr/bin/python
# -*- coding:utf-8 -*-
from flask import Flask, request, render_template, redirect, flash, session, g
import pymysql.cursors

app = Flask(__name__)
app.secret_key = 'une cle(token) : grain de sel(any random string)'


def get_db():
    if 'db' not in g:
        g.db = pymysql.connect(
            host="serveurmysql.iut-bm.univ-fcomte.fr",   # à modifier
            user="aderardj",                             # à modifier
            password="secret",                           # à modifier
            database="BDD_aderardj",                     # à modifier
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

    return g.db


@app.teardown_appcontext
def teardown_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# ============== Page d'accueil ==============

@app.route('/', methods=['GET'])
def show_index():
    mycursor = get_db().cursor()
    animateurs_sql = '''
    SELECT COUNT(id_animateur) AS nbAnimateur
    FROM animateur;
    '''

    animations_sql = '''
    SELECT COUNT(id_animation) AS nbAnimation
    FROM animation;
    '''

    participants_sql = '''
    SELECT COUNT(id_participant) AS nbParticipant
    FROM participant;
    '''
    mycursor.execute(animateurs_sql)
    nbAnimateur = mycursor.fetchone()['nbAnimateur']
    mycursor.execute(animations_sql)
    nbAnimation = mycursor.fetchone()['nbAnimation']
    mycursor.execute(participants_sql)
    nbParticipant = mycursor.fetchone()['nbParticipant']
    return render_template('index.html', nbAnimateur=nbAnimateur, nbAnimation=nbAnimation, nbParticipant=nbParticipant)

# ============== ANIMATEUR ==============
@app.route('/animateur/show')
def show_animateur():
    mycursor = get_db().cursor()
    sql = '''SELECT animateur.id_animateur, animateur.nom_animateur, animateur.prenom_animateur,
    animateur.telephone_animateur, animateur.disponibilite, animateur.salaire,
    adresse.nom_rue, adresse.numero_rue
    FROM animateur
    JOIN adresse ON animateur.adresse_id = adresse.id_adresse
    ORDER BY animateur.id_animateur;'''
    mycursor.execute(sql)
    animateurs = mycursor.fetchall()
    mycursor.execute('''
    SELECT animateur.*, adresse.numero_rue, adresse.nom_rue
    FROM animateur
    JOIN adresse ON animateur.adresse_id = adresse.id_adresse
        ''')
    return render_template('animateur/show_animateur.html', animateurs=animateurs)


@app.route('/animateur/add', methods=['GET'])
def add_animateur():
    mycursor = get_db().cursor()
    sql = '''SELECT id_adresse, nom_rue, numero_rue FROM adresse ORDER BY nom_rue;'''
    mycursor.execute(sql)
    adresses = mycursor.fetchall()
    return render_template('animateur/add_animateur.html', adresses=adresses)


@app.route('/animateur/add', methods=['POST'])
def valid_add_animateur():
    nom_animateur = request.form.get('nom_animateur')
    prenom_animateur = request.form.get('prenom_animateur')
    telephone_animateur = request.form.get('telephone_animateur')
    disponibilite = 1 if request.form.get('disponibilite') else 0
    salaire = request.form.get('salaire')
    adresse_id = request.form.get('adresse_id')
    mycursor = get_db().cursor()
    tuple_param = (nom_animateur, prenom_animateur, telephone_animateur, disponibilite, salaire, adresse_id)
    sql = '''INSERT INTO animateur(id_animateur, nom_animateur, prenom_animateur, telephone_animateur, disponibilite, salaire, adresse_id)
    VALUES (NULL, %s, %s, %s, %s, %s, %s);'''
    mycursor.execute(sql, tuple_param)
    get_db().commit()
    return redirect('/animateur/show')


@app.route('/animateur/edit', methods=['GET'])
@app.route('/animateur/etat', methods=['GET'])
def etat_animateur():
    mycursor = get_db().cursor()

    sql = '''
    SELECT AVG(salaire) AS moyenne_salaire,
           SUM(salaire) AS somme_salaire,
           COUNT(*) AS nb_animateurs
    FROM animateur;
    '''
    mycursor.execute(sql)
    stats = mycursor.fetchone()

    sql = '''
    SELECT animateur.id_animateur, animateur.nom_animateur, animateur.prenom_animateur,
           animateur.telephone_animateur, animateur.salaire,
           adresse.numero_rue, adresse.nom_rue
    FROM animateur
    JOIN adresse ON animateur.adresse_id = adresse.id_adresse
    WHERE animateur.disponibilite = 1
    ORDER BY animateur.nom_animateur;
    '''
    mycursor.execute(sql)
    disponibles = mycursor.fetchall()

    return render_template('animateur/etat_animateur.html', stats=stats, disponibles=disponibles)


@app.route('/animateur/edit', methods=['POST'])
def valid_edit_animateur():
    id = request.form.get('id')
    nom_animateur = request.form.get('nom_animateur')
    prenom_animateur = request.form.get('prenom_animateur')
    telephone_animateur = request.form.get('telephone_animateur')
    disponibilite = 1 if request.form.get('disponibilite') else 0
    salaire = request.form.get('salaire')
    adresse_id = request.form.get('adresse_id')
    mycursor = get_db().cursor()
    tuple_param = (nom_animateur, prenom_animateur, telephone_animateur, disponibilite, salaire, adresse_id, id)
    sql = '''UPDATE animateur
    SET nom_animateur = %s, prenom_animateur = %s, telephone_animateur = %s, disponibilite = %s, salaire = %s, adresse_id = %s
    WHERE id_animateur=%s;'''
    mycursor.execute(sql, tuple_param)
    get_db().commit()
    return redirect('/animateur/show')


@app.route('/animateur/delete')
def delete_animateur():
    id = request.args.get('id', 0)
    mycursor = get_db().cursor()
    tuple_param = (id,)
    mycursor.execute("DELETE FROM animer WHERE animateur_id=%s;", tuple_param)
    mycursor.execute("DELETE FROM s_occuper WHERE animateur_id=%s;", tuple_param)
    mycursor.execute("DELETE FROM former WHERE animateur_id=%s;", tuple_param)
    mycursor.execute("DELETE FROM travailler WHERE animateur_id=%s;", tuple_param)
    mycursor.execute("DELETE FROM animateur WHERE id_animateur=%s;", tuple_param)
    get_db().commit()
    return redirect('/animateur/show')


# ============== ANIMATION ==============
@app.route('/animation/show')
def show_animation():
    mycursor = get_db().cursor()
    sql = '''SELECT animation.id_animation, animation.nom_animation, animation.nb_places_disponibles,
    animation.date_animation, atelier.nom_atelier, adresse.nom_rue, adresse.numero_rue
    FROM animation
    JOIN atelier ON animation.atelier_id = atelier.id_atelier
    JOIN adresse ON animation.adresse_id = adresse.id_adresse
    ORDER BY animation.date_animation;'''
    mycursor.execute(sql)
    animations = mycursor.fetchall()
    return render_template('animation/show_animation.html', animations=animations)


@app.route('/animation/add', methods=['GET'])
def add_animation():
    mycursor = get_db().cursor()
    sql = '''SELECT id_atelier, nom_atelier FROM atelier ORDER BY nom_atelier;'''
    mycursor.execute(sql)
    ateliers = mycursor.fetchall()
    sql = '''SELECT id_adresse, nom_rue, numero_rue FROM adresse ORDER BY nom_rue;'''
    mycursor.execute(sql)
    adresses = mycursor.fetchall()
    return render_template('animation/add_animation.html', ateliers=ateliers, adresses=adresses)


@app.route('/animation/add', methods=['POST'])
def valid_add_animation():
    nom_animation = request.form.get('nom_animation')
    nb_places_disponibles = request.form.get('nb_places_disponibles')
    date_animation = request.form.get('date_animation')
    atelier_id = request.form.get('atelier_id')
    adresse_id = request.form.get('adresse_id')
    mycursor = get_db().cursor()
    tuple_param = (nom_animation, nb_places_disponibles, date_animation, atelier_id, adresse_id)
    sql = '''INSERT INTO animation(id_animation, nom_animation, nb_places_disponibles, date_animation, atelier_id, adresse_id)
    VALUES (NULL, %s, %s, %s, %s, %s);'''
    mycursor.execute(sql, tuple_param)
    get_db().commit()
    return redirect('/animation/show')


@app.route('/animation/edit', methods=['GET'])
def edit_animation():
    id = request.args.get('id')
    mycursor = get_db().cursor()
    sql = '''SELECT id_animation, nom_animation, nb_places_disponibles, date_animation, atelier_id, adresse_id
    FROM animation
    WHERE id_animation=%s;'''
    mycursor.execute(sql, (id,))
    animation = mycursor.fetchone()
    sql = '''SELECT id_atelier, nom_atelier FROM atelier ORDER BY nom_atelier;'''
    mycursor.execute(sql)
    ateliers = mycursor.fetchall()
    sql = '''SELECT id_adresse, nom_rue, numero_rue FROM adresse ORDER BY nom_rue;'''
    mycursor.execute(sql)
    adresses = mycursor.fetchall()
    return render_template('animation/edit_animation.html', animation=animation, ateliers=ateliers, adresses=adresses)


@app.route('/animation/edit', methods=['POST'])
def valid_edit_animation():
    id = request.form.get('id')
    nom_animation = request.form.get('nom_animation')
    nb_places_disponibles = request.form.get('nb_places_disponibles')
    date_animation = request.form.get('date_animation')
    atelier_id = request.form.get('atelier_id')
    adresse_id = request.form.get('adresse_id')
    mycursor = get_db().cursor()
    tuple_param = (nom_animation, nb_places_disponibles, date_animation, atelier_id, adresse_id, id)
    sql = '''UPDATE animation
    SET nom_animation = %s, nb_places_disponibles = %s, date_animation = %s, atelier_id = %s, adresse_id = %s
    WHERE id_animation=%s;'''
    mycursor.execute(sql, tuple_param)
    get_db().commit()
    return redirect('/animation/show')


@app.route('/animation/delete')
def delete_animation():
    id = request.args.get('id', 0)
    mycursor = get_db().cursor()
    tuple_param = (id,)
    mycursor.execute("DELETE FROM animer WHERE animation_id=%s;", tuple_param)
    mycursor.execute("DELETE FROM participer WHERE animation_id=%s;", tuple_param)
    mycursor.execute("DELETE FROM animation WHERE id_animation=%s;", tuple_param)
    get_db().commit()
    return redirect('/animation/show')


# ============== PARTICIPANT ==============
@app.route('/participant/show', methods=['GET'])
def show_participant():
    mycursor = get_db().cursor()
    sql = ''' SELECT participant.id_participant, participant.prenom_participant, participant.nom_participant,
    participant.adresse_mail_participant, participant.telephone, participant.present,
    adresse.nom_rue, adresse.numero_rue
    FROM participant
    JOIN adresse ON participant.adresse_id= adresse.id_adresse
    ORDER BY participant.id_participant;'''
    mycursor.execute(sql)
    participants = mycursor.fetchall()
    return render_template('participant/show_participant.html', participants=participants)

@app.route('/participant/etat', methods=['GET'])
def etat_participant():
    mycursor = get_db().cursor()
    id = request.args.get('id')
    id_tuple = (id,)
    sql = '''
    SELECT *
    FROM participant
    WHERE id_participant = %s
    ORDER BY nom_participant;
    '''
    mycursor.execute(sql, id_tuple)
    participants = mycursor.fetchone()

    sql = '''
    SELECT adresse.*, ville.*
    FROM adresse
    JOIN ville ON adresse.id_adresse = ville.id_ville
    WHERE id_adresse = %s;
    '''
    mycursor.execute(sql, id_tuple)
    adresses = mycursor.fetchone()
    return render_template('participant/etat_participant.html', participant=participants, adresses=adresses)

@app.route('/participant/add', methods=['GET'])
def add_participant():
    print('''affichage du formulaire pour ajouter un participant''')
    return render_template('participant/add_participant.html')

@app.route('/participant/add', methods=['POST'])
def valid_add_participant():
    print('''ajout du participant''')

    prenom_participant = request.form.get('prenom_participant')
    nom_participant = request.form.get('nom_participant', "null")
    age_participant = request.form.get('age_participant', 0)
    nom_rue = request.form.get('nom_rue', 'null')
    numero_rue = request.form.get('numero_rue', 0)
    nom_ville = request.form.get("nom_ville", "null")
    code_postal = request.form.get("code_postal", "null")
    adresse_mail_participant = request.form.get('adresse_mail_participant', 'null')
    telephone = request.form.get('telephone', "null")
    present = request.form.get('present', 0)
    mycursor = get_db().cursor()

    tuple_param = (nom_rue, numero_rue)
    sql = '''
    INSERT INTO adresse(id_adresse, nom_rue, numero_rue) 
    VALUES (NULL, %s, %s); 
    '''
    mycursor.execute(sql, tuple_param)
    get_db().commit()
    adresse_id = mycursor.lastrowid

    tuple_param = (nom_ville, code_postal)
    sql = '''
    INSERT INTO ville(id_ville, nom_ville, code_postal)
    VALUES (NULL, %s, %s)
    '''
    mycursor.execute(sql, tuple_param)
    get_db().commit()

    tuple_param = (prenom_participant, nom_participant, age_participant, adresse_mail_participant, telephone, present, adresse_id)
    sql = '''
    INSERT INTO participant(id_participant, prenom_participant, nom_participant, age_participant, adresse_mail_participant, telephone, present, adresse_id)
    VALUES (NULL, %s, %s, %s, %s, %s, %s, %s);
          '''
    mycursor.execute(sql, tuple_param)
    get_db().commit()
    return redirect('/participant/show')

@app.route('/participant/edit', methods=['GET'])
def edit_participant():
    print('''affichage du formulaire pour modifier un participant''')
    mycursor = get_db().cursor()
    id = request.args.get('id')
    tuple_param = (id,)

    sql = ''' SELECT *
    FROM participant
    WHERE id_participant=%s;'''

    mycursor.execute(sql, tuple_param)
    participant = mycursor.fetchone()

    sql = '''
    SELECT adresse.*, ville.*
    FROM adresse
    JOIN ville ON adresse.id_adresse = ville.id_ville
    WHERE id_adresse = %s;
    '''

    mycursor.execute(sql, tuple_param)
    adresses = mycursor.fetchone()
    return render_template('participant/edit_participant.html', participant=participant, adresses=adresses)

@app.route('/participant/edit', methods=['POST'])
def valid_edit_participant():
    print('''modification du participant''')
    id = request.form.get('id')
    prenom_participant = request.form.get('prenom_participant')
    nom_participant = request.form.get('nom_participant')
    adresse_mail_participant = request.form.get('adresse_mail_participant')
    telephone = request.form.get('telephone')
    present = request.form.get('present', 0)
    adresse_id = request.form.get('adresse_id')
    mycursor = get_db().cursor()

    tuple_param = (prenom_participant, nom_participant, adresse_mail_participant, telephone, present, adresse_id, id)

    sql = '''UPDATE participant
    SET prenom_participant = %s, nom_participant = %s, adresse_mail_participant = %s, telephone = %s, present = %s, adresse_id = %s
    WHERE id_participant=%s;'''

    mycursor.execute(sql, tuple_param)
    get_db().commit()
    return redirect('/participant/show')

@app.route('/participant/delete')
def delete_participant():
    print('''suppression d'un participant''')
    id = request.args.get('id', 0)
    mycursor = get_db().cursor()
    sql = ''' SELECT adresse_id FROM participant WHERE id_participant=%s;
    '''
    mycursor.execute(sql, (id,))
    adresse_id = mycursor.fetchone()['adresse_id']
    sql = ''' DELETE FROM participer WHERE participant_id=%s; '''
    mycursor.execute(sql, (id,))
    sql = ''' DELETE FROM participant WHERE id_participant=%s; '''
    mycursor.execute(sql, (id,))
    sql = '''
    SELECT (SELECT COUNT(*) FROM participant WHERE adresse_id = %s) +
    (SELECT COUNT(*) FROM animateur WHERE adresse_id = %s) +
    (SELECT COUNT(*) FROM animation WHERE adresse_id = %s) AS nb;
    '''
    mycursor.execute(sql, (adresse_id, adresse_id, adresse_id))
    if mycursor.fetchone()['nb'] == 0:
        sql = '''DELETE FROM se_situer WHERE adresse_id=%s;'''
        mycursor.execute(sql, (adresse_id,))
        sql = '''DELETE FROM adresse WHERE id_adresse=%s;'''
        mycursor.execute(sql, (adresse_id,))

    get_db().commit()
    return redirect('/participant/show')


if __name__ == '__main__':
    app.run(debug=True, port=5000)
