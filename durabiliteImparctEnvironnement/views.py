from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import EmpreinteCarbone, Saisonnalite, DurabiliteLifestyle
from .forms import EmpreinteCarboneForm, SaisonnaliteForm
from django.db.models import Count, Q
@login_required
def liste_empreintes(request):
    empreintes = EmpreinteCarbone.objects.all().select_related('aliment')
    return render(request, 'durabilite/liste_empreintes.html', {'empreintes': empreintes})

@login_required
def liste_saisonnalites(request):
    saisonnalites = Saisonnalite.objects.all().select_related('aliment')
    return render(request, 'durabilite/liste_saisonnalites.html', {'saisonnalites': saisonnalites})

@login_required
def ajouter_empreinte(request):
    if request.method == 'POST':
        form = EmpreinteCarboneForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('durabilite:liste_empreintes')
    else:
        form = EmpreinteCarboneForm()
    return render(request, 'durabilite/ajouter_empreinte.html', {'form': form})

@login_required
def ajouter_saisonnalite(request):
    if request.method == 'POST':
        form = SaisonnaliteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('durabilite:liste_saisonnalites')
    else:
        form = SaisonnaliteForm()
    return render(request, 'durabilite/ajouter_saisonnalite.html', {'form': form})

def api_empreintes(request):
    empreintes = EmpreinteCarbone.objects.all().values('id', 'aliment__nom', 'valeur')
    return JsonResponse(list(empreintes), safe=False)


def liste_empreintes(request):
    empreintes = EmpreinteCarbone.objects.all().select_related('aliment')
    
    # Statistiques
    stats = {
        'faible_impact': empreintes.filter(valeur__lt=2).count(),
        'moderate_impact': empreintes.filter(valeur__gte=2, valeur__lt=5).count(),
        'high_impact': empreintes.filter(valeur__gte=5).count(),
        'total': empreintes.count()
    }
    
    return render(request, 'durabilite/liste_empreintes.html', {
        'empreintes': empreintes,
        'stats': stats
    })

def liste_saisonnalites(request):
    saisonnalites = Saisonnalite.objects.all().select_related('aliment')
    
    # Statistiques par saison
    stats = {
        'printemps': saisonnalites.filter(saison='printemps').count(),
        'ete': saisonnalites.filter(saison='ete').count(),
        'automne': saisonnalites.filter(saison='automne').count(),
        'hiver': saisonnalites.filter(saison='hiver').count(),
    }
    
    return render(request, 'durabilite/liste_saisonnalites.html', {
        'saisonnalites': saisonnalites,
        'stats': stats
    })