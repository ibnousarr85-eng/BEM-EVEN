from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q, Count, Sum
from django.contrib.auth.decorators import login_required

from .models import Evenement, Inscription
from .forms import InscriptionForm


def accueil(request):

    evenements_a_venir = Evenement.objects.filter(
        date__gte=timezone.localdate()
    ).order_by('date')

    recherche = request.GET.get('q', '').strip()

    if recherche:
        evenements_a_venir = evenements_a_venir.filter(
            Q(titre__icontains=recherche) |
            Q(lieu__icontains=recherche) |
            Q(description__icontains=recherche)
        )

    categorie = request.GET.get('categorie', '').strip()

    if categorie:
        evenements_a_venir = evenements_a_venir.filter(
            categorie=categorie
        )

    evenements_vedettes = evenements_a_venir.filter(
        a_la_une=True
    )[:3]

    tous_les_evenements = Evenement.objects.filter(
        date__gte=timezone.localdate()
    )

    total_evenements = tous_les_evenements.count()

    total_participants = sum(
        evenement.inscriptions.count()
        for evenement in tous_les_evenements
    )

    total_places = sum(
        evenement.places
        for evenement in tous_les_evenements
    )

    places_disponibles = sum(
        evenement.places_restantes()
        for evenement in tous_les_evenements
    )

    context = {
        'evenements': evenements_a_venir,
        'evenements_vedettes': evenements_vedettes,
        'categories': Evenement.CATEGORIES,
        'recherche': recherche,
        'categorie_selectionnee': categorie,
        'total_evenements': total_evenements,
        'total_participants': total_participants,
        'total_places': total_places,
        'places_disponibles': places_disponibles,
    }

    return render(
        request,
        'evenements/accueil.html',
        context
    )



def detail_evenement(request, id):
    evenement = get_object_or_404(Evenement, id=id)

    inscriptions = evenement.inscriptions.all()

    if request.method == 'POST':

        if evenement.est_complet():
            messages.error(
                request,
                "Cet événement est complet."
            )
            form = None

        else:
            form = InscriptionForm(request.POST)

            if form.is_valid():

                email = form.cleaned_data['email']

                existe = evenement.inscriptions.filter(
                    email__iexact=email
                ).exists()

                if existe:
                    form.add_error(
                        'email',
                        "Cette adresse e-mail est déjà inscrite à cet événement."
                    )

                else:
                    inscription = form.save(commit=False)
                    inscription.evenement = evenement

                    # Associer l'inscription au compte connecté
                    if request.user.is_authenticated:
                        inscription.utilisateur = request.user

                    if evenement.est_payant:
                        inscription.montant = evenement.prix
                        inscription.statut_paiement = 'en_attente'
                    else:
                        inscription.montant = 0
                        inscription.statut_paiement = 'gratuit'

                    inscription.save()

                    if evenement.est_payant:
                        messages.info(
                            request,
                            "Votre inscription est enregistrée. "
                            "Votre paiement reste à effectuer."
                        )
                    else:
                        messages.success(
                            request,
                            "Votre inscription gratuite est confirmée."
                        )

                    return redirect(
                        'billet',
                        reference=inscription.reference
                    )

    else:
        form = (
            InscriptionForm()
            if not evenement.est_complet()
            else None
        )

    return render(
        request,
        'evenements/detail.html',
        {
            'evenement': evenement,
            'inscriptions': inscriptions,
            'form': form
        }
    )


def billet(request, reference):

    inscription = get_object_or_404(
        Inscription,
        reference=reference
    )

    return render(
        request,
        'evenements/billet.html',
        {
            'inscription': inscription,
            'evenement': inscription.evenement
        }
    )


@staff_member_required
def controle_billets(request):

    inscription = None
    reference = ''
    resultat = ''

    if request.method == 'POST':

        reference = request.POST.get(
            'reference', ''
        ).strip().upper()

        inscription = Inscription.objects.filter(
            reference__iexact=reference
        ).first()

        if not inscription:
            resultat = 'introuvable'

        elif inscription.statut_paiement not in ['gratuit', 'paye']:
            resultat = 'paiement_non_confirme'

        elif inscription.est_present:
            resultat = 'deja_utilise'

        else:
            inscription.est_present = True
            inscription.date_pointage = timezone.now()

            inscription.save(
                update_fields=[
                    'est_present',
                    'date_pointage'
                ]
            )

            resultat = 'valide'

    else:

        reference = request.GET.get(
            'reference', ''
        ).strip().upper()

        if reference:
            inscription = Inscription.objects.filter(
                reference__iexact=reference
            ).first()

            if not inscription:
                resultat = 'introuvable'

            elif inscription.statut_paiement not in ['gratuit', 'paye']:
                resultat = 'paiement_non_confirme'

            elif inscription.est_present:
                resultat = 'deja_utilise'

            else:
                resultat = 'a_verifier'

    return render(
        request,
        'evenements/controle_billets.html',
        {
            'inscription': inscription,
            'reference': reference,
            'resultat': resultat,
        }
    )


