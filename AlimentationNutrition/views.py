from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Aliment, RegimeAlimentaire, Alimentation, NutrimentEssentiel
from .forms import AlimentForm, RegimeAlimentaireForm

@login_required
def liste_aliments(request):
    aliments = Aliment.objects.all().prefetch_related('nutriments')
    return render(request, 'alimentation/liste_aliments.html', {'aliments': aliments})

@login_required
def detail_aliment(request, id):
    aliment = get_object_or_404(Aliment, id=id)
    return render(request, 'alimentation/detail_aliment.html', {'aliment': aliment})

@login_required
def ajouter_aliment(request):
    if request.method == 'POST':
        form = AlimentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('alimentation:liste_aliments')
    else:
        form = AlimentForm()
    return render(request, 'alimentation/ajouter_aliment.html', {'form': form})

@login_required
def liste_regimes(request):
    regimes = RegimeAlimentaire.objects.all().prefetch_related('aliments_recommandes')
    return render(request, 'alimentation/liste_regimes.html', {'regimes': regimes})

@login_required
def ajouter_regime(request):
    if request.method == 'POST':
        form = RegimeAlimentaireForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('alimentation:liste_regimes')
    else:
        form = RegimeAlimentaireForm()
    return render(request, 'alimentation/ajouter_regime.html', {'form': form})

def api_aliments(request):
    aliments = Aliment.objects.all().values('id', 'nom', 'categorie', 'calories_aliment')
    return JsonResponse(list(aliments), safe=False)