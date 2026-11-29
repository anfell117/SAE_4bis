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
def edit_animateur():
    id = request.args.get('id')
    mycursor = get_db().cursor()
    sql = '''SELECT id_animateur, nom_animateur, prenom_animateur, telephone_animateur, disponibilite, salaire, adresse_id
    FROM animateur
    WHERE id_animateur=%s;'''
    mycursor.execute(sql, (id,))
    animateur = mycursor.fetchone()
    sql = '''SELECT id_adresse, nom_rue, numero_rue FROM adresse ORDER BY nom_rue;'''
    mycursor.execute(sql)
    adresses = mycursor.fetchall()
    return render_template('animateur/edit_animateur.html', animateur=animateur, adresses=adresses)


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
    sql = '''SELECT animation.id_animation, animation.nom_animation,
    animation.nb_places_disponibles, animation.date_animation, animation.prix_animation,
    atelier.nom_atelier, adresse.nom_rue, adresse.numero_rue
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
    prix_animation = request.form.get('prix_animation')
    mycursor = get_db().cursor()
    tuple_param = (nom_animation, nb_places_disponibles, date_animation, atelier_id, adresse_id, prix_animation)
    sql = '''INSERT INTO animation(id_animation, nom_animation, nb_places_disponibles,
    date_animation, atelier_id, adresse_id, prix_animation)
    VALUES (NULL, %s, %s, %s, %s, %s, %s);'''
    mycursor.execute(sql, tuple_param)
    get_db().commit()
    return redirect('/animation/show')


@app.route('/animation/edit', methods=['GET'])
def edit_animation():
    id = request.args.get('id')
    mycursor = get_db().cursor()
    sql = '''SELECT id_animation, nom_animation, nb_places_disponibles,
    date_animation, atelier_id, adresse_id, prix_animation
    FROM animation WHERE id_animation=%s;'''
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
    prix_animation = request.form.get('prix_animation')
    mycursor = get_db().cursor()
    tuple_param = (nom_animation, nb_places_disponibles, date_animation, atelier_id, adresse_id, prix_animation, id)
    sql = '''UPDATE animation
    SET nom_animation = %s, nb_places_disponibles = %s, date_animation = %s,
    atelier_id = %s, adresse_id = %s, prix_animation = %s
    WHERE id_animation=%s;'''
    mycursor.execute(sql, tuple_param)
    get_db().commit()
    return redirect('/animation/show')


@app.route('/animation/etat', methods=['GET'])
def etat_animation():
    mycursor = get_db().cursor()
    sql = '''SELECT COUNT(*) AS nb_animations,
    SUM(nb_places_disponibles) AS total_places,
    AVG(prix_animation) AS prix_moyen
    FROM animation;'''
    mycursor.execute(sql)
    stats = mycursor.fetchone()
    sql = '''SELECT animation.id_animation, animation.nom_animation,
    animation.nb_places_disponibles, animation.date_animation, animation.prix_animation,
    atelier.nom_atelier, adresse.numero_rue, adresse.nom_rue
    FROM animation
    JOIN atelier ON animation.atelier_id = atelier.id_atelier
    JOIN adresse ON animation.adresse_id = adresse.id_adresse
    WHERE animation.nb_places_disponibles > 0
    ORDER BY animation.date_animation;'''
    mycursor.execute(sql)
    disponibles = mycursor.fetchall()
    return render_template('animation/etat_animation.html', stats=stats, disponibles=disponibles)


@app.route('/animation/delete')
def delete_animation():
    id = request.args.get('id', 0)
    mycursor = get_db().cursor()
    tuple_param = (id,)
    mycursor.execute('DELETE FROM animer WHERE animation_id=%s;', tuple_param)
    mycursor.execute('DELETE FROM participer WHERE animation_id=%s;', tuple_param)
    mycursor.execute('DELETE FROM animation WHERE id_animation=%s;', tuple_param)
    get_db().commit()
    return redirect('/animation/show')



# ============== PARTICIPANT ==============
@app.route('/participant/show', methods=['GET'])
def show_participant():
    print('''affichage du formulaire voir la page sur les participants''')
    mycursor = get_db().cursor()
    sql = ''' 
    SELECT participant.id_participant, participant.prenom_participant, participant.nom_participant,
    participant.adresse_mail_participant, participant.telephone, participant.present,
    adresse.nom_rue, adresse.numero_rue
    FROM participant
    JOIN adresse ON participant.adresse_id= adresse.id_adresse
    ORDER BY participant.id_participant;
    '''
    mycursor.execute(sql)
    participants = mycursor.fetchall()
    return render_template('participant/show_participant.html', participants=participants)


@app.route('/participant/etat', methods=['GET'])
def etat_participant():
    print('''affichage du formulaire pour voir l'état un participant''')
    mycursor = get_db().cursor()
    id = request.args.get('id')

    sql = '''
    SELECT *
    FROM participant
    WHERE id_participant = %s;
    '''
    mycursor.execute(sql, (id,))
    participant = mycursor.fetchone()

    # adresse + ville du participant (jointure via se_situer)
    sql = '''
    SELECT adresse.nom_rue, adresse.numero_rue, ville.nom_ville, ville.code_postal
    FROM participant
    JOIN adresse ON participant.adresse_id = adresse.id_adresse
    JOIN se_situer ON adresse.id_adresse = se_situer.adresse_id
    JOIN ville ON se_situer.ville_id = ville.id_ville
    WHERE participant.id_participant = %s;
    '''
    mycursor.execute(sql, (id,))
    adresses = mycursor.fetchone()

    # agrégations : nombre d'animations, d'ateliers différents, première et dernière date
    sql = '''
    SELECT COUNT(animation.id_animation) AS nb_animations,
           COUNT(DISTINCT animation.atelier_id) AS nb_ateliers,
           MIN(animation.date_animation) AS premiere_animation,
           MAX(animation.date_animation) AS derniere_animation
    FROM participer
    JOIN animation ON participer.animation_id = animation.id_animation
    WHERE participer.participant_id = %s;
    '''
    mycursor.execute(sql, (id,))
    stats = mycursor.fetchone()

    # liste des animations suivies, avec leur atelier et les notes données
    sql = '''
    SELECT animation.nom_animation, animation.date_animation, atelier.nom_atelier,
           participer.note_animateur, participer.note_atelier
    FROM participer
    JOIN animation ON participer.animation_id = animation.id_animation
    JOIN atelier ON animation.atelier_id = atelier.id_atelier
    WHERE participer.participant_id = %s
    ORDER BY animation.date_animation DESC;
    '''
    mycursor.execute(sql, (id,))
    animations = mycursor.fetchall()
    return render_template('participant/etat_participant.html', participant=participant, adresses=adresses, stats=stats, animations=animations)