@staff_member_required
def tableau_de_bord(request):

    # STATISTIQUES GENERALES

    total_billets = Inscription.objects.count()

    total_presents = Inscription.objects.filter(
        est_present=True
    ).count()

    total_attendus = total_billets - total_presents

    taux_presence = (
        round((total_presents / total_billets) * 100, 1)
        if total_billets > 0
        else 0
    )

    # STATISTIQUES FINANCIERES

    statistiques_financieres = Inscription.objects.aggregate(
        chiffre_affaires=Sum(
            'montant',
            filter=Q(statut_paiement='paye')
        ),
        billets_payes=Count(
            'id',
            filter=Q(statut_paiement='paye')
        ),
        paiements_en_attente=Count(
            'id',
            filter=Q(statut_paiement='en_attente')
        ),
        montant_en_attente=Sum(
            'montant',
            filter=Q(statut_paiement='en_attente')
        )
    )

    chiffre_affaires = statistiques_financieres['chiffre_affaires'] or 0
    billets_payes = statistiques_financieres['billets_payes']
    paiements_en_attente = statistiques_financieres['paiements_en_attente']
    montant_en_attente = statistiques_financieres['montant_en_attente'] or 0

    # STATISTIQUES PAR EVENEMENT

    evenements = Evenement.objects.annotate(

        nombre_inscriptions=Count('inscriptions'),

        nombre_presents=Count(
            'inscriptions',
            filter=Q(inscriptions__est_present=True)
        ),

        nombre_billets_payes=Count(
            'inscriptions',
            filter=Q(inscriptions__statut_paiement='paye')
        ),

        revenu_total=Sum(
            'inscriptions__montant',
            filter=Q(inscriptions__statut_paiement='paye')
        ),

        revenu_en_attente=Sum(
            'inscriptions__montant',
            filter=Q(inscriptions__statut_paiement='en_attente')
        ),

        nombre_paiements_attente=Count(
            'inscriptions',
            filter=Q(inscriptions__statut_paiement='en_attente')
        )

    ).order_by('date')

    for evenement in evenements:

        evenement.nombre_attendus = (
            evenement.nombre_inscriptions
            - evenement.nombre_presents
        )

        evenement.places_disponibles = max(
            0,
            evenement.places - evenement.nombre_inscriptions
        )

        evenement.taux_presence = (
            round(
                evenement.nombre_presents
                / evenement.nombre_inscriptions * 100,
                1
            )
            if evenement.nombre_inscriptions > 0
            else 0
        )

        evenement.revenu_total = evenement.revenu_total or 0
        evenement.revenu_en_attente = evenement.revenu_en_attente or 0

    # DONNEES DES GRAPHIQUES
    # On affiche uniquement les événements ayant des inscriptions.

    evenements_avec_inscriptions = [
        evenement
        for evenement in evenements
        if evenement.nombre_inscriptions > 0
    ]

    labels_graphiques = [
        evenement.titre
        for evenement in evenements_avec_inscriptions
    ]

    revenus_payes_graphiques = [
        float(evenement.revenu_total)
        for evenement in evenements_avec_inscriptions
    ]

    revenus_attente_graphiques = [
        float(evenement.revenu_en_attente)
        for evenement in evenements_avec_inscriptions
    ]

    context = {

        'total_billets': total_billets,
        'total_presents': total_presents,
        'total_attendus': total_attendus,
        'taux_presence': taux_presence,

        'chiffre_affaires': chiffre_affaires,
        'billets_payes': billets_payes,
        'paiements_en_attente': paiements_en_attente,
        'montant_en_attente': montant_en_attente,

        'evenements': evenements,

        'labels_graphiques': labels_graphiques,
        'revenus_payes_graphiques': revenus_payes_graphiques,
        'revenus_attente_graphiques': revenus_attente_graphiques,

    }

    return render(
        request,
        'evenements/tableau_de_bord.html',
        context
    )

@login_required
def espace_organisateur(request):

    # Un administrateur doit utiliser son tableau de bord
    if request.user.is_staff:
        return redirect('tableau_de_bord')

    evenements = Evenement.objects.filter(
        organisateur=request.user
    ).annotate(
        nombre_inscriptions=Count('inscriptions'),
        nombre_presents=Count(
            'inscriptions',
            filter=Q(inscriptions__est_present=True)
        ),
        revenus=Sum(
            'inscriptions__montant',
            filter=Q(inscriptions__statut_paiement='paye')
        ),
        paiements_attente=Sum(
            'inscriptions__montant',
            filter=Q(inscriptions__statut_paiement='en_attente')
        )
    ).order_by('-date')

    inscriptions = Inscription.objects.filter(
        evenement__organisateur=request.user
    )

    statistiques = inscriptions.aggregate(
        total=Count('id'),
        presents=Count('id', filter=Q(est_present=True)),
        chiffre_affaires=Sum(
            'montant',
            filter=Q(statut_paiement='paye')
        ),
        attente=Sum(
            'montant',
            filter=Q(statut_paiement='en_attente')
        )
    )

    context = {
        'evenements': evenements,
        'total_evenements': evenements.count(),
        'total_inscriptions': statistiques['total'] or 0,
        'total_presents': statistiques['presents'] or 0,
        'chiffre_affaires': statistiques['chiffre_affaires'] or 0,
        'montant_attente': statistiques['attente'] or 0,
    }

    return render(
        request,
        'evenements/espace_organisateur.html',
        context
    )

@login_required
def espace_participant(request):
    inscriptions = Inscription.objects.filter(
        utilisateur=request.user
    ).select_related('evenement').order_by('-date_inscription')

    total_inscriptions = inscriptions.count()

    billets_payes = inscriptions.filter(
        statut_paiement='paye'
    ).count()

    paiements_attente = inscriptions.filter(
        statut_paiement='en_attente'
    ).count()

    billets_gratuits = inscriptions.filter(
        statut_paiement='gratuit'
    ).count()

    context = {
        'inscriptions': inscriptions,
        'total_inscriptions': total_inscriptions,
        'billets_payes': billets_payes,
        'paiements_attente': paiements_attente,
        'billets_gratuits': billets_gratuits,
    }

    return render(
        request,
        'evenements/espace_participant.html',
        context
    )
