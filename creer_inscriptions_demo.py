import random
import uuid
from django.utils import timezone
from evenements.models import Evenement, Inscription

prenoms = [
    "Amadou", "Fatou", "Moussa", "Aminata", "Ibrahima",
    "Mariama", "Cheikh", "Aissatou", "Mamadou", "Ndeye",
    "Ousmane", "Adama", "Khadija", "Abdoulaye", "Seynabou",
    "Moustapha", "Astou", "Mame", "Alioune", "Rokhaya"
]

noms = [
    "Diop", "Fall", "Sarr", "Ndiaye", "Ba",
    "Sow", "Diallo", "Gueye", "Faye", "Sy",
    "Cisse", "Thiam", "Camara", "Seck", "Kane"
]

evenements = Evenement.objects.annotate(
    nombre=__import__('django.db.models', fromlist=['Count']).Count('inscriptions')
).filter(nombre=0)

total = 0

for evenement in evenements:
    nombre = min(random.randint(5, 8), evenement.places)

    for i in range(nombre):
        nom = f"{random.choice(prenoms)} {random.choice(noms)}"
        email = f"participant.{uuid.uuid4().hex[:10]}@example.test"

        present = (i % 3 == 0)

        inscription = Inscription(
            evenement=evenement,
            nom=nom,
            email=email,
            montant=evenement.prix if evenement.est_payant else 0,
            statut_paiement='en_attente' if evenement.est_payant else 'gratuit',
            est_present=present,
            date_pointage=timezone.now() if present else None
        )

        inscription.save()
        total += 1

    print(f"{evenement.titre} : {nombre} inscriptions créées")

print(f"\nTerminé : {total} nouvelles inscriptions.")
