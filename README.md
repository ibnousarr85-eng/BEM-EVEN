\# ÉVÉNEMENTS BEM



\## Présentation



Événements BEM est une application web développée avec Django. Elle permet de consulter les événements organisés à BEM Tech et de s'y inscrire.



\## Technologies utilisées



\- Python

\- Django

\- SQLite

\- HTML / CSS



\## Fonctionnalités



\- Affichage des événements à venir.

\- Consultation des détails d'un événement.

\- Affichage du nombre de places restantes.

\- Inscription des participants avec leur nom et leur adresse e-mail.

\- Interdiction des inscriptions lorsque l'événement est complet.

\- Prévention des inscriptions en double avec la même adresse e-mail.

\- Gestion des événements et des inscriptions depuis l'administration Django.



\## Installation



1\. Installer Python.

2\. Ouvrir un terminal dans le dossier du projet.

3\. Créer un environnement virtuel :



&#x20;  ```bash

&#x20;  py -m venv .venv

&#x20;  ```



4\. Activer l'environnement virtuel sous Windows :



&#x20;  ```powershell

&#x20;  .venv\\Scripts\\activate.bat

&#x20;  ```



5\. Installer les dépendances :



&#x20;  ```bash

&#x20;  py -m pip install -r requirements.txt

&#x20;  ```



6\. Appliquer les migrations :



&#x20;  ```bash

&#x20;  py manage.py migrate

&#x20;  ```



\## Lancement du projet



Exécuter :



```bash

py manage.py runserver

```



Ouvrir ensuite dans le navigateur :



http://127.0.0.1:8000/



\## Administration



Accéder à l'administration Django :



http://127.0.0.1:8000/admin/



Se connecter avec un compte administrateur créé à l'aide de :



```bash

py manage.py createsuperuser

```



\## Auteur



Projet réalisé dans le cadre de l'examen Python - L2 Informatique et Sciences des Données - BEM Tech.