@app.route('/participant/etat_global', methods=['GET'])
def etat_global_participant():
    print('''affichage de l'état global : nombre d'animations par participant''')
    mycursor = get_db().cursor()
    sql = '''
    SELECT participant.id_participant, participant.nom_participant, participant.prenom_participant, COUNT(participer.animation_id) AS nb_animations
    FROM participant
    LEFT JOIN participer ON participant.id_participant = participer.participant_id
    GROUP BY participant.id_participant, participant.nom_participant, participant.prenom_participant
    ORDER BY nb_animations DESC, participant.nom_participant;
    '''
    mycursor.execute(sql)
    participants = mycursor.fetchall()
    return render_template('participant/etat_global_participant.html', participants=participants)


@app.route('/participant/add', methods=['GET'])
def add_participant():
    print('''affichage du formulaire pour ajouter un participant''')
    mycursor = get_db().cursor()

    sql = '''
    SELECT id_ville, nom_ville, code_postal
    FROM ville
    ORDER BY nom_ville;
    '''

    mycursor.execute(sql)
    villes = mycursor.fetchall()
    return render_template('participant/add_participant.html', villes=villes)

@app.route('/participant/add', methods=['POST'])
def valid_add_participant():
    print('''ajout du participant''')

    prenom_participant = request.form.get('prenom_participant')
    nom_participant = request.form.get('nom_participant', "null")
    age_participant = request.form.get('age_participant', 0)
    if int(age_participant) < 0: age_participant = 0 # Empêche l'utilisateur de mettre des entiers plus bas que 0 tels que -1, -2...
    nom_rue = request.form.get('nom_rue', 'null')
    numero_rue = request.form.get('numero_rue', 0)
    id_ville = request.form.get("id_ville", 0)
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
    adresse_id = mycursor.lastrowid # Permet d'obtenir le dernier identifiant de la rangée d'un tableau SQL

    tuple_param = (adresse_id, id_ville)
    sql = '''
    INSERT INTO se_situer
    VALUES (%s, %s)
    '''
    mycursor.execute(sql, tuple_param)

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

    sql = '''
    SELECT *
    FROM participant
    WHERE id_participant=%s;
    '''
    mycursor.execute(sql, (id,))
    participant = mycursor.fetchone()

    # rue, numéro et id de la ville de CE participant (une seule ligne)
    sql = '''
    SELECT adresse.nom_rue, adresse.numero_rue, se_situer.ville_id
    FROM adresse
    JOIN se_situer ON adresse.id_adresse = se_situer.adresse_id
    WHERE adresse.id_adresse = %s;
    '''
    mycursor.execute(sql, (participant['adresse_id'],))
    adresses = mycursor.fetchone()

    # toutes les villes pour la liste déroulante
    sql = '''
    SELECT id_ville, nom_ville
    FROM ville
    ORDER BY nom_ville;
    '''
    mycursor.execute(sql)
    villes = mycursor.fetchall()
    return render_template('participant/edit_participant.html', participant=participant, adresses=adresses, villes=villes)


