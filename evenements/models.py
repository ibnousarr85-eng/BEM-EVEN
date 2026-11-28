import uuid
from io import BytesIO

import qrcode

from django.conf import settings
from django.db import models
from django.core.files.base import ContentFile
from django.conf import settings


class Evenement(models.Model):

    CATEGORIES = [
        ('Technologie', 'Technologie'),
        ('Intelligence artificielle', 'Intelligence artificielle'),
        ('CybersÃ©curitÃ©', 'CybersÃ©curitÃ©'),
        ('Data Science', 'Data Science'),
        ('Entrepreneuriat', 'Entrepreneuriat'),
        ('Business et Finance', 'Business et Finance'),
        ('Marketing', 'Marketing'),
        ('Formation', 'Formation'),
        ('Culture', 'Culture'),
        ('Sport', 'Sport'),
        ('CarriÃ¨re', 'CarriÃ¨re'),
        ('Networking', 'Networking'),
    ]

    organisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="evenements_organises"
    )

    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    date = models.DateField()
    lieu = models.CharField(max_length=150)
    places = models.PositiveIntegerField()

    est_payant = models.BooleanField(default=False)

    prix = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        default=0
    )

    categorie = models.CharField(
        max_length=100,
        choices=CATEGORIES,
        default='Technologie'
    )

    image = models.ImageField(
        upload_to='evenements/',
        blank=True,
        null=True
    )

    a_la_une = models.BooleanField(default=False)

    def places_restantes(self):
        return max(0, self.places - self.inscriptions.count())

    def est_complet(self):
        return self.places_restantes() <= 0

    def __str__(self):
        return self.titre


class Inscription(models.Model):

    STATUTS_PAIEMENT = [
        ('gratuit', 'Gratuit'),
        ('en_attente', 'En attente'),
        ('paye', 'PayÃ©'),
        ('echoue', 'Ã‰chouÃ©'),
    ]

    evenement = models.ForeignKey(
        Evenement,
        on_delete=models.CASCADE,
        related_name="inscriptions"
    )

    nom = models.CharField(max_length=100)
    email = models.EmailField()

    montant = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        default=0
    )

    statut_paiement = models.CharField(
        max_length=20,
        choices=STATUTS_PAIEMENT,
        default='en_attente'
    )

    date_paiement = models.DateTimeField(
        null=True,
        blank=True
    )

    reference = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True
    )

    qr_code = models.ImageField(
        upload_to='billets/qr_codes/',
        blank=True,
        null=True
    )

    date_inscription = models.DateTimeField(
        auto_now_add=True
    )

    est_present = models.BooleanField(default=False)

    date_pointage = models.DateTimeField(
        null=True,
        blank=True
    )

    def save(self, *args, **kwargs):

        if not self.reference:
            self.reference = f"BEM-{uuid.uuid4().hex[:10].upper()}"

        super().save(*args, **kwargs)

        if not self.qr_code:

            qr = qrcode.make(self.reference)

            buffer = BytesIO()

            qr.save(buffer, format='PNG')

            self.qr_code.save(
                f"{self.reference}.png",
                ContentFile(buffer.getvalue()),
                save=False
            )

            super().save(update_fields=['qr_code'])

    def __str__(self):
        return f"{self.nom} - {self.evenement.titre}"


    utilisateur = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="inscriptions"
)
