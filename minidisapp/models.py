from datetime import timedelta
from django.db import models
from decimal import Decimal
from django.contrib.auth.models import User


class Magatzem(models.Model):
    nom = models.CharField(max_length=100)
    adreca = models.TextField(max_length=300)
    capacitat_maxima = models.DecimalField(max_digits=8, decimal_places=2)
    te_cambra_frio = models.BooleanField(default=False)
    responsable = models.CharField(max_length=100)

    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name_plural = 'magatzems'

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
    
class Categoria(models.Model):
    nom = models.CharField(max_length=100)
    descripcio = models.TextField(max_length=200, blank=True)
    requereix_refrigeracio = models.BooleanField(default=False)
    temperatura_maxima = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)

    class Meta:
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.nom
    
class Empleat(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='empleat')
    codi_empleat = models.CharField(max_length=10, unique=True)
    telefon = models.CharField(max_length=15)
    data_alta = models.DateField(auto_now=True)
    magatzem_assignat = models.ForeignKey(Magatzem, on_delete=models.SET_NULL, null=True, blank=True, related_name='empleats')
    carrec = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.user.get_full_name()} {self.codi_empleat}"
    
    class Meta:
        verbose_name_plural = 'empleats'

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

    empleat = models.ForeignKey(
        Empleat,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name= 'albarans_preparats'
    )

    magatzem = models.ForeignKey(
        Magatzem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='albarans'
    )

    data_creacio = models.DateTimeField(auto_now_add=True)
    data_entrega_prevista = models.DateField()
    estat = models.CharField(
        max_length=20,
        choices=Estat.choices,
        default=Estat.PENDENT
    )

    base_imposable = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_iva = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    observacions = models.TextField(blank=True)
    signatura_client = models.CharField(max_length=100, blank=True, null=True)

    def actualitzar_totals(self):
        base = sum(linia.subtotal for linia in self.linies.all())
        total_iva = sum(linia.subtotal * linia.producte.iva for linia in self.linies.all())

        self.base_imposable = base
        self.total_iva = total_iva
        self.total = base + total_iva
        self.save(update_fields=['base_imposable', 'total_iva', 'total'])

    def save(self, *args, **kwargs):
        if not self.data_entrega_prevista:
            # data_creacio is None on first save because auto_now_add applies on DB insert
            from django.utils import timezone
            base_date = self.data_creacio.date() if self.data_creacio else timezone.now().date()
            self.data_entrega_prevista = (base_date + timedelta(days=90))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.numero_albara
    
    class Meta:
        verbose_name_plural = 'albarans'
        ordering = ['-data_creacio']


class Producte(models.Model):
    class Unitats_Mesura(models.TextChoices):
        UNITAT = 'UNITAT', 'Unitat'
        CAIXA = 'CAIXA' , 'Caixa'
        PALET = 'PALET', 'Palet'
        KG = 'KG', 'kg'
        LITRE = 'LITRE', 'Litre'

    codi = models.CharField(max_length= 10, unique=True)
    nom = models.CharField(max_length=150)
    descripcio = models.TextField(max_length=300,blank=True)
    categoria = models.ForeignKey(
        Categoria,
        on_delete = models.CASCADE,
        related_name= 'productes'
    )
    preu_unitari = models.DecimalField(max_digits=10, decimal_places=2)
    unitat_mesura = models.CharField(
        max_length=10, 
        choices=Unitats_Mesura.choices,
        default=Unitats_Mesura.UNITAT
        )
    iva = models.DecimalField(max_digits=3, decimal_places=2)
    es_periple = models.BooleanField(default=False)
    imatge_url = models.CharField(max_length=255, blank=True)
    actiu = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nom} {self.codi}"

    class Meta:
        verbose_name_plural = 'productes'


class LiniaAlbara(models.Model):
    albara = models.ForeignKey(
        Albara,
        on_delete=models.CASCADE,
        related_name='linies'
    )
    
    producte = models.ForeignKey(
        Producte,
        on_delete=models.PROTECT,
        related_name='linies_albara',
        null=True,
        blank=True
    )

    quantitat = models.IntegerField()
    preu_unitari = models.DecimalField(max_digits=10, decimal_places=2)
    descompte_percentatge = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.CharField(max_length=200, blank=True)

    def save(self, *args, **kwargs):
        self.preu_unitari = self.producte.preu_unitari
        # Ensure calculation is done with Decimals
        quantitat_dec = Decimal(self.quantitat)
        descompte_factor = Decimal(1) - (self.descompte_percentatge / Decimal(100))
        self.subtotal = quantitat_dec * self.preu_unitari * descompte_factor
        super().save(*args, **kwargs)
        self.albara.actualitzar_totals()

    def __str__(self):
        return f"{self.producte.nom} x ({self.quantitat})"
    
    class Meta:
        verbose_name_plural = 'linies albara'
    

class StockMagatzem(models.Model):
    producte = models.ForeignKey(Producte, on_delete=models.CASCADE, related_name='stocks')
    magatzem = models.ForeignKey(Magatzem, on_delete=models.CASCADE, related_name='stocks')
    quantitat = models.DecimalField(max_digits=15, decimal_places=2,default=0)
    data_ultima_entrada = models.DateField(null=True, blank=True)
    ubicacio = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.producte.nom} @ {self.magatzem.nom}: {self.quantitat}"
    
    # Property hace que un metodo se comporte como un atributo, se accede como un atributo, pero tiene logica detras :O
    @property
    def stock_bajo(self):
        return self.quantitat < 10