@app.route('/participant/edit', methods=['POST'])
def valid_edit_participant():
    print('''modification du participant''')
    id = request.form.get('id')
    prenom_participant = request.form.get('prenom_participant')
    nom_participant = request.form.get('nom_participant')
    age_participant = request.form.get('age_participant')
    adresse_mail_participant = request.form.get('adresse_mail_participant')
    telephone = request.form.get('telephone')
    nom_rue = request.form.get('nom_rue')
    numero_rue = request.form.get('numero_rue')
    id_ville = request.form.get('id_ville')
    mycursor = get_db().cursor()

    sql = ''' SELECT adresse_id FROM participant WHERE id_participant=%s; '''
    mycursor.execute(sql, (id,))
    adresse_id = mycursor.fetchone()['adresse_id']

    tuple_param = (prenom_participant, nom_participant, age_participant, adresse_mail_participant, telephone, id)
    sql = '''
    UPDATE participant
    SET prenom_participant = %s, nom_participant = %s, age_participant = %s, adresse_mail_participant = %s, telephone = %s
    WHERE id_participant=%s;
    '''
    mycursor.execute(sql, tuple_param)

    # l'adresse est propre à ce participant : on peut la modifier sans toucher les autres
    sql = '''
    UPDATE adresse
    SET nom_rue = %s, numero_rue = %s
    WHERE id_adresse=%s;
    '''
    mycursor.execute(sql, (nom_rue, numero_rue, adresse_id))

    sql = '''
    UPDATE se_situer
    SET ville_id = %s
    WHERE adresse_id=%s;
    '''
    mycursor.execute(sql, (id_ville, adresse_id))

    get_db().commit()
    return redirect('/participant/show')


@app.route('/participant/delete')
def delete_participant():
    print('''suppression d'un participant''')
    id = request.args.get('id', 0)
    mycursor = get_db().cursor()
    sql = ''' SELECT adresse_id FROM participant WHERE id_participant=%s; ''' # Retrouve l'adresse dans lequel le participant choisi se trouve
    mycursor.execute(sql, (id,))
    adresse_id = mycursor.fetchone()['adresse_id'] # Peut être réutilisé pour supprimer toute ligne liée à l'adresse du participant
    sql = ''' DELETE FROM participer WHERE participant_id=%s; '''
    mycursor.execute(sql, (id,))
    sql = ''' DELETE FROM participant WHERE id_participant=%s; '''
    mycursor.execute(sql, (id,))
    sql = '''DELETE FROM se_situer WHERE adresse_id=%s;'''
    mycursor.execute(sql, (adresse_id,))
    sql = '''DELETE FROM adresse WHERE id_adresse=%s;'''
    mycursor.execute(sql, (adresse_id,))

    get_db().commit()
    return redirect('/participant/show')


if __name__ == '__main__':
    app.run(debug=True, port=5000)
