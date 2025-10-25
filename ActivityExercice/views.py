from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import TypeExercice, ActiviteExercice
from .forms import ActiviteExerciceForm

@login_required
def liste_activites(request):
    activites = ActiviteExercice.objects.all().select_related('individu', 'type_exercice')
    return render(request, 'activity/liste_activites.html', {'activites': activites})

@login_required
def detail_activite(request, id):
    activite = get_object_or_404(ActiviteExercice, id=id)
    return render(request, 'activity/detail_activite.html', {'activite': activite})

@login_required
def ajouter_activite(request):
    if request.method == 'POST':
        form = ActiviteExerciceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('activity:liste_activites')
    else:
        form = ActiviteExerciceForm()
    return render(request, 'activity/ajouter_activite.html', {'form': form})

def api_activites(request):
    activites = ActiviteExercice.objects.all().values(
        'id', 'individu__nom', 'type_exercice__nom', 'duree_exercice', 'intensite_exercice'
    )
    return JsonResponse(list(activites), safe=False)