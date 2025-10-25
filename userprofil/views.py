from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Individu, NiveauPhysique, RoutineQuotidienne
from .forms import IndividuForm

@login_required
def liste_individus(request):
    individus = Individu.objects.all()
    return render(request, 'userprofil/individus.html', {'individus': individus})

@login_required
def detail_individu(request, id):
    individu = get_object_or_404(Individu, id=id)
    return render(request, 'userprofil/detail_individu.html', {'individu': individu})

@login_required
def ajouter_individu(request):
    if request.method == 'POST':
        form = IndividuForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('userprofil:liste_individus')
    else:
        form = IndividuForm()
    return render(request, 'userprofil/ajouter_individu.html', {'form': form})

@login_required
def modifier_individu(request, id):
    individu = get_object_or_404(Individu, id=id)
    if request.method == 'POST':
        form = IndividuForm(request.POST, instance=individu)
        if form.is_valid():
            form.save()
            return redirect('userprofil:detail_individu', id=id)
    else:
        form = IndividuForm(instance=individu)
    return render(request, 'userprofil/modifier_individu.html', {'form': form, 'individu': individu})

def api_individus(request):
    individus = Individu.objects.all().values('id', 'nom', 'age', 'sexe', 'objectif_sante')
    return JsonResponse(list(individus), safe=False)