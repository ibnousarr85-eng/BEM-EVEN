from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.shortcuts import render, redirect
from django.urls import path
from django.utils import timezone

from .models import Evenement, Inscription

User = get_user_model()


class InscriptionInline(admin.TabularInline):
    model = Inscription
    extra = 0

    fields = [
        'nom', 'email', 'montant', 'statut_paiement',
        'reference', 'qr_code', 'date_inscription',
        'date_paiement', 'est_present',
    ]

    readonly_fields = [
        'reference', 'qr_code', 'date_inscription',
        'date_paiement',
    ]


@admin.register(Evenement)
class EvenementAdmin(admin.ModelAdmin):

    list_display = [
        'titre',
        'organisateur',
        'categorie',
        'date',
        'lieu',
        'places',
        'afficher_tarif',
        'a_la_une',
    ]

    list_filter = [
        'categorie',
        'date',
        'a_la_une',
        'est_payant',
        'organisateur',
    ]

    search_fields = [
        'titre',
        'lieu',
        'description',
        'organisateur__username',
    ]

    list_editable = ['a_la_une']
    inlines = [InscriptionInline]

    # Page personnalisée de gestion des organisateurs
    def get_urls(self):
        urls = super().get_urls()

        urls_personnalisees = [
            path(
                'affectations-organisateurs/',
                self.admin_site.admin_view(
                    self.affectations_organisateurs
                ),
                name='affectations_organisateurs',
            ),
        ]

        return urls_personnalisees + urls

    def affectations_organisateurs(self, request):

        organisateurs = User.objects.filter(
            is_staff=False,
            is_superuser=False
        ).order_by('username')

        evenements = Evenement.objects.select_related(
            'organisateur'
        ).order_by('date')

        if request.method == 'POST':

            organisateur_id = request.POST.get('organisateur')

            evenement_ids = request.POST.getlist('evenements')

            if not evenement_ids:
                self.message_user(
                    request,
                    "Sélectionne au moins un événement.",
                    messages.WARNING
                )
                return redirect(request.path)

            if organisateur_id:
                try:
                    organisateur = organisateurs.get(
                        pk=organisateur_id
                    )
                except User.DoesNotExist:
                    self.message_user(
                        request,
                        "Organisateur introuvable.",
                        messages.ERROR
                    )
                    return redirect(request.path)
            else:
                organisateur = None

            nombre = Evenement.objects.filter(
                pk__in=evenement_ids
            ).update(organisateur=organisateur)

            if organisateur:
                message = (
                    f"{nombre} événement(s) attribué(s) à "
                    f"{organisateur.username}."
                )
            else:
                message = (
                    f"{nombre} événement(s) retiré(s) de leur "
                    "organisateur."
                )

            self.message_user(
                request,
                message,
                messages.SUCCESS
            )

            return redirect(request.path)

        context = {
            **self.admin_site.each_context(request),
            'title': 'Gestion des organisateurs',
            'organisateurs': organisateurs,
            'evenements': evenements,
            'opts': self.model._meta,
        }

        return render(
            request,
            'admin/evenements/affectations_organisateurs.html',
            context
        )

    @admin.display(description='Tarif')
    def afficher_tarif(self, obj):
        return (
            f"{obj.prix} FCFA"
            if obj.est_payant
            else "Gratuit"
        )


@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):

    list_display = [
        'nom', 'email', 'evenement', 'montant',
        'statut_paiement', 'reference', 'est_present',
        'date_inscription', 'date_paiement',
    ]

    search_fields = [
        'nom', 'email', 'reference', 'evenement__titre',
    ]

    list_filter = [
        'statut_paiement', 'est_present',
        'date_inscription', 'date_paiement', 'evenement',
    ]

    readonly_fields = [
        'reference', 'qr_code', 'date_inscription',
        'date_pointage',
    ]

    actions = ['confirmer_paiements', 'remettre_en_attente']

    @admin.action(description="Confirmer les paiements sélectionnés")
    def confirmer_paiements(self, request, queryset):
        nombre = 0

        for inscription in queryset:
            if inscription.statut_paiement == 'en_attente':
                if inscription.evenement.est_payant:
                    inscription.statut_paiement = 'paye'
                    inscription.date_paiement = timezone.now()

                    inscription.save(
                        update_fields=[
                            'statut_paiement',
                            'date_paiement'
                        ]
                    )

                    nombre += 1

        self.message_user(
            request,
            f"{nombre} paiement(s) confirmé(s).",
            messages.SUCCESS
        )

    @admin.action(description="Remettre les paiements en attente")
    def remettre_en_attente(self, request, queryset):

        nombre = queryset.filter(
            statut_paiement='paye'
        ).update(
            statut_paiement='en_attente',
            date_paiement=None,
        )

        self.message_user(
            request,
            f"{nombre} paiement(s) remis en attente.",
            messages.WARNING
        )
admin.site.index_template = 'admin/custom_index.html'
