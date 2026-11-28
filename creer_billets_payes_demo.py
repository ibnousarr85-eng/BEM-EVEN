import uuid
from django.utils import timezone
from evenements.models import Evenement, Inscription

titres = [
    "Conférence sur l'Intelligence Artificielle",
    "Cybersecurity Challenge 2026",
    "Data Science & Analytics Summit",
    "Finance & Investment Day",
    "Python & Django Masterclass",
]

prenoms = ["Amadou", "Fatou", "Moussa", "Aminata", "Ibrahima",
           "Mariama", "Cheikh", "Aissatou", "Ousmane", "Adama"]

noms = ["Diop", "Fall", "Sarr", "Ndiaye", "Ba",
        "Sow", "Diallo", "Gueye", "Faye", "Sy"]

total = 0

for titre in titres:
    evenement = Evenement.objects.get(titre=titre)

    deja_payes = evenement.inscriptions.filter(
        statut_paiement='paye'
    ).count()

    a_creer = max(0, 2 - deja_payes)

    for i in range(a_creer):
        inscription = Inscription(
            evenement=evenement,
            nom=f"{prenoms[(total+i) % len(prenoms)]} {noms[(total+i) % len(noms)]}",
            email=f"demo.{uuid.uuid4().hex[:10]}@example.test",
            montant=evenement.prix,
            statut_paiement='paye',
            date_paiement=timezone.now(),
            est_present=False
        )
        inscription.save()
        total += 1

    print(f"{titre} : {evenement.inscriptions.filter(statut_paiement='paye').count()} billets payés")

print(f"\n{total} nouveaux billets payés de démonstration créés.")
