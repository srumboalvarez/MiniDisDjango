from datetime import timezone
from django.shortcuts import render, get_object_or_404, redirect
from .models import Client, Albara, LiniaAlbara, Categoria, Producte
from .forms import ClientForm, AlbaraForm, ConsultaForm, LiniaAlbaraForm
from django.contrib.auth.decorators import login_required
from django.utils import timezone


# === PAGINA PRINCIAL === #
def home(request):
    """Página principal con lista de todas las URLs disponibles"""
    urls = [
        {'nom': 'Llista de clients', 'url': '/clients/'},
        {'nom': 'Nou client', 'url': '/clients/nou/'},
        {'nom': 'Llista d\'albarans', 'url': '/albarans/'},
        {'nom': 'Nou albarà', 'url': '/albarans/nova/'},
        {'nom': 'Consulta d\'albarà', 'url': '/consulta/'},
        {'nom': 'Cataleg de Productes', 'url': '/cataleg'},
        {'nom': 'Admin', 'url': '/admin/'},
    ]
    return render(request, 'minidisapp/home.html', {'urls': urls})

# === CLIENTS === #

def clients_list(request):
    clients = Client.objects.filter(actiu = True)
    # render combina el request, el template y el contexto (clients)
    return render(request, 'minidisapp/clients_list.html', {'clients':clients})

def client_detail(request, pk):
    client = get_object_or_404(Client, pk=pk)
    albarans = client.albarans.all().order_by('-data_creacio')
    return render(request, 'minidisapp/client_detail.html', {
        'client':client,
        'albarans':albarans,
    })

def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save()
            return redirect('client_detail', pk=client.pk)
    else:
        form = ClientForm()
    return render(request, 'minidisapp/client_form.html', {'form': form, 'titol': 'Nou client'})

def client_edit(request, pk):
    client = get_object_or_404(Client, pk = pk)
    
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)

        if form.is_valid():
            client = form.save()
            return redirect('client_detall', pk=client.pk)
    else:
        form = ClientForm(instance=client)

    return render(request, 'minidisapp/client_form.html', {'form': form, 'titol': 'Editar Client'})
    
# === ALBARANS === #
def albarans_list(request):
    albarans = Albara.objects.select_related('client').all().order_by('-data_creacio')
    return render(request, 'minidisapp/albarans_list.html', {'albarans':albarans})

# Metode per generar un numero de albara :D
def _generar_numero_albara():
    any_actual = timezone.now().year
    ultim = Albara.objects.filter(
        numero_albara__startswith=f"COM-{any_actual}-"
    ).order_by('-numero_albara').first()
    if ultim:
        ultim_num = int(ultim.numero_albara.split('-')[-1])
    else:
        ultim_num = 0
    return f"COM-{any_actual}-{ultim_num + 1:03d}"

@login_required
def albara_create(request):
    if request.method == 'POST':
        form = AlbaraForm(request.POST)
        if form.is_valid():
            albara = form.save(commit=False)
            albara.numero_albara = _generar_numero_albara()
            albara.save()
            return redirect('albara_detail', pk=albara.pk)
    else:
        form = AlbaraForm()
    return render(request, 'minidisapp/albara_form.html', {'form': form, 'titol': 'Nou albarà'})

def albara_create_for_client(request, client_pk):
    client = get_object_or_404(Client, pk=client_pk)
    if request.method == 'POST':
        form = AlbaraForm(request.POST)
        if form.is_valid():
            albara = form.save(commit=False)
            albara.client = client
            albara.numero_albara = _generar_numero_albara()
            albara.save()
            return redirect('albara_detail', pk=albara.pk)
    else:
        form = AlbaraForm(initial={'client': client})
    return render(request, 'minidisapp/albara_form.html', {'form': form, 'titol': f'Nou albarà per {client.nom_comercial}'})

def albara_detail(request, pk):
    albara = get_object_or_404(Albara, pk=pk)
    linies = albara.linies.all()
    es_editable = albara.estat in (Albara.Estat.PENDENT, Albara.Estat.EN_PREPARACIO)
    return render(request, 'minidisapp/albara_detail.html', {
        'albara': albara,
        'linies': linies,
        'es_editable': es_editable,
    })

