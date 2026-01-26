from django.db import models
from decimal import Decimal

class Client(models.Model):
    codi_client = models.CharField(max_length=10, unique=True)  # CLI001, etc.
    nom_comercial = models.CharField(max_length=100)
    cif = models.CharField(max_length=20)
    persona_contacte = models.CharField(max_length=100)
    telefon = models.CharField(max_length=20)
    email = models.EmailField()
    adreca_entrega = models.CharField(max_length=200)
    poblacio = models.CharField(max_length=100)
    codi_postal = models.CharField(max_length=10)
    actiu = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nom_comercial} ({self.codi_client})"


class Albara(models.Model):
    class Estat(models.TextChoices):
        PENDENT = 'PENDENT', 'Pendent'
        EN_PREPARACIO = 'EN_PREPARACIO', 'En preparació'
        ENVIAT = 'ENVIAT', 'Enviat'
        ENTREGAT = 'ENTREGAT', 'Entregat'
        CANCELAT = 'CANCELAT', 'Cancel·lat'

    numero_albara = models.CharField(max_length=20, unique=True)  # COM-2024-001
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='albarans'
    )
    data_creacio = models.DateTimeField(auto_now_add=True)
    data_entrega_prevista = models.DateField()
    estat = models.CharField(
        max_length=20,
        choices=Estat.choices,
        default=Estat.PENDENT
    )
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    observacions = models.TextField(blank=True)

    def __str__(self):
        return self.numero_albara


class LiniaAlbara(models.Model):
    albara = models.ForeignKey(
        Albara,
        on_delete=models.CASCADE,
        related_name='linies'
    )
    nom_producte = models.CharField(max_length=100)
    quantitat = models.IntegerField()
    preu_unitari = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.CharField(max_length=200, blank=True)

    def save(self, *args, **kwargs):
        # Calculamos el subtotal antes de guardar: cantidad × precio unitario
        self.subtotal = Decimal(self.quantitat) * self.preu_unitari
        super().save(*args, **kwargs)
        # Después de guardar la línea, actualizamos el total del albarán
        self._actualitzar_total_albara()

    def _actualitzar_total_albara(self):
        total = self.albara.linies.aggregate(
            total=models.Sum('subtotal')
        )['total'] or Decimal('0.00')
        self.albara.total = total
        self.albara.save(update_fields=['total'])

    def __str__(self):
        return f"{self.nom_producte} ({self.quantitat})"
