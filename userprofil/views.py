from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, Http404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from django.db.models import Avg, Count, Q
from django.core.paginator import Paginator
from .models import Individu, NiveauPhysique, RoutineQuotidienne
from .forms import IndividuForm

@login_required
def liste_individus(request):
    """Liste de tous les individus avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'nom')
    sort_order = request.GET.get('order', 'asc')

    # Filtrer les individus
    individus = Individu.objects.all().select_related('user', 'niveau_physique', 'routine_quotidienne')

    if search_query:
        individus = individus.filter(
            Q(nom__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(sexe__icontains=search_query) |
            Q(objectif_sante__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'nom':
        sort_field = 'nom' if sort_order == 'asc' else '-nom'
    elif sort_by == 'username':
        sort_field = 'user__username' if sort_order == 'asc' else '-user__username'
    elif sort_by == 'age':
        sort_field = 'age' if sort_order == 'asc' else '-age'
    elif sort_by == 'sexe':
        sort_field = 'sexe' if sort_order == 'asc' else '-sexe'
    elif sort_by == 'poids':
        sort_field = 'poids' if sort_order == 'asc' else '-poids'
    elif sort_by == 'taille':
        sort_field = 'taille' if sort_order == 'asc' else '-taille'
    elif sort_by == 'imc':
        sort_field = 'imc' if sort_order == 'asc' else '-imc'
    elif sort_by == 'niveau':
        sort_field = 'niveau_physique__niveau' if sort_order == 'asc' else '-niveau_physique__niveau'

    individus = individus.order_by(sort_field)

    # Pagination
    paginator = Paginator(individus, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistiques pour le template
    total_individus = individus.count()
    age_moyen = individus.aggregate(avg=Avg('age'))['avg'] or 0
    poids_moyen = individus.aggregate(avg=Avg('poids'))['avg'] or 0
    imc_moyen = sum(individu.imc for individu in individus) / total_individus if total_individus > 0 else 0

    return render(request, 'userprofil/individus.html', {
        'individus': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'total_individus': total_individus,
        'age_moyen': age_moyen,
        'poids_moyen': poids_moyen,
        'imc_moyen': imc_moyen
    })

@login_required
def detail_individu(request, id):
    individu = get_object_or_404(Individu, id=id)
    return render(request, 'userprofil/detail_individu.html', {'individu': individu})

@login_required
def ajouter_individu(request):
    # Prevent creating multiple profiles for the same user (non-staff only)
    if not request.user.is_staff and hasattr(request.user, 'individu'):
        messages.info(request, 'Vous avez déjà un profil utilisateur.')
        return redirect('userprofil:detail_individu', id=request.user.individu.id)

    if request.method == 'POST':
        # Make name readonly for normal users and ignore any tampering on 'nom' server-side
        form = IndividuForm(request.POST, readonly_name=not request.user.is_staff, request_user=request.user)
        if form.is_valid():
            individu = form.save(commit=False)
            # Determine target user
            if request.user.is_staff:
                target_user = form.cleaned_data.get('user')
                if not target_user:
                    messages.error(request, "Veuillez sélectionner un utilisateur pour créer son profil.")
                    return render(request, 'userprofil/ajouter_individu.html', {'form': form})
            else:
                target_user = request.user
            individu.user = target_user
            # enforce server-side name from account to avoid spoofing for non-staff
            if not request.user.is_staff:
                full_name = f"{request.user.first_name} {request.user.last_name}".strip()
                individu.nom = full_name if full_name else request.user.username
            individu.save()
            return redirect('userprofil:detail_individu', id=individu.id)
    else:
        initial_name = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username
        form = IndividuForm(initial={'nom': initial_name}, readonly_name=not request.user.is_staff, request_user=request.user)
    return render(request, 'userprofil/ajouter_individu.html', {'form': form})

@login_required
def modifier_individu(request, id):
    individu = get_object_or_404(Individu, id=id)
    
    # Check if individu has an associated user
    try:
        individu_user = individu.user
    except User.DoesNotExist:
        messages.error(request, 'Ce profil n\'a pas d\'utilisateur associé et ne peut pas être modifié.')
        return redirect('userprofil:liste_individus')
    
    # Only staff or the owner may edit this profile
    if not (request.user.is_staff or individu_user == request.user):
        messages.error(request, 'Vous n\'avez pas la permission de modifier ce profil.')
        return redirect('userprofil:detail_individu', id=individu.id)

    if request.method == 'POST':
        form = IndividuForm(request.POST, instance=individu, readonly_name=not request.user.is_staff)
        if form.is_valid():
            inst = form.save(commit=False)
            # prevent changing the linked user
            inst.user = individu_user
            # enforce server-side name for non-staff
            if not request.user.is_staff:
                full_name = f"{individu_user.first_name} {individu_user.last_name}".strip()
                inst.nom = full_name if full_name else individu_user.username
            inst.save()
            return redirect('userprofil:detail_individu', id=id)
    else:
        form = IndividuForm(instance=individu, readonly_name=not request.user.is_staff)
    return render(request, 'userprofil/modifier_individu.html', {'form': form, 'individu': individu})

def api_individus(request):
    individus = Individu.objects.all().values('id', 'nom', 'age', 'sexe', 'objectif_sante')
    return JsonResponse(list(individus), safe=False)

@login_required
def supprimer_individus(request, id):
    try:
        individu = get_object_or_404(Individu, id=id)
        individu.delete()
        messages.success(request, 'Individu supprimé avec succès!')
        return redirect('userprofil:liste_individus')
    except Http404:
        messages.error(request, f'L\'individu avec l\'ID {id} n\'existe pas ou a déjà été supprimé.')
        return redirect('userprofil:liste_individus')