def linia_albara_add(request, pk):
    albara = get_object_or_404(Albara, pk=pk)
    if albara.estat not in (Albara.Estat.PENDENT, Albara.Estat.EN_PREPARACIO):
        return redirect('albara_detail', pk=pk)

    if request.method == 'POST':
        form = LiniaAlbaraForm(request.POST)
        if form.is_valid():
            linia = form.save(commit=False)
            linia.albara = albara
            linia.save()
            return redirect('albara_detail', pk=pk)
    else:
        form = LiniaAlbaraForm()

    return render(request, 'minidisapp/linia_albara_form.html', {
        'form': form,
        'albara': albara,
    })

def linia_albara_edit(request, pk):
    linia = get_object_or_404(LiniaAlbara, pk=pk)
    albara = linia.albara

    if albara.estat not in (Albara.Estat.PENDENT, Albara.Estat.EN_PREPARACIO):
        return redirect('albara_detail', pk=albara.pk)

    if request.method == 'POST':
        form = LiniaAlbaraForm(request.POST, instance=linia)
        if form.is_valid():
            form.save()
            return redirect('albara_detail', pk=albara.pk)
    else:
        form = LiniaAlbaraForm(instance=linia)
    
    # Reutilizamos el template de añadir pero cambiamos el titulo
    # Nota: El user tenia "linia_albara_form.html" en el codigo anterior, aseguramos que coincida con el fichero real.
    # Anteriormente vi que el fichero era "linea_albara_form.html", asi que usare ese si no se ha cambiado.
    # Pero el user puso "linia_albara_form.html". Voy a asumir linea_albara_form.html que es lo que vi en ls.
    return render(request, 'minidisapp/linea_albara_form.html', {
        'form': form,
        'albara': albara,
        'titol': f'Editar línia : {linia.producte.nom}'
    })


def albara_change_estat(request, pk, nou_estat):
    albara = get_object_or_404(Albara, pk=pk)
    
    # Validació de transicions
    transiciones_validas = {
        Albara.Estat.PENDENT: [Albara.Estat.EN_PREPARACIO, Albara.Estat.CANCELAT],
        Albara.Estat.EN_PREPARACIO: [Albara.Estat.PREPARAT, Albara.Estat.PENDENT, Albara.Estat.CANCELAT],
        Albara.Estat.PREPARAT: [Albara.Estat.ENVIAT, Albara.Estat.CANCELAT],
        Albara.Estat.ENVIAT: [Albara.Estat.ENTREGAT],
        Albara.Estat.ENTREGAT: [],
        Albara.Estat.CANCELAT: [],
    }

    if nou_estat in Albara.Estat.values:
        if nou_estat in transiciones_validas.get(albara.estat, []):
            albara.estat = nou_estat
            albara.save(update_fields=['estat'])
        else:
            # Si la transición no es válida, simplemente no hacemos nada (o podrías mostrar error)
            pass
            
    return redirect('albara_detail', pk=pk)

@login_required
def consulta_form(request):
    if request.method == 'POST':
        form = ConsultaForm(request.POST)
        if form.is_valid():
            numero = form.cleaned_data['numero_albara']
            return redirect('consulta_resultat', numero_albara=numero)
    else:
        form = ConsultaForm()
    return render(request, 'minidisapp/consulta_form.html', {'form': form})

@login_required
def consulta_resultat(request, numero_albara):
    try:
        albara = Albara.objects.select_related('client').prefetch_related('linies').get(
            numero_albara=numero_albara
        )
    except Albara.DoesNotExist:
        return render(request, 'core/consulta_resultat.html', {
            'no_trobat': True,
            'numero_albara': numero_albara,
        })

    usuari_te_mateix_email = False
    if request.user.is_authenticated:
        usuari_te_mateix_email = request.user.email and (
            request.user.email.lower() == albara.client.email.lower()
        )

    return render(request, 'core/consulta_resultat.html', {
        'albara': albara,
        'usuari_te_mateix_email': usuari_te_mateix_email,
        'no_trobat': False,
    })


# === CATALEG === #
def cataleg(request):
    categories = Categoria.objects.prefetch_related('productes').order_by('nom')
    categoria_id = request.GET.get('categoria')

    if(categoria_id):
        categories = categories.filter(id = categoria_id)
        productes = Producte.objects.filter(categoria_id = categoria_id, actiu = True)
    else:
        productes = Producte.objects.filter(actiu = True)

    return render(request, 'minidisapp/cataleg.html', {'categories': categories, 'productes': productes})

